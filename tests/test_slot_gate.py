import datetime as dt
import io
import json
import os
import random
import shlex
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from test_blog import write_post

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ops"))
sys.path.insert(0, str(ROOT / "scripts"))
import publish_blog as pb  # noqa: E402
import slot_gate as sg  # noqa: E402

KST = sg.KST
PREFLIGHT = ["rev-parse --absolute-git-dir", "symbolic-ref --quiet HEAD", "status --porcelain", "pull --ff-only --quiet"]


def at(s):
    return dt.datetime.fromisoformat(s).astimezone(KST)


class SlotGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.state = self.tmp / "q" / "slot.json"
        self.queue = self.tmp / "content" / "blog" / "queue"
        self.posts = self.queue.parent / "posts"
        self.git_calls = self.tmp / "git-calls"
        self.calls = []

    def publisher(self, rc=0):
        def f(wrapper, dry):
            self.calls.append(wrapper)
            return rc, "2026-11-14", None
        return f

    def publisher_wrapper(self, *args, on_pull=":"):
        git = self.tmp / "git"
        git.write_text(
            "#!/bin/sh\nprintf '%s\\n' \"$*\" >> git-calls\n"
            "case \"$*\" in\n"
            "  'rev-parse --absolute-git-dir') printf '%s\\n' \"$PWD/.git\" ;;\n"
            "  'symbolic-ref --quiet HEAD') printf '%s\\n' refs/heads/main ;;\n"
            "  'rev-parse HEAD') printf '%s\\n' fixture-head ;;\n"
            "esac\n"
            "if [ \"$*\" = 'pull --ff-only --quiet' ]; then\n" + on_pull + "\nfi\n",
            encoding="utf-8",
        )
        git.chmod(0o700)
        wrapper = self.tmp / "test-wrapper.sh"
        cmd = [sys.executable, str(ROOT / "scripts" / "publish_blog.py"),
               "--root", str(self.tmp), "--at", "2026-11-14T18:45:00+09:00", *args]
        wrapper.write_text("PATH=%s:\"$PATH\" exec %s \"$@\"\n" % (shlex.quote(str(self.tmp)), shlex.join(cmd)),
                           encoding="utf-8")
        return wrapper

    def tick(self, now, rc=0):
        return sg.run(at(now), self.state, "w.sh", publisher=self.publisher(rc), rng=random.Random(1))

    def write(self, **kw):
        self.state.parent.mkdir(parents=True, exist_ok=True)
        self.state.write_text(json.dumps(kw), encoding="utf-8")

    def read(self):
        return json.loads(self.state.read_text(encoding="utf-8"))

    def test_pick_never_same_hour_as_yesterday_and_in_afternoon(self):
        rng = random.Random(7)
        for prev in ("12:00", "13:59", "15:30", "17:59", None):
            for _ in range(300):
                t = sg.pick_time(prev, rng)
                h = int(t[:2])
                self.assertTrue(12 <= h <= 17, t)
                if prev:
                    self.assertNotEqual(h, int(prev[:2]))

    def test_new_day_rolls_and_moves_yesterday_to_prev(self):
        self.write(date="2026-11-13", time="14:20", prev_date="2026-11-12", prev_time="16:00", published=True)
        self.tick("2026-11-14T12:00:00+09:00")
        s = self.read()
        self.assertEqual((s["date"], s["prev_date"], s["prev_time"]), ("2026-11-14", "2026-11-13", "14:20"))
        self.assertFalse(s["published"] and not self.calls)
        self.assertNotEqual(int(s["time"][:2]), 14)

    def test_same_day_keeps_the_slot(self):
        self.write(date="2026-11-14", time="16:40", prev_date="2026-11-13", prev_time="12:00", published=False)
        self.assertEqual(self.tick("2026-11-14T15:00:00+09:00"), 0)
        self.assertEqual(self.read()["time"], "16:40")
        self.assertEqual(self.calls, [])  # not yet

    def test_runs_once_due_and_marks_published(self):
        self.write(date="2026-11-14", time="14:10", prev_date=None, prev_time=None, published=False)
        self.assertEqual(self.tick("2026-11-14T14:15:00+09:00"), 0)
        self.assertEqual(len(self.calls), 1)
        self.assertTrue(self.read()["published"])
        self.tick("2026-11-14T14:30:00+09:00")
        self.assertEqual(len(self.calls), 1)  # already published -> ignored

    def test_failure_keeps_published_false_for_retry(self):
        self.write(date="2026-11-14", time="14:10", prev_date=None, prev_time=None, published=False)
        self.assertEqual(self.tick("2026-11-14T14:15:00+09:00", rc=1), 1)
        self.assertFalse(self.read()["published"])
        self.tick("2026-11-14T14:30:00+09:00")
        self.assertEqual(len(self.calls), 2)

    def test_empty_queue_then_invalid_post_then_publish_at_last_tick(self):
        self.write(date="2026-11-14", time="17:59", published=False)
        write_post(self.posts, "older", "older", published="2026-11-13T18:00:00+09:00")
        wrapper = self.publisher_wrapper()
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(sg.run(at("2026-11-14T18:15:00+09:00"), self.state, wrapper), pb.EMPTY_QUEUE_RC)  # empty queue -> non-zero
        self.assertIn("queue is empty - nothing to publish (2026-11-14)", output.getvalue())
        self.assertEqual(
            [line for line in output.getvalue().splitlines() if line.startswith("STOCK ")],
            ["STOCK iltonggi blog queue is empty (2026-11-14) - refill the queue for the next tick"],
        )
        self.assertFalse(self.read()["published"])
        self.assertFalse(self.git_calls.exists())

        post = write_post(self.queue, "001-first", "first", pad=100)
        self.assertEqual(sg.run(at("2026-11-14T18:30:00+09:00"), self.state, wrapper), pb.NO_PUBLISHABLE_RC)
        self.assertFalse(self.read()["published"])
        self.assertTrue(post.is_dir())

        write_post(self.queue, post.name, "first")
        self.assertEqual(sg.run(at("2026-11-14T18:45:00+09:00"), self.state, wrapper), 0)
        self.assertTrue(self.read()["published"])
        self.assertTrue((self.posts / "first" / "en.md").is_file())
        self.assertIn("push --quiet origin HEAD:main", self.git_calls.read_text().splitlines())

    def test_recovers_missing_state_after_last_post_was_pushed(self):
        write_post(self.queue, "001-last", "last")
        wrapper = self.publisher_wrapper()
        self.write(date="2026-11-14", time="17:59", published=False)
        self.assertEqual(sg.run(at("2026-11-14T18:45:00+09:00"), self.state, wrapper), 0)
        self.assertTrue(self.read()["published"])
        git_calls = self.git_calls.read_text()
        self.assertIn("push --quiet origin HEAD:main", git_calls.splitlines())
        self.assertEqual(list(self.queue.iterdir()), [])
        self.state.unlink()

        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(sg.run(at("2026-11-14T18:45:00+09:00"), self.state, wrapper), 0)
        self.assertIn("last was already published today (2026-11-14) - skipping", output.getvalue())
        self.assertNotIn("STOCK ", output.getvalue())
        self.assertTrue(self.read()["published"])
        self.assertEqual(self.git_calls.read_text(), git_calls)

    def test_pull_removes_queued_post_and_requires_evidence_from_today(self):
        for remote_day, expected in (("2026-11-13", False), ("2026-11-14", True)):
            with self.subTest(remote_day=remote_day):
                self.write(date="2026-11-14", time="17:59", published=False)
                post = write_post(self.queue, "001-first", "first")
                write_post(self.tmp / "pulled-posts", "first", "first",
                           published=remote_day + "T12:00:00+09:00")
                wrapper = self.publisher_wrapper(on_pull=(
                    "mv content/blog/queue/001-first removed-post-" + remote_day + "\n"
                    "mv pulled-posts content/blog/posts"
                ))
                output = io.StringIO()
                with redirect_stdout(output):
                    self.assertEqual(sg.run(at("2026-11-14T18:45:00+09:00"), self.state, wrapper), 0)
                self.assertFalse(post.exists())
                self.assertIs(self.read()["published"], expected)
                self.assertEqual("first was already published today" in output.getvalue(), expected)
                self.assertNotIn("STOCK ", output.getvalue())
                self.posts.rename(self.tmp / ("pulled-" + remote_day))
        self.assertEqual(self.git_calls.read_text().splitlines(), (PREFLIGHT + ["rev-parse HEAD"]) * 2)

    def test_force_preserves_empty_message_and_can_publish_second_post(self):
        write_post(self.posts, "first", "first", published="2026-11-14T12:00:00+09:00")
        wrapper = self.publisher_wrapper("--force")
        self.write(date="2026-11-14", time="17:59", published=False)
        now = at("2026-11-14T18:45:00+09:00")
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(sg.run(now, self.state, wrapper), pb.EMPTY_QUEUE_RC)  # empty queue -> non-zero, slot not recorded
        self.assertIn("publish_blog: queue is empty - nothing to publish (2026-11-14)", output.getvalue())
        self.assertFalse(self.read()["published"])
        write_post(self.queue, "002-second", "second")
        self.assertEqual(sg.run(now, self.state, wrapper), 0)
        self.assertTrue(self.read()["published"])
        self.assertTrue((self.posts / "second" / "en.md").is_file())

    def test_review_removed_by_pull_keeps_post_queued_for_retry(self):
        post = write_post(self.queue, "001-first", "first")
        unreviewed = self.tmp / "unreviewed.md"
        translation = (post / "th.md").read_text(encoding="utf-8")
        unreviewed.write_text(translation.replace("copy_review: iris 2026-10-29\n", ""), encoding="utf-8")
        wrapper = self.publisher_wrapper(on_pull="mv unreviewed.md content/blog/queue/001-first/th.md")
        self.write(date="2026-11-14", time="17:59", published=False)
        self.assertEqual(sg.run(at("2026-11-14T18:45:00+09:00"), self.state, wrapper), pb.NO_PUBLISHABLE_RC)
        self.assertFalse(self.read()["published"])
        self.assertTrue(post.is_dir())
        self.assertFalse(self.posts.exists())
        self.assertEqual(self.git_calls.read_text().splitlines(), PREFLIGHT + ["rev-parse HEAD"])

    def git(self, repo, *args, check=True):
        return subprocess.run(
            ["git", *args], cwd=repo, capture_output=True, text=True, check=check,
        )

    def init_git(self, repo):
        self.git(repo, "config", "--local", "user.name", "Fixture")
        self.git(repo, "config", "--local", "user.email", "fixture@example.invalid")
        self.git(repo, "config", "--local", "commit.gpgsign", "false")
        self.git(repo, "config", "--local", "core.hooksPath", ".git/hooks")

    def test_rejected_push_rolls_back_and_next_tick_publishes_latest_queue(self):
        remote = self.tmp / "remote.git"
        publisher = self.tmp / "publisher"
        peer = self.tmp / "peer"
        self.git(self.tmp, "init", "--bare", "--initial-branch=main", str(remote))
        self.git(self.tmp, "clone", str(remote), str(publisher))
        self.init_git(publisher)
        post = write_post(publisher / "content/blog/queue", "001-first", "first")
        original = (post / "en.md").read_bytes()
        self.git(publisher, "add", "-A")
        self.git(publisher, "commit", "-m", "seed queue")
        self.git(publisher, "push", "origin", "main")
        base = self.git(publisher, "rev-parse", "HEAD").stdout

        self.git(self.tmp, "clone", str(remote), str(peer))
        self.init_git(peer)
        edited = peer / post.relative_to(publisher) / "en.md"
        new_body = b"\n\nNotes from the new upstream revision.\n"
        edited.write_bytes(original + new_body)
        self.git(peer, "commit", "-am", "revise the queued post upstream")
        upstream = self.git(peer, "rev-parse", "HEAD").stdout
        hook = publisher / ".git/hooks/pre-push"
        hook.write_text("#!/bin/sh\nexec " + shlex.join(["git", "-C", str(peer), "push", "--quiet", "origin", "main"]) + "\n")
        hook.chmod(0o700)

        wrapper = self.tmp / "real-publisher.sh"
        self.write(date="2026-11-14", time="17:59", published=False)
        for slot, expected in (("18:30", 1), ("18:45", 0)):
            timestamp = "2026-11-14T" + slot + ":00+09:00"
            command = [sys.executable, str(ROOT / "scripts/publish_blog.py"), "--root", str(publisher), "--at", timestamp]
            wrapper.write_text("exec " + shlex.join(command) + "\n")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(sg.run(at(timestamp), self.state, wrapper), expected)
            self.assertEqual(self.git(publisher, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/main")
            self.assertEqual(self.git(publisher, "status", "--porcelain").stdout, "")
            for operation in ("rebase-merge", "rebase-apply", "MERGE_HEAD"):
                self.assertFalse((publisher / ".git" / operation).exists())
            if expected:
                self.assertFalse(self.read()["published"])
                self.assertEqual(self.git(publisher, "rev-parse", "HEAD").stdout, base)
                self.assertEqual(self.git(remote, "rev-parse", "main").stdout, upstream)
                self.assertEqual((post / "en.md").read_bytes(), original)
            else:
                self.assertTrue(self.read()["published"])
                self.assertEqual(self.git(publisher, "rev-parse", "HEAD^").stdout, upstream)
                self.assertEqual(self.git(publisher, "rev-parse", "HEAD").stdout, self.git(remote, "rev-parse", "main").stdout)
                self.assertFalse(post.exists())
                published = publisher / "content/blog/posts/first/en.md"
                self.assertTrue(published.read_bytes().endswith(new_body))
                self.assertIn(("published: " + timestamp).encode(), published.read_bytes())

    def test_publisher_and_wrapper_leave_manual_git_operations_alone(self):
        for operation in ("MERGE_HEAD", "rebase-merge"):
            with self.subTest(operation=operation):
                repo = self.tmp / operation
                repo.mkdir()
                self.git(repo, "init", "--initial-branch=main")
                self.init_git(repo)
                post = write_post(repo / "content/blog/queue", "001-first", "first")
                self.git(repo, "add", "-A")
                self.git(repo, "commit", "-m", "seed queue")
                self.git(repo, "checkout", "-b", "manual")
                if operation == "MERGE_HEAD":
                    self.git(repo, "commit", "--allow-empty", "-m", "manual merge")
                    self.git(repo, "checkout", "main")
                    self.git(repo, "merge", "--no-ff", "--no-commit", "manual")
                else:
                    (post / "en.md").write_text("manual branch\n")
                    self.git(repo, "commit", "-am", "manual branch")
                    self.git(repo, "checkout", "main")
                    (post / "en.md").write_text("main branch\n")
                    self.git(repo, "commit", "-am", "main branch")
                    self.git(repo, "checkout", "manual")
                    rebase = self.git(repo, "rebase", "--merge", "main", check=False)
                    self.assertEqual(rebase.returncode, 1, rebase.stderr)
                marker = repo / ".git" / operation
                self.assertTrue(marker.exists())
                head = (repo / ".git/HEAD").read_bytes()
                status = self.git(repo, "status", "--porcelain").stdout
                commands = [
                    [sys.executable, str(ROOT / "scripts/publish_blog.py"), "--root", str(repo)],
                    ["bash", str(ROOT / "scripts/launchd/iltonggi_blog_publish.sh"), "--dry-run"],
                ]
                for command in commands:
                    env = dict(os.environ, ILTONGGI_BLOG_ANYTIME="1", ILTONGGI_BLOG_CLONE=str(repo))
                    refused = subprocess.run(command, capture_output=True, text=True, env=env)
                    self.assertEqual(refused.returncode, 1, refused.stderr)
                    self.assertIn("merge or rebase in progress", refused.stdout + refused.stderr)
                    self.assertTrue(marker.exists())
                    self.assertEqual((repo / ".git/HEAD").read_bytes(), head)
                    self.assertEqual(self.git(repo, "status", "--porcelain").stdout, status)

    def test_success_exit_needs_confirmation_for_today(self):
        wrapper = self.tmp / "test-wrapper.sh"
        for message, expected in (
            ("publish_blog.py is not on main yet - nothing to do", False),
            ("publish_blog: published first at 2026-11-13T14:15:00+09:00", False),
            ("publish_blog: published first at 2026-11-14T14:15:00+09:00 (not pushed)", False),
            ("publish_blog: first was already published today (2026-11-14) - skipping", True),
        ):
            with self.subTest(message=message):
                self.write(date="2026-11-14", time="14:10", published=False)
                wrapper.write_text("printf '%%s\\n' %s\n" % shlex.quote(message), encoding="utf-8")
                self.assertEqual(sg.run(at("2026-11-14T14:15:00+09:00"), self.state, wrapper), 0)
                self.assertIs(self.read()["published"], expected)

    def test_stock_requires_exact_today_message(self):
        wrapper = self.tmp / "test-wrapper.sh"
        empty = "publish_blog: queue is empty - nothing to publish"
        # STOCK is logged exactly when the publisher confirms an empty queue for today, whatever the exit code (empty queue = rc 75).
        for message, rc, stock in (
            (empty + " (2026-11-14)", 2, True),
            (empty + " (2026-11-14)", 0, True),
            (empty + " (2026-11-13)", 2, False),
            (empty + " (2026-11-14) extra text", 0, False),
            ("publish_blog: published first at 2026-11-14T18:45:00+09:00", 1, False),
        ):
            with self.subTest(message=message, rc=rc):
                self.write(date="2026-11-14", time="17:59", published=False)
                wrapper.write_text("printf '%%s\\n' %s\nexit %d\n" % (shlex.quote(message), rc), encoding="utf-8")
                output = io.StringIO()
                with redirect_stdout(output), redirect_stderr(output):
                    self.assertEqual(sg.run(at("2026-11-14T18:45:00+09:00"), self.state, wrapper), rc)
                self.assertEqual("STOCK " in output.getvalue(), stock)
                self.assertFalse(self.read()["published"])

    def test_missing_state_creates_today_and_outside_window_is_idle(self):
        self.tick("2026-11-14T11:45:00+09:00")
        self.assertEqual(self.read()["date"], "2026-11-14")
        self.assertEqual(self.calls, [])
        self.write(date="2026-11-14", time="17:59", prev_date=None, prev_time=None, published=False)
        self.tick("2026-11-14T19:00:00+09:00")
        self.assertEqual(self.calls, [])
        self.tick("2026-11-14T18:45:00+09:00")  # last tick still publishes a late retry
        self.assertEqual(len(self.calls), 1)

    def test_dry_run_writes_nothing(self):
        wrapper = self.publisher_wrapper()
        now = at("2026-11-14T18:45:00+09:00")
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(sg.run(now, self.state, wrapper, dry_run=True), pb.EMPTY_QUEUE_RC)  # empty queue -> non-zero even in dry-run
            post = write_post(self.queue, "001-first", "first")
            self.assertEqual(sg.run(now, self.state, wrapper, dry_run=True), 0)
        self.assertIn("queue is empty - nothing to publish (2026-11-14)", output.getvalue())
        self.assertIn("DRY RUN - would publish", output.getvalue())
        self.assertNotIn("STOCK ", output.getvalue())
        self.assertTrue(post.is_dir())
        self.assertFalse(self.posts.exists())
        self.assertFalse(self.git_calls.exists())
        self.assertFalse(self.state.exists())


class WrapperRcBranch(unittest.TestCase):
    """The launchd wrapper's empty-queue branch (2026-12-06 review): rc 75 must log STOCK and raise no alert, while any other
    non-zero code (e.g. 66, an unpublishable queue) is a real failure that alerts. Runs the real wrapper against a local clone."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "home"
        self.home.mkdir()
        remote = self.tmp / "remote.git"
        self.run_git(self.tmp, "init", "--bare", "--initial-branch=main", str(remote))
        self.clone = self.tmp / "clone"
        self.run_git(self.tmp, "clone", str(remote), str(self.clone))
        self.run_git(self.clone, "config", "user.name", "Fixture")
        self.run_git(self.clone, "config", "user.email", "fixture@example.invalid")
        self.run_git(self.clone, "config", "commit.gpgsign", "false")
        (self.clone / "scripts").mkdir(parents=True)
        # stub kit check (always satisfied) and a publisher whose exit code we drive
        (self.clone / "scripts" / "kit_lock.py").write_text("import sys; sys.exit(0)\n", encoding="utf-8")
        self.publisher = self.clone / "scripts" / "publish_blog.py"
        (self.clone / "content" / "blog" / "queue").mkdir(parents=True)
        self.run_git(self.clone, "add", "-A")
        self.run_git(self.clone, "commit", "-m", "seed")
        self.run_git(self.clone, "push", "origin", "main")

    def run_git(self, repo, *args):
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)

    def fake_osascript(self):
        """A stand-in for osascript so the wrapper's alert never actually raises a macOS notification (2026-12-06 W2)."""
        self.calls_file = self.tmp / "osascript.calls"
        fake = self.tmp / "osascript"
        fake.write_text('#!/bin/sh\nprintf \'%s\\n\' "$*" >> "%s"\n' % (self.calls_file, self.calls_file), encoding="utf-8")
        fake.chmod(0o700)
        return fake

    def wrapper_tick(self, publisher_body, notify=None, extra_args=()):
        (self.publisher).write_text(publisher_body, encoding="utf-8")
        self.run_git(self.clone, "add", "-A")
        self.run_git(self.clone, "commit", "--allow-empty", "-m", "set publisher")
        self.run_git(self.clone, "push", "origin", "main")
        env = dict(os.environ, ILTONGGI_BLOG_ANYTIME="1", ILTONGGI_BLOG_CLONE=str(self.clone), HOME=str(self.home),
                   ILTONGGI_NOTIFY_CMD=str(notify or self.fake_osascript()),
                   ILTONGGI_SKIPPED_FILE=str(self.home / ".ipe" / "queue" / "iltonggi" / "blog-skipped.txt"))
        return subprocess.run(
            ["bash", str(ROOT / "scripts" / "launchd" / "iltonggi_blog_publish.sh"), *extra_args],
            capture_output=True, text=True, env=env,
        )

    def alert_files(self):
        return list((self.home / ".ipe" / "logs").glob("*.ALERT"))

    def skipped_files(self):
        return list((self.home / ".ipe" / "logs").glob("*.SKIPPED"))

    def test_empty_queue_rc_75_logs_stock_without_alert(self):
        out = self.wrapper_tick("import sys\nprint('publish_blog: queue is empty - nothing to publish (2026-12-06)')\nsys.exit(75)\n")
        self.assertEqual(out.returncode, 75)
        self.assertIn("STOCK blog queue is empty", out.stdout)
        self.assertEqual(self.alert_files(), [])  # an empty queue does not page the owner

    def test_unpublishable_queue_rc_66_alerts(self):
        out = self.wrapper_tick("import sys\nprint('publish_blog: no publishable post in the queue', file=sys.stderr)\nsys.exit(66)\n")
        self.assertEqual(out.returncode, 66)
        self.assertNotIn("STOCK ", out.stdout)
        self.assertTrue(self.alert_files())  # a queue with nothing publishable is a real failure -> alert

    def test_argparse_usage_error_rc_2_is_not_read_as_empty_queue(self):
        # argparse exits 2 on a usage error; that must alert, not be mistaken for an empty queue (2026-12-06 review).
        out = self.wrapper_tick("import sys\nprint('usage error', file=sys.stderr)\nsys.exit(2)\n")
        self.assertEqual(out.returncode, 2)
        self.assertNotIn("STOCK ", out.stdout)
        self.assertTrue(self.alert_files())

    def _write_skip(self, body="029-head: skipped\n"):
        """A stub publisher that leaves a skip record out of the repo (default ~/.ipe), like the real one now does (C1)."""
        return ("import os, pathlib, sys\n"
                "p = pathlib.Path(os.environ['ILTONGGI_SKIPPED_FILE'])\n"
                "p.parent.mkdir(parents=True, exist_ok=True)\n"
                "p.write_text(%r)\n"
                "print('publish_blog: published next at 2026-12-06T13:00:00+09:00')\n"
                "print('publish_blog: WARN 1 post(s) skipped', file=sys.stderr)\n"
                "sys.exit(0)\n" % body)

    def _clear_skip(self):
        return ("import os, pathlib, sys\n"
                "pathlib.Path(os.environ['ILTONGGI_SKIPPED_FILE']).unlink(missing_ok=True)\n"
                "print('publish_blog: published two at 2026-12-07T13:00:00+09:00')\n"
                "sys.exit(0)\n")

    def test_success_with_a_skipped_post_still_alerts(self):
        """W1/W2: a successful publish that skipped a post must raise an alert (not be silently hidden by clearing .ALERT),
        and the notification must go through the fake osascript, never the real one."""
        fake = self.fake_osascript()
        out = self.wrapper_tick(self._write_skip(), notify=fake)
        self.assertEqual(out.returncode, 0)
        self.assertIn("SKIPPED ", out.stdout)
        self.assertTrue(self.skipped_files())                 # the lasting marker survives the successful publish
        self.assertTrue(self.calls_file.read_text(encoding="utf-8"))  # the fake osascript was asked to notify
        # a later run where the publisher reports no skips lifts the marker (the publisher removes the file; the wrapper clears it)
        self.calls_file.unlink()
        out = self.wrapper_tick(self._clear_skip(), notify=fake)
        self.assertEqual(out.returncode, 0)
        self.assertNotIn("SKIPPED ", out.stdout)
        self.assertEqual(self.skipped_files(), [])

    def test_recurring_failure_notifies_once_per_distinct_message(self):
        """W2: rc 66 (nothing publishable) retried every 15 min must page the owner once, not 96 times a day. The ALERT file
        and history line still update every tick; a different message notifies again."""
        fake = self.fake_osascript()
        body = "import sys\nprint('publish_blog: no publishable post in the queue', file=sys.stderr)\nsys.exit(66)\n"
        for _ in range(3):
            out = self.wrapper_tick(body, notify=fake)
            self.assertEqual(out.returncode, 66)
        self.assertEqual(len(self.calls_file.read_text(encoding="utf-8").strip().splitlines()), 1)  # one notification, not three
        self.assertTrue(self.alert_files())                   # the radar still sees the ALERT file
        history = (self.home / ".ipe" / "logs" / "iltonggi-blog-publish.ALERT.history").read_text(encoding="utf-8")
        self.assertEqual(len([ln for ln in history.splitlines() if "blog publish FAILED" in ln]), 3)  # history keeps every tick

    def test_stale_skipped_marker_is_lifted_on_a_later_failure(self):
        """W5: a leftover .SKIPPED marker from an old skip must not survive a later failure. A dry run still removes nothing."""
        fake = self.fake_osascript()
        self.wrapper_tick(self._write_skip(), notify=fake)     # creates the .SKIPPED marker
        self.assertTrue(self.skipped_files())
        # a failing run (rc 75/66) with no skip record must lift the marker
        out = self.wrapper_tick(
            "import os, pathlib, sys\npathlib.Path(os.environ['ILTONGGI_SKIPPED_FILE']).unlink(missing_ok=True)\n"
            "print('publish_blog: queue is empty - nothing to publish (2026-12-07)')\nsys.exit(75)\n", notify=fake)
        self.assertEqual(out.returncode, 75)
        self.assertEqual(self.skipped_files(), [])            # the stale marker is gone
        # and a dry run leaves both the marker and .ALERT alone (it writes nothing)
        out = self.wrapper_tick(self._write_skip(), notify=fake)
        self.assertTrue(self.skipped_files())
        alert_before = len(self.alert_files())
        before = self.skipped_files()[0].read_text(encoding="utf-8")
        out = self.wrapper_tick(self._write_skip(), notify=fake, extra_args=("--dry-run",))
        self.assertNotIn("SKIPPED ", out.stdout)                  # a dry run never warns
        self.assertEqual(self.skipped_files()[0].read_text(encoding="utf-8"), before)  # dry run changed nothing
        self.assertEqual(len(self.alert_files()), alert_before)

    def test_skip_record_is_read_out_of_the_clone_not_from_the_repo(self):
        """C1: the wrapper must not read a skip file committed inside the clone; an out-of-repo file (ILTONGGI_SKIPPED_FILE)
        is the only source, so a stale tracked copy can never trigger a false SKIPPED alert."""
        fake = self.fake_osascript()
        # a stale skip file *inside the clone* (as the old code used) must be ignored
        stale = self.clone / "ops" / "alert" / "blog-skipped.txt"
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.write_text("000-old: stale\n", encoding="utf-8")
        self.run_git(self.clone, "add", "-A"); self.run_git(self.clone, "commit", "-m", "stale"); self.run_git(self.clone, "push", "origin", "main")
        out = self.wrapper_tick(self._clear_skip(), notify=fake)   # publisher reports no skips (out of repo)
        self.assertEqual(out.returncode, 0)
        self.assertNotIn("SKIPPED ", out.stdout)                   # the in-repo stale file is not read
        self.assertEqual(self.skipped_files(), [])


if __name__ == "__main__":
    unittest.main()
