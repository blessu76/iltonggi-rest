import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import blog  # noqa: E402
import build_site as bs  # noqa: E402
import check_blog_live as live  # noqa: E402
import publish_blog as pb  # noqa: E402


def write_post(base, folder, slug, published=None, bad=None, pad=310, langs=blog.LANGS):
    d = Path(base) / folder
    d.mkdir(parents=True, exist_ok=True)
    for l in langs:
        tr = "" if l in blog.ORIGINALS else "translation_of: en\n"
        pub = "published: %s\n" % published if published else ""
        body = "Hello **world** and [home](/).\n\n## Part\n\n- a\n- b\n\n" + "word " * pad
        if bad and l == "de":
            body += "\n" + bad + "\n"
        (d / (l + ".md")).write_text(
            "---\ntitle: T %s\ndescription: D %s\ndate: 2026-10-29\nslug: %s\nlang: %s\ncopy_review: iris 2026-10-29\n%s%s---\n\n%s" % (l, l, slug, l, tr, pub, body),
            encoding="utf-8")
    return d


class Blog(unittest.TestCase):
    def test_committed_content_ok(self):
        self.assertEqual(blog.main(), 0)

    def test_ui_complete(self):
        ui = blog.ui_all()
        self.assertEqual(sorted(ui), sorted(blog.LANGS))
        for l in blog.LANGS:
            self.assertEqual(sorted(ui[l]), sorted(ui["en"]), l)
            self.assertTrue(all(ui[l].values()), l)

    def test_markdown_subset(self):
        h = blog.render_body("## H\n\ntext <script> **b** *i*\n\n- x\n- y\n\n1. a\n2. b\n\n> q\n\n![alt](/assets/blog/a.webp)")
        self.assertIn("<h2>H</h2>", h)
        self.assertIn("&lt;script&gt;", h)
        self.assertIn("<strong>b</strong>", h)
        self.assertIn("<ol>", h)
        self.assertIn('src="/assets/blog/a.webp"', h)
        for bad in ("[x](https://example.com)", "[x](//evil.com)", "# H1", "![a](https://x/y.png)"):
            with self.assertRaises(blog.BlogError):
                blog.render_body(bad)

    def test_warnings(self):
        m = {"title": "x" * 70, "description": "y" * 170}
        w = blog.warnings(m, "short body", "en")
        self.assertEqual(len(w), 2)  # title + description (short body is a body_errors hard error)
        self.assertEqual(blog.warnings({"title": "t", "description": "d"}, "word " * 400, "en"), [])
        m = {"title": "t", "description": "d"}
        self.assertEqual(len(blog.body_errors(m, "word " * 299, "en")), 1)
        self.assertEqual(blog.body_errors(m, "word " * 300, "en"), [])
        self.assertEqual(len(blog.warnings(m, "word " * 350, "en")), 1)  # warn, not error
        self.assertEqual(len(blog.body_errors(m, "가" * 499, "ko")), 1)
        self.assertEqual(blog.body_errors(m, "가" * 500, "ko"), [])
        self.assertEqual(len(blog.warnings(m, "가" * 600, "ko")), 1)
        self.assertEqual(blog.warnings(m, "가" * 800, "ko"), [])
        self.assertEqual(blog.body_errors(m, "short", "de"), [])  # translations are not gated

    def test_indexnow_today(self):
        import indexnow
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://a/x/</loc><lastmod>2026-10-30</lastmod></url><url><loc>https://a/y/</loc><lastmod>2026-10-29</lastmod></url><url><loc>https://a/</loc></url></urlset>')
            self.assertEqual(indexnow.sitemap_urls_modified(tmp / "sitemap.xml", "2026-10-30"), ["https://a/x/"])
        finally:
            shutil.rmtree(tmp)

    def test_lint(self):
        for bad in ("`code`", "see https://x.com", "/Users/a/b", "run build_site.py", "key sk-abcdefghijklmnop", "a@b.com", "$4.99", "9,900원", "foundry-f018"):
            self.assertTrue(blog.lint(bad), bad)
        self.assertFalse(blog.lint("A calm story about a mountain pass."))

    def test_publish_short_body_fails_loudly(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            q = tmp / "content" / "blog" / "queue"
            write_post(q, "001-short", "short", pad=100)
            self.assertEqual(pb.main(["--root", str(tmp), "--no-git", "--at", "2026-10-30T12:00:00+09:00"]), pb.NO_PUBLISHABLE_RC)
            self.assertNotEqual(pb.NO_PUBLISHABLE_RC, pb.EMPTY_QUEUE_RC)
            self.assertTrue((q / "001-short").exists())  # nothing moved
        finally:
            shutil.rmtree(tmp)

    def test_empty_queue_fails_without_recording_a_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            q.mkdir(parents=True)
            output = io.StringIO()
            with redirect_stdout(output):
                rc = pb.main(["--root", tmp, "--no-git", "--at", "2026-11-28T12:00:00+09:00"])
            self.assertEqual(rc, pb.EMPTY_QUEUE_RC)  # non-zero -> the daily slot is not recorded, the next tick retries
            self.assertGreater(rc, 0)
            self.assertIn("queue is empty - nothing to publish (2026-11-28)", output.getvalue())
            self.assertIn("queue is low (0 post(s) < 2)", output.getvalue())
            self.assertFalse((q.parent / "posts").exists())  # nothing published

    def test_single_queued_post_warns_but_publishes(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            write_post(q, "001-first", "first")
            output = io.StringIO()
            with redirect_stdout(output):
                rc = pb.main(["--root", tmp, "--no-git", "--at", "2026-11-28T12:00:00+09:00"])
            self.assertEqual(rc, 0)  # one post is enough to publish
            self.assertIn("queue is low (1 post(s) < 2)", output.getvalue())
            self.assertTrue((q.parent / "posts" / "first" / "en.md").is_file())

    def test_full_queue_publishes_without_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            write_post(q, "001-first", "first")
            write_post(q, "002-second", "second")
            output = io.StringIO()
            with redirect_stdout(output):
                rc = pb.main(["--root", tmp, "--no-git", "--at", "2026-11-28T12:00:00+09:00"])
            self.assertEqual(rc, 0)
            self.assertNotIn("queue is low", output.getvalue())
            self.assertTrue((q.parent / "posts" / "first" / "en.md").is_file())

    def test_publish_skips_unfinished_head_and_publishes_next(self):
        """The 2026-12-06 stall: an unfinished post at the head must not hold back the posts behind it."""
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            head = write_post(q, "029-head", "head", langs=blog.LEGACY_LANGS)  # missing th/tr/zh-Hant
            write_post(q, "030-next", "next")
            err = io.StringIO()
            with redirect_stderr(err):
                rc = pb.main(["--root", tmp, "--no-git", "--at", "2026-12-06T13:00:00+09:00"])
            self.assertEqual(rc, 0)
            self.assertTrue(head.is_dir())                                   # the head stays queued, untouched
            self.assertTrue((q.parent / "posts" / "next" / "en.md").is_file())  # the post behind it went out
            self.assertFalse((q.parent / "posts" / "head").exists())
            skipped = err.getvalue()
            self.assertIn("skipping 029-head", skipped)                      # and the skip names the post + reason
            for lang in blog.EXTRA_LANGS:
                self.assertIn(lang + ".md: missing", skipped)

    def test_no_publishable_post_is_not_an_empty_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            write_post(q, "001-short", "short", pad=100)                     # too short -> nothing passes
            err = io.StringIO()
            with redirect_stderr(err):
                rc = pb.main(["--root", tmp, "--no-git", "--at", "2026-12-06T13:00:00+09:00"])
            self.assertEqual(rc, pb.NO_PUBLISHABLE_RC)
            self.assertNotEqual(pb.NO_PUBLISHABLE_RC, pb.EMPTY_QUEUE_RC)
            self.assertNotEqual(rc, 0)
            self.assertIn("no publishable post in the queue", err.getvalue())
            self.assertFalse((q.parent / "posts").exists())

    def test_empty_queue_rc_is_distinct_from_argparse_usage_error(self):
        """rc 75 for an empty queue and rc 66 for an unpublishable one are both != 2, so argparse's own exit 2 (usage
        error) can never be misread by the launchd wrapper as a benign empty queue (2026-12-06 review)."""
        self.assertEqual((pb.EMPTY_QUEUE_RC, pb.NO_PUBLISHABLE_RC), (75, 66))

    def test_wrapper_treats_empty_queue_rc_as_stock_not_failure(self):
        w = ROOT / "scripts" / "launchd" / "iltonggi_blog_publish.sh"
        self.assertNotIn('-eq 2 ', w.read_text(encoding="utf-8"))
        self.assertIn('-eq 75', w.read_text(encoding="utf-8"))

    def test_twitter_card_meta(self):
        for rel in ("index.html", "ko/support/index.html", "en/journal/index.html", "404.html"):
            h = (bs.ROOT / rel).read_text(encoding="utf-8")
            for m in ('name="twitter:card" content="summary_large_image"', 'name="twitter:title"', 'name="twitter:description"', 'name="twitter:image" content="https://iltonggi.ipe.rest/assets/og-share.jpg?v=', 'property="og:image:width" content="1200"', 'property="og:image:height" content="630"', 'property="og:image" content="https://iltonggi.ipe.rest/assets/og-share.jpg?v='):
                self.assertIn(m, h, (rel, m))

    def test_publish_flow(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            q = tmp / "content" / "blog" / "queue"
            write_post(q, "002-second", "second")
            write_post(q, "001-first", "first")
            args = ["--root", str(tmp), "--no-git"]
            self.assertEqual(pb.main(args + ["--dry-run", "--at", "2026-11-26T12:00:00+09:00"]), 0)
            self.assertTrue((q / "001-first").exists())
            self.assertEqual(pb.main(args + ["--at", "2026-11-26T12:00:00+09:00"]), 0)
            posts = tmp / "content" / "blog" / "posts"
            self.assertFalse((q / "001-first").exists())
            for l in blog.LANGS:
                m, _ = blog.parse((posts / "first" / (l + ".md")).read_text(encoding="utf-8"))
                self.assertEqual((m["date"], m["published"]), ("2026-11-26", "2026-11-26T12:00:00+09:00"))
                self.assertEqual(m["copy_review"], "iris 2026-10-29")
            first, = blog.load_posts(tmp)
            self.assertEqual(set(first["files"]), set(blog.LANGS))
            with patch.dict(bs.PATH):
                files, _ = blog.build(bs, bs.load(), tmp)
            for lang in ("zh-Hant", "th", "tr"):
                self.assertIn(f"<h1>T {lang}</h1>", files[f"{lang}/blog/first/index.html"])
                self.assertIn(f'T {lang}</a>', files[f"{lang}/journal/index.html"])
                self.assertIn(f'"inLanguage": "{lang}"', files[f"{lang}/blog/first/index.html"])
            # same KST day -> skipped; next day -> second
            self.assertEqual(pb.main(args + ["--at", "2026-11-26T15:00:00+09:00"]), 0)
            self.assertTrue((q / "002-second").exists())
            self.assertEqual(pb.main(args + ["--at", "2026-11-27T12:00:00+09:00"]), 0)
            got = blog.load_posts(tmp)
            self.assertEqual([(p["slug"], p["no"]) for p in got], [("second", 2), ("first", 1)])
            self.assertEqual(pb.main(args + ["--at", "2026-11-28T12:00:00+09:00"]), pb.EMPTY_QUEUE_RC)  # empty queue -> non-zero, no publish
        finally:
            shutil.rmtree(tmp)

    def test_settings_waits_for_missing_translations(self):
        """A draft whose th/tr/zh-Hant files are missing is skipped by the publisher, not a hard error (2026-12-22)."""
        with tempfile.TemporaryDirectory() as tmp:
            slug = "finding-your-way-around-settings"
            queue = Path(tmp) / "content" / "blog" / "queue"
            folder = "029-" + slug
            post = write_post(queue, folder, slug, langs=blog.LEGACY_LANGS)
            original = {p.name: p.read_bytes() for p in post.iterdir()}
            args = ["--root", tmp, "--no-git", "--at", "2026-12-03T13:00:00+09:00"]
            for mode in (["--dry-run"], []):
                output = io.StringIO()
                with redirect_stderr(output):
                    self.assertEqual(pb.main(args + mode), pb.NO_PUBLISHABLE_RC)
                for lang in blog.EXTRA_LANGS:
                    self.assertIn(lang + ".md", output.getvalue())
                self.assertIn(": missing", output.getvalue())
                self.assertEqual({p.name: p.read_bytes() for p in post.iterdir()}, original)
                self.assertFalse((queue.parent / "posts").exists())

    def test_publish_refuses_unreviewed_languages(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = Path(tmp) / "content" / "blog" / "queue"
            post = write_post(queue, "001-first", "first")
            for lang, replacement in (("ko", ""), ("zh-Hant", 'copy_review: " "\n')):
                path = post / (lang + ".md")
                path.write_text(path.read_text(encoding="utf-8").replace("copy_review: iris 2026-10-29\n", replacement), encoding="utf-8")
            write_post(queue, "002-second", "second")
            with self.assertRaisesRegex(blog.BlogError, r"ko\.md: missing `copy_review`.*zh-Hant\.md: missing `copy_review`"):
                pb.validate(post, "first", tmp)
            args = ["--root", tmp, "--no-git", "--at", "2026-11-27T13:00:00+09:00"]
            # A --slug run only looks at that post: it is unpublishable, so the walk fails (never a silent skip).
            self.assertEqual(pb.main(args + ["--dry-run", "--slug", "first"]), pb.NO_PUBLISHABLE_RC)
            self.assertEqual(pb.main(args + ["--slug", "first", "--force"]), pb.NO_PUBLISHABLE_RC)
            # Without --slug the unreviewed head does not block the reviewed post behind it.
            self.assertEqual(pb.main(args + ["--no-skips"]), pb.NO_PUBLISHABLE_RC)  # --no-skips: a skipped post is a failure
            self.assertEqual(pb.main(args), 0)
            self.assertTrue(post.is_dir())
            self.assertTrue((queue.parent / "posts" / "second" / "en.md").is_file())
            self.assertFalse((queue.parent / "posts" / "first").exists())

    def test_publish_refuses_bad(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            q = tmp / "content" / "blog" / "queue"
            write_post(q, "001-leaky", "leaky", bad="see /Users/me/x")
            self.assertEqual(pb.main(["--root", str(tmp), "--no-git"]), pb.NO_PUBLISHABLE_RC)
            self.assertTrue((q / "001-leaky").exists())
            shutil.rmtree(q / "001-leaky")
            d = write_post(q, "001-short", "short")
            (d / "th.md").unlink()
            self.assertEqual(pb.main(["--root", str(tmp), "--no-git"]), pb.NO_PUBLISHABLE_RC)
        finally:
            shutil.rmtree(tmp)

    def test_lint_skips_incomplete_posts_like_the_publisher(self):
        """C1: the queue lint must not demand more than the publisher. A head the publisher would skip (e.g. a translation
        whose `copy_review` is a dateless placeholder) is a WARN, not a failure, as long as a later post is publishable."""
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            head = write_post(q, "029-head", "head")
            (head / "th.md").write_text(                                     # dateless copy_review -> publisher skips it
                (head / "th.md").read_text(encoding="utf-8").replace("copy_review: iris 2026-10-29\n", "copy_review: 검수 대기\n"),
                encoding="utf-8")
            write_post(q, "030-next", "next")
            with patch.object(blog, "BLOG", q.parent):
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(blog.main(), 0)                          # a skippable head does not fail the lint
            text = out.getvalue()
            self.assertIn("would be skipped by the publisher", text)
            self.assertIn("030-next is publishable", text)
            self.assertNotIn("BAD", text)
            # a queue of nothing but skippable posts is a loud WARN, not a failure (the publisher would exit 66)
            shutil.rmtree(q / "030-next")
            with patch.object(blog, "BLOG", q.parent):
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(blog.main(), 0)
            self.assertIn("warn queue has no publishable post yet", out.getvalue())

    def test_publish_survives_the_real_repo_test_step_with_a_skippable_post(self):
        """C1 reproduction on the real path: with build_site.py present the publisher runs the build + `unittest discover`
        step (never skipped). A queue of [complete, one-language-short] must publish the complete one (rc 0), and
        [one-language-short, complete] must publish the second (rc 0) - the unfinished post left in the queue must not fail
        the test step and roll the publish back."""
        with tempfile.TemporaryDirectory() as tmp:
            # a stub build_site.py + a tests/ dir with one passing test make the publisher take its real build-and-test branch
            (Path(tmp) / "scripts").mkdir()
            (Path(tmp) / "scripts" / "build_site.py").write_text("import sys; print('ok'); sys.exit(0)\n", encoding="utf-8")
            (Path(tmp) / "tests").mkdir()
            (Path(tmp) / "tests" / "test_stub.py").write_text(
                "import unittest\n\nclass Stub(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n",
                encoding="utf-8")
            q = Path(tmp) / "content" / "blog" / "queue"
            short = write_post(q, "029-short", "short")
            for lang in ("th", "tr", "zh-Hant"):                             # one language short -> the publisher skips it
                (short / (lang + ".md")).unlink()
            write_post(q, "030-complete", "complete")
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(pb.main(["--root", tmp, "--no-git", "--at", "2026-12-06T13:00:00+09:00"]), 0)
            self.assertTrue((q.parent / "posts" / "complete" / "en.md").is_file())
            self.assertTrue(short.is_dir())                                  # the unfinished post stays queued, untouched
            # now the reverse order: the unfinished post is now the head, a fresh complete post behind it
            for lang in ("th", "tr", "zh-Hant"):                             # finish "short" so both are complete
                write_post(q, "029-short", "short", langs=[lang])
            write_post(q, "031-complete", "complete2")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(pb.main(["--root", tmp, "--no-git", "--at", "2026-12-07T13:00:00+09:00"]), 0)
            self.assertTrue((q.parent / "posts" / "short" / "en.md").is_file())

    def test_copy_review_needs_a_name_and_date(self):
        """C2: only `<name> YYYY-MM-DD` counts as reviewed; a dateless placeholder (e.g. `검수 대기`) is unreviewed."""
        self.assertTrue(blog.copy_review_ok({"copy_review": "iris 2026-11-29"}))
        for bad in ("검수 대기", "iris", "2026-11-29", "", "iris 26-11-29", "iris 2026/11/29"):
            self.assertFalse(blog.copy_review_ok({"copy_review": bad}), bad)
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            post = write_post(q, "030-pending", "pending")                  # complete draft, copy_review replaced below
            (post / "th.md").write_text(
                (post / "th.md").read_text(encoding="utf-8").replace("copy_review: iris 2026-10-29\n", ""),
                encoding="utf-8")
            write_post(q, "031-ready", "ready")
            err = io.StringIO()
            with redirect_stderr(err):
                rc = pb.main(["--root", tmp, "--no-git", "--at", "2026-12-06T13:00:00+09:00"])
            self.assertEqual(rc, 0)                                           # the unreviewed draft is skipped, not fatal
            self.assertIn("skipping 030-pending", err.getvalue())
            self.assertIn("copy_review", err.getvalue())
            self.assertTrue(post.is_dir())
            self.assertTrue((q.parent / "posts" / "ready" / "en.md").is_file())
            self.assertFalse((q.parent / "posts" / "pending").exists())

    def test_skipped_posts_leave_a_lasting_warning(self):
        """W1: a skipped post must not be silent behind a successful publish -> a warning file that survives success."""
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            head = write_post(q, "029-head", "head", langs=blog.LEGACY_LANGS)   # missing th/tr/zh-Hant -> skipped
            for lang in blog.EXTRA_LANGS:                                      # but with a dateless placeholder
                p = head / (lang + ".md")
                write_post(q, "029-head", "head", langs=[lang])
                (p).write_text((p).read_text(encoding="utf-8").replace(
                    "copy_review: iris 2026-10-29\n", "copy_review: 검수 대기\n"), encoding="utf-8")
            write_post(q, "030-next", "next")
            args = ["--root", tmp, "--no-git", "--at", "2026-12-06T13:00:00+09:00"]
            warn = pb.skipped_alert_path(tmp)
            err = io.StringIO()
            with redirect_stderr(err):
                self.assertEqual(pb.main(args), 0)                           # the post behind it publishes fine
            self.assertTrue(warn.is_file())                                  # ... but the skip is still recorded
            self.assertIn("029-head", warn.read_text(encoding="utf-8"))
            self.assertIn("WARN 1 post(s) skipped", err.getvalue())
            # refill the skipped head; the next publish has no skips and clears the warning
            for lang in blog.EXTRA_LANGS:
                write_post(q, "029-head", "head", langs=[lang])
            with redirect_stderr(io.StringIO()):
                self.assertEqual(pb.main(["--root", tmp, "--no-git", "--at", "2026-12-07T13:00:00+09:00"]), 0)
            self.assertTrue((q.parent / "posts" / "head" / "en.md").is_file())
            self.assertFalse(warn.exists())

    def test_refill_removes_the_skipped_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            bad = write_post(q, "029-head", "head", langs=blog.LEGACY_LANGS)  # missing th/tr/zh-Hant
            write_post(q, "030-next", "next")
            warn = pb.skipped_alert_path(tmp)
            with redirect_stderr(io.StringIO()):
                self.assertEqual(pb.main(["--root", tmp, "--no-git", "--at", "2026-12-06T13:00:00+09:00"]), 0)  # 030 publishes
            self.assertTrue(warn.is_file())                                  # 029 was skipped -> warning written
            for lang in blog.EXTRA_LANGS:                                    # finish 029's translations
                write_post(q, "029-head", "head", langs=[lang])
            with redirect_stderr(io.StringIO()):
                self.assertEqual(pb.main(["--root", tmp, "--no-git", "--at", "2026-12-07T13:00:00+09:00"]), 0)
            self.assertTrue((q.parent / "posts" / "head" / "en.md").is_file())
            self.assertFalse(warn.exists())                                  # the publisher reports no skips -> cleared
            self.assertFalse(bad.exists())                                   # the post moved out of the queue

    def test_build_pages(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for i in range(12):
                langs = blog.LEGACY_LANGS + (["zh-Hant"] if i == 11 else [])
                post = write_post(tmp / "content" / "blog" / "posts", "p%02d" % i, "p%02d" % i,
                                  published="2026-10-%02dT12:00:00+09:00" % (i + 1), langs=langs)
                for lang in langs:
                    f = post / (lang + ".md")
                    text = f.read_text(encoding="utf-8").replace("date: 2026-10-29", "date: 2026-10-%02d" % (i + 1))
                    if lang == "zh-Hant":
                        text = re.sub(r"^(translation_of|published):.*\n", "", text, flags=re.M).replace("Hello", "Translated")
                    f.write_text(text, encoding="utf-8")
            files, extra = blog.build(bs, bs.load(), tmp)
            self.assertIn("journal/index.html", files)
            self.assertIn("journal/page/2/index.html", files)
            self.assertNotIn("ko/journal/page/11/index.html", files)
            self.assertIn("ko/blog/p11/index.html", files)  # post URLs stay under /blog/<slug>/
            translated = files["zh-Hant/blog/p11/index.html"]
            self.assertIn("<h1>T zh-Hant</h1>", translated)
            self.assertIn("Translated <strong>world</strong>", translated)
            self.assertIn('"inLanguage": "zh-Hant"', translated)
            self.assertIn("T zh-Hant</a>", files["zh-Hant/journal/index.html"])
            fallback = files["th/blog/p11/index.html"]
            self.assertIn("<h1>T en</h1>", fallback)
            self.assertIn("Hello <strong>world</strong>", fallback)
            self.assertIn('"inLanguage": "en"', fallback)
            self.assertIn("blog/feed.xml", files)
            page = files["ja/blog/p00/index.html"]
            self.assertEqual(page.count('<link rel="alternate" hreflang="'), 12 + 1)  # 12 langs + x-default
            self.assertIn('"@type": "BlogPosting"', page)
            self.assertIn('"inLanguage": "ja"', page)
            self.assertIn("datePublished\": \"2026-10-01T12:00:00+09:00", page)
            self.assertIn('rel="canonical" href="https://iltonggi.ipe.rest/ja/blog/p00/"', page)
            self.assertIn("No. 1", page)
            self.assertIn("No. 12", files["journal/index.html"])
            old = files["blog/index.html"]  # legacy list address: same content, canonical -> journal, noindex, not in the sitemap
            self.assertIn('rel="canonical" href="https://iltonggi.ipe.rest/journal/"', old)
            self.assertIn("noindex", old)
            self.assertIn("No. 12", old)
            self.assertIn('"@id": "https://ipe.rest/#organization"', page)
            self.assertIn('"@type": "BreadcrumbList"', page)
            self.assertIn('"@type": "ImageObject"', page)
            self.assertIn("post-nav", page)
            self.assertIn("post-more", files["ja/blog/p05/index.html"])
            self.assertIn("blog/p11/", files["llms.txt"])
            sm = bs.sitemap(extra)
            self.assertIn("<lastmod>2026-10-01</lastmod>", sm)
            self.assertNotIn("<priority>0.7</priority>", sm.split("/blog/")[1])
            self.assertIn("<loc>https://iltonggi.ipe.rest/journal/</loc>", sm)
            self.assertIn("<loc>https://iltonggi.ipe.rest/ko/journal/page/2/</loc>", sm)
            self.assertNotIn("<loc>https://iltonggi.ipe.rest/blog/</loc>", sm)
            p2 = files["journal/page/2/index.html"]
            self.assertIn("No. 2 ", p2)
            self.assertNotIn("No. 12 ", p2)
            self.assertIn('rel="prev"', p2)
        finally:
            bs.PATH.clear()
            bs.PATH.update({"home": "/", "privacy": "/privacy/", "terms": "/terms/", "support": "/support/"})
            shutil.rmtree(tmp)

    def test_new_published_post_requires_all_translations(self):
        with tempfile.TemporaryDirectory() as tmp:
            post = write_post(tmp, "new", "new", published="2026-11-26T12:00:00+09:00", langs=blog.LEGACY_LANGS)
            for path in post.glob("*.md"):
                path.write_text(path.read_text(encoding="utf-8").replace("date: 2026-10-29", "date: 2026-11-26"), encoding="utf-8")
            with self.assertRaisesRegex(blog.BlogError, r"zh-Hant\.md: missing; th\.md: missing; tr\.md: missing"):
                blog.check_post_files(post, "new")

    def test_live_check_uses_generated_alternates_and_article_language(self):
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")

        def generated(url):
            path = url[len(live.SITE) + 1:]
            return 200, (ROOT / path / "index.html").read_text(encoding="utf-8")

        with patch.object(live, "get", side_effect=generated):
            self.assertEqual(live.check("a-name-and-a-record", sitemap), [])
            self.assertEqual(live.check("why-a-phone-game-looks-cheap", sitemap), [])

        def with_bad_tags(url):
            status, page = generated(url)
            if "/th/" in url:
                page = page.replace('hreflang="x-default"', 'hreflang="en"')
                page = page.replace('"inLanguage": "th"', '"inLanguage": "en"')
            return status, page

        with patch.object(live, "get", side_effect=with_bad_tags):
            errors = live.check("a-name-and-a-record", sitemap)
        self.assertEqual(len(errors), 2, errors)
        self.assertIn("hreflang mismatch", errors[0])
        self.assertIn("inLanguage 'en' != 'th'", errors[1])


class SkippedState(unittest.TestCase):
    """C1/C2/W1: the skip record lives out of the repo, and --dry-run must write nothing (2026-12-06 review)."""

    def test_dry_run_writes_nothing(self):
        """C2: a dry run must not create or delete the skip record - the working tree (and ~/.ipe) is left untouched."""
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "blog-skipped.txt"
            with patch.dict("os.environ", {"ILTONGGI_SKIPPED_FILE": str(marker)}):
                self.assertEqual(pb.skipped_alert_path(tmp), marker)
                # a run that would skip a post (a dateless copy_review in the head) writes no record in a dry run
                q = Path(tmp) / "content" / "blog" / "queue"
                head = write_post(q, "029-head", "head")
                (head / "th.md").write_text(
                    (head / "th.md").read_text(encoding="utf-8").replace("copy_review: iris 2026-10-29\n", "copy_review: 검수 대기\n"),
                    encoding="utf-8")
                write_post(q, "030-next", "next")
                for args in ([], ["--slug", "next"]):
                    with redirect_stderr(io.StringIO()):
                        self.assertEqual(pb.main(["--root", tmp, "--no-git", "--dry-run", "--at", "2026-12-06T13:00:00+09:00"] + args), 0)
                    self.assertFalse(marker.exists())                       # never written
                # an existing record is left in place: a dry run does not clear it even when a real run would (no skips now)
                marker.write_text("existing\n", encoding="utf-8")
                shutil.rmtree(q / "029-head")
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(pb.main(["--root", tmp, "--no-git", "--dry-run", "--at", "2026-12-07T13:00:00+09:00"]), 0)
                self.assertTrue(marker.exists())                            # ... but the dry run did not
                self.assertEqual(marker.read_text(encoding="utf-8"), "existing\n")

    def test_skip_record_default_path_is_out_of_the_repo(self):
        with patch.dict("os.environ", {}, clear=True):
            p = pb.skipped_alert_path("/anything")
        self.assertTrue(p.is_absolute())
        self.assertNotIn("ops", p.parts)                                    # never inside the repo tree
        self.assertEqual(p, Path.home() / ".ipe" / "queue" / "iltonggi" / "blog-skipped.txt")

    def test_queue_without_copy_review_is_a_draft_not_an_error(self):
        """A queued post with no `copy_review` (review note pending) is a draft: the lint and publisher only warn/skip.

        The web repo (2026-12-22) queues drafts whose copy_review is added by the reviewer before publish, so a missing
        review note on a complete draft must not red the lint; the publisher still skips it (not publishable yet), and a
        real structure error in the same draft must still fail the lint.
        """
        self.assertFalse(blog.copy_review_ok({"copy_review": ""}))
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "content" / "blog" / "queue"
            post = write_post(q, "042-draft", "draft")
            for lang in blog.LANGS:
                path = post / (lang + ".md")
                path.write_text(path.read_text(encoding="utf-8").replace("copy_review: iris 2026-10-29\n", ""), encoding="utf-8")
            files = blog.check_post_files(post, "draft", published=False, allow_incomplete_queue=True)
            self.assertEqual(len(files), len(blog.LANGS))                  # the draft allowance lets a review note be missing
            with patch.object(blog, "BLOG", q.parent):
                out, err = io.StringIO(), io.StringIO()
                with redirect_stdout(out), redirect_stderr(err):
                    self.assertEqual(blog.main(), 0)                       # a draft without review is not a lint failure
            self.assertIn("ok  queue/042-draft", out.getvalue())
            self.assertIn("no publishable post", out.getvalue())           # but the publisher would skip it
            # A real structure error (slug mismatch) in that same draft must still fail the lint.
            bad = post / "th.md"
            bad.write_text(bad.read_text(encoding="utf-8").replace("slug: draft\n", "slug: other\n"), encoding="utf-8")
            with patch.object(blog, "BLOG", q.parent):
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(blog.main(), 1)
            self.assertIn("BAD queue/042-draft", out.getvalue())
            self.assertIn("th.md: slug 'other' != folder slug 'draft'", out.getvalue())

    def test_skip_state_out_of_repo_git_regression(self):
        """C1: two real ticks over a local bare remote. day1 skips a queued post and must leave NO skip file in the repo
        (so `git add -A` cannot commit or publish it), and day2's delete must not trip the "no deleted files outside the
        queue" guard: both ticks rc 0, and the pushed history contains no skip file (2026-12-06 review C1)."""
        with tempfile.TemporaryDirectory() as tmp:
            skip_file = Path(tmp) / "state" / "blog-skipped.txt"

            def git(*args, cwd):
                return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, check=True).stdout.strip()

            remote = Path(tmp) / "remote.git"
            work = Path(tmp) / "work"
            work.mkdir()
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            git("init", "-q", cwd=work)
            git("config", "user.email", "t@example.com", cwd=work)
            git("config", "user.name", "t", cwd=work)
            git("checkout", "-q", "-b", "main", cwd=work)
            (work / "README.md").write_text("x\n", encoding="utf-8")
            git("add", "-A", cwd=work)
            git("commit", "-qm", "init", cwd=work)
            git("remote", "add", "origin", str(remote), cwd=work)
            git("push", "-q", "origin", "main", cwd=work)
            git("branch", "--set-upstream-to=origin/main", "main", cwd=work)  # publish_blog.py runs `git pull --ff-only`
            q = work / "content" / "blog" / "queue"
            head = write_post(q, "001-head", "head", langs=blog.LEGACY_LANGS)   # missing th/tr/zh-Hant -> skipped
            write_post(q, "002-next", "next")
            git("add", "-A", cwd=work)
            git("commit", "-qm", "queue day1", cwd=work)
            git("push", "-q", "origin", "main", cwd=work)
            with patch.dict("os.environ", {"ILTONGGI_SKIPPED_FILE": str(skip_file)}):
                args = ["--root", str(work), "--at", "2026-12-06T13:00:00+09:00"]
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(pb.main(args), 0)                      # day1: publishes 002, skips 001
                self.assertTrue(skip_file.is_file())                        # the skip is recorded...
                self.assertNotIn("ops", git("show", "--name-only", "HEAD", cwd=work))  # ...but not in the commit
                self.assertNotIn("blog-skipped", git("ls-files", cwd=work))  # never tracked
                self.assertEqual(git("status", "--porcelain", cwd=work), "")  # tree clean -> the skip file is out of the repo
                for lang in blog.EXTRA_LANGS:                              # refill 001 -> day2 has no skips
                    write_post(q, "001-head", "head", langs=[lang])
                git("add", "-A", cwd=work)
                git("commit", "-qm", "queue day2", cwd=work)
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(pb.main(["--root", str(work), "--at", "2026-12-07T13:00:00+09:00"]), 0)  # day2 publishes 001
            self.assertFalse(skip_file.exists())                            # day2's clear deleted the out-of-repo file, rc 0
            names = git("log", "--name-only", "--pretty=format:", cwd=work)
            self.assertNotIn("blog-skipped", names)
            self.assertNotIn("ops/alert", names)


if __name__ == "__main__":
    unittest.main()
