#!/usr/bin/env python3
"""Publish the next queued journal post (daily KST slot, run by launchd — see scripts/launchd/README.md).

    python3 scripts/publish_blog.py                 # next post in content/blog/queue/ -> posts/, build, test, commit, push main
    python3 scripts/publish_blog.py --dry-run       # validate + say what would happen; writes nothing
    python3 scripts/publish_blog.py --no-push       # everything except the push (commit stays local)
    python3 scripts/publish_blog.py --slug my-slug  # a specific queued post instead of the first one
    python3 scripts/publish_blog.py --force         # allow a 2nd post on the same KST day

The queue is `content/blog/queue/<NNN>-<slug>/` (NNN = order). Every required language file must carry `copy_review`
and pass the structure check and safety lint. The publisher walks the queue in order and publishes the first post that
passes every check, so an unfinished post at the head (e.g. a newer format still waiting for its th/tr/zh-Hant files)
never blocks the posts behind it; every skipped post is logged to stderr with its reason and recorded in an
out-of-repo state file (default `~/.ipe/queue/iltonggi/blog-skipped.txt`, override with ILTONGGI_SKIPPED_FILE so the
launchd wrapper and the publisher agree; never inside the working tree, so it is never committed or published). The
wrapper raises a one-off alert on it, so a skip is never silent behind a successful publish. A post whose `copy_review`
is not `<name> YYYY-MM-DD` (e.g. a dateless `검수 대기` placeholder) counts as
unreviewed and is skipped. One post per KST day: if a post
was already published today, the script exits 0. An empty queue is not a success (it must not record the day's slot as it prints the empty message plus a "queue is low" warning and exits EMPTY_QUEUE_RC (75 = EX_TEMPFAIL, a
distinct code so the wrapper's rc-75 empty-queue branch never clashes with argparse usage errors). A queue where no post
passes validation exits NO_PUBLISHABLE_RC (66 = EX_NOINPUT) - also not a success, also distinct from an empty queue. A
queue with fewer than LOW_QUEUE posts still publishes, but warns. Any failure after files moved rolls the working tree
back (it must be clean when the script starts) and exits 1.
"""
import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blog  # noqa: E402

ROOT = blog.ROOT
KST = blog.KST

LOW_QUEUE = 2        # warn in the log when fewer than this many posts are waiting
# Distinct, non-zero exits so the launchd wrapper can tell the cases apart. 75 = sysexits EX_TEMPFAIL (the queue is empty,
# retry later), 66 = EX_NOINPUT (the queue has posts but none is publishable yet). Neither is 2, so argparse usage errors
# (argparse exits 2) are never mistaken for an empty queue and swallowed.
EMPTY_QUEUE_RC = 75       # exit code for an empty queue: non-zero so the daily slot is not recorded and the next tick retries
NO_PUBLISHABLE_RC = 66    # exit code when the queue is non-empty but no post passes validation (distinct from EMPTY_QUEUE_RC)
# Where the skip record lives. Never inside the repo: it is a run state, not content. Inside the tree it would be committed
# by `git add -A`, pushed and published, and removing it on the next day's tick would trip the "no file deleted outside the
# queue" guard -> rc 1 on every tick (2026-12-06 review C1). Default is under ~/.ipe (the wrapper can read it); tests and
# a non-standard install can override it with ILTONGGI_SKIPPED_FILE (the wrapper honours the same variable).
DEFAULT_SKIPPED_FILE = Path.home() / ".ipe" / "queue" / "iltonggi" / "blog-skipped.txt"
SKIPPED_ENV = "ILTONGGI_SKIPPED_FILE"


def queue_dirs(root):
    q = Path(root) / "content" / "blog" / "queue"
    return sorted(p for p in q.glob("*") if p.is_dir()) if q.is_dir() else []


def queue_slug(d):
    m = re.match(r"^(\d+)-(.+)$", d.name)
    if not m:
        raise blog.BlogError("queue folder %r must be named <NNN>-<slug> (e.g. 001-first-post)" % d.name)
    return m.group(2)


def published_today(root, today):
    base = Path(root) / "content" / "blog" / "posts"
    for f in base.glob("*/en.md"):
        meta, _ = blog.parse(f.read_text(encoding="utf-8"), str(f))
        if meta.get("published", "")[:10] == today:
            return f.parent.name
    return None


def skip_if_published_today(root, today):
    slug = published_today(root, today)
    if not slug:
        return False
    print("publish_blog: %s was already published today (%s) - skipping" % (slug, today))
    return True


