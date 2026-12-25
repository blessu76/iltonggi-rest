"""English is canonical at the root: /en/ copies point their canonical at the root address and stay out of the sitemap,
hreflang en and x-default point at the root on every language page, and the kit's geocheck finds nothing (2026-12-26)."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "vendor"))
import blog  # noqa: E402
import build_site as bs  # noqa: E402
from ipe_web_kit import geocheck, sitemap as kit_sitemap  # noqa: E402

SITE = bs.SITE
CANON = re.compile(r'<link rel="canonical" href="([^"]+)">')
ALT = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">')


def head_links(page):
    return CANON.findall(page), dict(ALT.findall(page))


class CanonicalAndHreflang(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = bs.build()
        cls.post = blog.load_posts()[0]["slug"]

    def assert_page(self, rel, canonical, path):
        canon, alts = head_links(self.files[rel])
        self.assertEqual(canon, [canonical], rel)
        self.assertEqual(alts.get("en"), SITE + path, rel)
        self.assertEqual(alts.get("x-default"), SITE + path, rel)
        self.assertEqual(set(alts), set(bs.LANGS) | {"x-default"}, rel)
        for lang in bs.LANGS:
            if lang != "en":
                self.assertEqual(alts[lang], SITE + "/" + lang + path, rel)

    def test_root_english_is_canonical(self):
        for rel, path in (("index.html", "/"), ("support/index.html", "/support/"), ("journal/index.html", "/journal/"),
                          ("blog/%s/index.html" % self.post, "/blog/%s/" % self.post)):
            self.assert_page(rel, SITE + path, path)

    def test_en_copy_points_canonical_at_root(self):
        for rel, path in (("en/index.html", "/"), ("en/support/index.html", "/support/"), ("en/journal/index.html", "/journal/"),
                          ("en/blog/%s/index.html" % self.post, "/blog/%s/" % self.post)):
            self.assert_page(rel, SITE + path, path)
            self.assertIn('<meta property="og:url" content="%s">' % (SITE + path), self.files[rel], rel)

    def test_other_language_keeps_own_canonical_and_root_english(self):
        for lang in ("ko", "zh-Hant"):
            for path in ("/", "/support/", "/journal/", "/blog/%s/" % self.post):
                rel = lang + path.rstrip("/") + "/index.html" if path != "/" else lang + "/index.html"
                self.assert_page(rel, SITE + "/" + lang + path, path)

    def test_every_en_page_has_a_root_twin(self):
        """No /en/ page is left without a root English page (so none needs /en/ as its own canonical)."""
        en = [f[3:] for f in self.files if f.startswith("en/") and f.endswith(".html")]
        self.assertGreater(len(en), 40)
        self.assertEqual([f for f in en if f not in self.files], [])

    def test_blog_jsonld_uses_canonical_address(self):
        page = self.files["en/blog/%s/index.html" % self.post]
        self.assertIn('"url": "%s/blog/%s/"' % (SITE, self.post), page)
        self.assertNotIn('"url": "%s/en/' % SITE, page)


class Sitemap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = bs.build()["sitemap.xml"]
        cls.entries = kit_sitemap.parse_urlset(cls.text)

    def test_no_en_copies(self):
        self.assertNotIn(SITE + "/en/", self.text)
        locs = [e["loc"] for e in self.entries]
        self.assertEqual(len(locs), len(set(locs)))
        self.assertIn(SITE + "/", locs)

    def test_one_entry_per_language_per_page(self):
        groups = {}
        for e in self.entries:
            path = e["loc"][len(SITE):]
            head = path.split("/")[1] if path.count("/") > 1 else ""
            groups.setdefault(path[len(head) + 1:] if head in bs.LANGS else path, []).append(e["loc"])
        self.assertGreater(len(groups), 40)
        for path, locs in groups.items():
            self.assertEqual(len(locs), len(bs.LANGS), path)

    def test_kit_sitemap_check_is_clean(self):
        self.assertEqual(kit_sitemap.check(self.entries, langs=list(bs.LANGS)), [])


class FreshPost(unittest.TestCase):
    """A post the publisher adds tomorrow goes through the same generator and gets the same rules."""

    def test_new_post_follows_the_rules(self):
        src = sorted(d for d in (ROOT / "content" / "blog" / "posts").iterdir() if d.is_dir())[0]
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "content" / "blog" / "posts" / "a-brand-new-note"
            shutil.copytree(src, dst)
            for f in dst.glob("*.md"):
                f.write_text(re.sub(r"(?m)^slug: .*$", "slug: a-brand-new-note", f.read_text(encoding="utf-8")),
                             encoding="utf-8")
            saved = dict(bs.PATH)  # blog.build registers page keys in bs.PATH - keep other tests' view unchanged
            try:
                files, extra = blog.build(bs, bs.load(), tmp)
                sm = kit_sitemap.parse_urlset(bs.sitemap(extra))
            finally:
                bs.PATH.clear()
                bs.PATH.update(saved)
        path = "/blog/a-brand-new-note/"
        for rel, canonical in (("blog/a-brand-new-note/index.html", SITE + path), ("en/blog/a-brand-new-note/index.html", SITE + path),
                               ("ko/blog/a-brand-new-note/index.html", SITE + "/ko" + path)):
            canon, alts = head_links(files[rel])
            self.assertEqual(canon, [canonical], rel)
            self.assertEqual((alts["en"], alts["x-default"]), (SITE + path, SITE + path), rel)
        locs = [e["loc"] for e in sm]
        self.assertIn(SITE + path, locs)
        self.assertNotIn(SITE + "/en" + path, locs)
        self.assertEqual(kit_sitemap.check(sm, langs=list(bs.LANGS)), [])


class GeoCheck(unittest.TestCase):
    def test_committed_site_has_no_geo_problems(self):
        """Same call as scripts/check.sh step 3 (pages live at the repo root)."""
        self.assertEqual(geocheck.check_site(ROOT, host="iltonggi.ipe.rest"), [])


if __name__ == "__main__":
    unittest.main()
