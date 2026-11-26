import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "ops"))
import blog  # noqa: E402
import build_site as bs  # noqa: E402
import publish_blog as pb  # noqa: E402
import slot_gate as sg  # noqa: E402


def write_post(base, folder, slug, published=None, bad=None, pad=310):
    d = Path(base) / folder
    d.mkdir(parents=True, exist_ok=True)
    for l in blog.LANGS:
        tr = "" if l in blog.ORIGINALS else "translation_of: en\n"
        pub = "published: %s\n" % published if published else ""
        body = "Hello **world** and [home](/).\n\n## Part\n\n- a\n- b\n\n" + "word " * pad
        if bad and l == "de":
            body += "\n" + bad + "\n"
        (d / (l + ".md")).write_text(
            "---\ntitle: T %s\ndescription: D %s\ndate: 2026-10-29\nslug: %s\nlang: %s\ncopy_review: iris\n%s%s---\n\n%s" % (l, l, slug, l, tr, pub, body),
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
            self.assertEqual(pb.main(["--root", str(tmp), "--no-git", "--at", "2026-10-30T12:00:00+09:00"]), 1)
            self.assertTrue((q / "001-short").exists())  # nothing moved
        finally:
            shutil.rmtree(tmp)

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
                self.assertEqual(m["copy_review"], "iris")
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
            with patch.dict("os.environ", {"ILTONGGI_BLOG_ANYTIME": "0"}):
                self.assertEqual(pb.main(args + ["--at", "2026-11-28T12:00:00+09:00"]), 0)  # manual empty queue
        finally:
            shutil.rmtree(tmp)

    def test_scheduled_empty_queue_retries_until_a_post_exists(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ", {"ILTONGGI_BLOG_ANYTIME": "1"}):
            state = Path(tmp) / "slot.json"
            sg.save_state(state, {"date": "2026-11-26", "time": "16:00", "published": False})
            args = ["--root", tmp, "--no-git"]

            def tick(time, dry_run=False):
                now = sg.dt.datetime.fromisoformat("2026-11-26T%s:00+09:00" % time)

                def publisher(_wrapper, dry):
                    return pb.main(args + ["--at", now.isoformat()] + (["--dry-run"] if dry else []))

                return sg.run(now, state, publisher=publisher, dry_run=dry_run)

            self.assertEqual(tick("16:00", dry_run=True), 0)
            self.assertFalse(sg.load_state(state)["published"])
            self.assertEqual(tick("16:00"), 1)
            self.assertFalse(sg.load_state(state)["published"])
            write_post(Path(tmp) / "content" / "blog" / "queue", "001-first", "first")
            self.assertEqual(tick("16:15"), 0)
            self.assertTrue(sg.load_state(state)["published"])
            self.assertEqual(pb.queue_dirs(tmp), [])
            self.assertEqual(tick("16:30"), 0)
            # A state file recovered after publication can also complete with an empty queue.
            sg.save_state(state, {"date": "2026-11-26", "time": "16:00", "published": False})
            self.assertEqual(tick("16:45"), 0)
            self.assertTrue(sg.load_state(state)["published"])

    def test_publish_refuses_unreviewed_languages(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = Path(tmp) / "content" / "blog" / "queue"
            post = write_post(queue, "001-first", "first")
            for lang, replacement in (("ko", ""), ("zh-Hant", "copy_review: \n")):
                path = post / (lang + ".md")
                path.write_text(path.read_text(encoding="utf-8").replace("copy_review: iris\n", replacement), encoding="utf-8")
            write_post(queue, "002-second", "second")
            with self.assertRaisesRegex(blog.BlogError, r"missing `copy_review`: ko\.md, zh-Hant\.md"):
                pb.validate(post, "first", tmp)
            args = ["--root", tmp, "--no-git", "--at", "2026-11-27T13:00:00+09:00"]
            self.assertEqual(pb.main(args + ["--dry-run"]), 1)
            self.assertEqual(pb.main(args + ["--slug", "first", "--force"]), 1)
            self.assertEqual(pb.main(args), 1)
            self.assertTrue(post.is_dir())
            self.assertFalse((queue.parent / "posts").exists())

    def test_publish_refuses_bad(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            q = tmp / "content" / "blog" / "queue"
            write_post(q, "001-leaky", "leaky", bad="see /Users/me/x")
            self.assertEqual(pb.main(["--root", str(tmp), "--no-git"]), 1)
            self.assertTrue((q / "001-leaky").exists())
            shutil.rmtree(q / "001-leaky")
            d = write_post(q, "001-short", "short")
            (d / "th.md").unlink()
            self.assertEqual(pb.main(["--root", str(tmp), "--no-git"]), 1)
        finally:
            shutil.rmtree(tmp)

    def test_build_pages(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for i in range(12):
                write_post(tmp / "content" / "blog" / "posts", "p%02d" % i, "p%02d" % i, published="2026-10-%02dT12:00:00+09:00" % (i + 1))
                for l in blog.LANGS:  # date must match published day
                    f = tmp / "content" / "blog" / "posts" / ("p%02d" % i) / (l + ".md")
                    f.write_text(f.read_text(encoding="utf-8").replace("date: 2026-10-29", "date: 2026-10-%02d" % (i + 1)), encoding="utf-8")
            files, extra = blog.build(bs, bs.load(), tmp)
            self.assertIn("journal/index.html", files)
            self.assertIn("journal/page/2/index.html", files)
            self.assertNotIn("ko/journal/page/11/index.html", files)
            self.assertIn("ko/blog/p11/index.html", files)  # post URLs stay under /blog/<slug>/
            self.assertIn("<h1>T en</h1>", files["th/blog/p11/index.html"])  # legacy article fallback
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


if __name__ == "__main__":
    unittest.main()