def validate(d, slug, root):
    if not blog.SLUG_RE.match(slug) or slug in blog.RESERVED:
        raise blog.BlogError("bad slug %r (kebab-case English, not a language code/feed/page)" % slug)
    if (Path(root) / "content" / "blog" / "posts" / slug).exists():
        raise blog.BlogError("slug %r is already published" % slug)
    files = blog.check_post_files(d, slug, published=False)
    problems = []
    for lang in files:
        for prob in blog.lint((d / (lang + ".md")).read_text(encoding="utf-8")):
            problems.append("%s.md: %s" % (lang, prob))
    if problems:
        raise blog.BlogError("safety lint: " + "; ".join(problems))
    errs = ["%s" % e for lang, (meta, body) in files.items() for e in blog.body_errors(meta, body, lang)]
    if errs:
        raise blog.BlogError("body too short: " + "; ".join(errs))
    unreviewed = [lang + ".md" for lang, (meta, _) in files.items() if not blog.copy_review_ok(meta)]
    if unreviewed:
        raise blog.BlogError("missing `copy_review` (need `<name> YYYY-MM-DD`): " + ", ".join(unreviewed))
    for lang, (meta, body) in files.items():
        for w in blog.warnings(meta, body, lang) + blog.geo_warnings(body, lang):
            print("publish_blog: WARN " + w)
    return files


def select_post(queue, root, slug=None):
    """-> (dir, slug, files, skips) of the first queue entry that passes validation, or raise BlogError when none does.

    `slug` (from --slug) restricts the walk to that one entry. Entries that fail are left in the queue and reported on
    stderr with their reason, so a post blocked on missing translations (or any other check) never stalls the posts behind it.
    The `skips` list ([{name, reason}]) lets the caller raise a lasting alert when a post was passed over (2026-12-06 W1).
    """
    problems = []
    skips = []
    for d in queue:
        entry_slug = queue_slug(d)
        try:
            files = validate(d, entry_slug, root)
        except blog.BlogError as ex:
            problems.append("%s: %s" % (d.name, ex))
            skips.append({"name": d.name, "reason": str(ex)})
            print("publish_blog: skipping %s - %s" % (d.name, ex), file=sys.stderr)
            continue
        if slug is None and len(queue) > 1:
            print("publish_blog: %s is the first publishable post (skipped %d earlier)" % (d.name, queue.index(d)))
        return d, entry_slug, files, skips
    raise blog.BlogError("no publishable post in the queue: " + "; ".join(problems))


def skipped_alert_path(root=None):
    """The skip record's path: out of the repo tree so `git add -A` never commits it and a delete never trips the
    "no deleted files outside the queue" guard (2026-12-06 review C1). ILTONGGI_SKIPPED_FILE wins; otherwise ~/.ipe."""
    env = os.environ.get(SKIPPED_ENV)
    return Path(env) if env else DEFAULT_SKIPPED_FILE


def write_skipped_alert(root, skips, when):
    """Record the posts the publisher passed over. Kept (not removed) across successful runs so a skipped post still shows
    up in the radar; the caller clears it once no post is skipped anymore (2026-12-06 W1). Written out of the repo."""
    lines = ["# posts the blog publisher skipped (refill/review, or remove them)", "# updated %s" % when.isoformat(timespec="seconds")]
    lines += ["%s: %s" % (s["name"], s["reason"].replace("\n", " ")) for s in skips]
    path = skipped_alert_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("publish_blog: WARN %d post(s) skipped - see %s" % (len(skips), path), file=sys.stderr)


def clear_skipped_alert(root=None):
    path = skipped_alert_path(root)
    if path.exists():
        path.unlink()
        print("publish_blog: cleared skipped-post warning (%s)" % path)


def stamp(text, when):
    head, sep, rest = text.replace("\r\n", "\n")[4:].partition("\n---")
    head = re.sub(r"^(published|date):.*\n?", "", head, flags=re.M).rstrip("\n")
    head += "\ndate: %s\npublished: %s" % (when.date().isoformat(), when.isoformat(timespec="seconds"))
    return "---\n" + head + "\n---" + rest


def run(cmd, root):
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=str(root), check=True)


def git_output(root, *args):
    return subprocess.run(
        ["git", *args], cwd=str(root), capture_output=True, text=True, check=True,
    ).stdout.strip()


def working_branch(root):
    git_dir = Path(git_output(root, "rev-parse", "--absolute-git-dir"))
    if any((git_dir / name).exists() for name in ("MERGE_HEAD", "rebase-merge", "rebase-apply")):
        raise RuntimeError("merge or rebase in progress")
    return git_output(root, "symbolic-ref", "--quiet", "HEAD")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--no-git", action="store_true", help="skip git entirely (tests)")
    ap.add_argument("--no-skips", action="store_true", help="treat any skipped post as a failure (tests)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--at", help="ISO time with +09:00 (tests); default now")
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    root = Path(a.root)
    now = dt.datetime.fromisoformat(a.at) if a.at else dt.datetime.now(KST)
    when = now.astimezone(KST).replace(second=0, microsecond=0)
    today = when.date().isoformat()

    if not a.force and skip_if_published_today(root, today):
        return 0
    queued = queue_dirs(root)
    if len(queued) < LOW_QUEUE:
        print("publish_blog: WARN queue is low (%d post(s) < %d) - refill content/blog/queue" % (len(queued), LOW_QUEUE))
    queue = [d for d in queued if queue_slug(d) == a.slug] if a.slug else queued
    if not queue:
        print("publish_blog: queue is empty - nothing to publish (%s)" % today)
        return EMPTY_QUEUE_RC  # non-zero: never mark the daily slot as published, the next tick retries
    git = not a.no_git
    if git and not a.dry_run:
        try:
            branch = working_branch(root)
            if git_output(root, "status", "--porcelain"):
                raise RuntimeError("working tree is not clean")
            run(["git", "pull", "--ff-only", "--quiet"], root)
            base = git_output(root, "rev-parse", "HEAD")
        except (RuntimeError, subprocess.CalledProcessError) as ex:
            print("publish_blog: cannot prepare working tree: %s" % ex, file=sys.stderr)
            return 1
        if not a.force and skip_if_published_today(root, today):
            return 0
        queued = queue_dirs(root)  # the pull may have added or removed entries
        queue = [x for x in queued if queue_slug(x) == a.slug] if a.slug else queued
        if not queue:  # the pull removed every entry
            return 0
    try:
        d, slug, files, skips = select_post(queue, root, a.slug)
    except blog.BlogError as ex:
        print("publish_blog: %s" % ex, file=sys.stderr)
        return NO_PUBLISHABLE_RC  # non-empty but nothing passes: a distinct non-zero code, not an empty queue
    if a.no_skips and skips:
        print("publish_blog: --no-skips: %d post(s) skipped" % len(skips), file=sys.stderr)
        return NO_PUBLISHABLE_RC
    if a.dry_run:
        # Nothing on disk changes in a dry run (README: "writes nothing") - the skip record included (2026-12-06 review C2).
        print("publish_blog: DRY RUN - would publish %s (%s) at %s" % (d.name, slug, when.isoformat()))
        if skips:
            print("publish_blog: DRY RUN - would skip %d post(s): %s" % (
                len(skips), ", ".join(s["name"] for s in skips)), file=sys.stderr)
        return 0
    if skips:
        # A skipped post would otherwise be silent when the post behind it publishes fine (stderr log + the wrapper clears
        # .ALERT on success). Leave an out-of-repo warning file that survives a successful publish; the wrapper alerts on
        # it (2026-12-06 W1). Never written on a dry run above (2026-12-06 review C2).
        write_skipped_alert(root, skips, when)
    else:
        clear_skipped_alert(root)
    dest = root / "content" / "blog" / "posts" / slug
    attempt = None
    try:
        shutil.move(str(d), str(dest))
        for lang in files:
            f = dest / (lang + ".md")
            f.write_text(stamp(f.read_text(encoding="utf-8"), when), encoding="utf-8")
        if (root / "scripts" / "build_site.py").is_file():
            run([sys.executable, "scripts/build_site.py"], root)
            run([sys.executable, "scripts/build_site.py", "--check"], root)
            run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], root)
        if git:
            run(["git", "add", "-A"], root)
            stat = subprocess.run(["git", "diff", "--cached", "--name-status"], cwd=str(root), capture_output=True, text=True).stdout
            if re.search(r"^D\s+(?!content/blog/queue/)", stat, flags=re.M):
                raise RuntimeError("unexpected deleted files outside the queue:\n" + stat)
            run(["git", "commit", "-q", "-m", "blog: %s (%s)" % (slug, when.date().isoformat())], root)
            if not a.no_push:
                attempt = git_output(root, "rev-parse", "HEAD")
                run(["git", "push", "--quiet", "origin", "HEAD:main"], root)
    except Exception as ex:  # noqa: BLE001 - roll back everything, then report
        print("publish_blog: FAILED (%s) - rolling back" % ex, file=sys.stderr)
        if git:
            try:
                if working_branch(root) != branch or git_output(root, "rev-parse", "HEAD") != (attempt or base):
                    raise RuntimeError("working ref changed during publish")
                if attempt:
                    # The committed attempt owns the moved post and generated files.
                    run(["git", "reset", "--keep", "-q", base], root)
                else:
                    run(["git", "reset", "--hard", "-q", base], root)
                    run(["git", "clean", "-fdq"], root)
            except (RuntimeError, subprocess.CalledProcessError) as rollback_error:
                print("publish_blog: rollback stopped: %s" % rollback_error, file=sys.stderr)
        elif dest.exists() and not d.exists():
            shutil.move(str(dest), str(d))
        return 1
    print("publish_blog: published %s at %s%s" % (slug, when.isoformat(), "" if git and not a.no_push else " (not pushed)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
