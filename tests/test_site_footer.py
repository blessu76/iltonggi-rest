import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "vendor"))
import build_site as bs  # noqa: E402

NAV = re.compile(r'<nav class="nav".*?</nav>', re.S)
FOOT_LINKS = re.compile(r'<nav class="footer-links".*?</nav>', re.S)
FOOT_LANGS = re.compile(r'<nav[^>]*class="foot-langs.*?</nav>', re.S)
NOSCRIPT = re.compile(r'<noscript>.*?</noscript>', re.S)
HREFLANG_LINK = re.compile(r'<a [^>]*hreflang=')
OPTION = re.compile(r'<option value="[^"]*" lang="([^"]+)"( selected)?>')
LANG = re.compile(r'<html lang="([^"]+)"')


class SiteFooterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {
            name: html for name, html in bs.build().items()
            if name.endswith(".html") and 'http-equiv="refresh"' not in html
        }

    def test_scan_covers_every_language_and_page(self):
        self.assertGreaterEqual(len(self.pages), 12 * len(bs.PAGES))

    def test_header_nav_has_no_legal_links(self):
        for name, html in self.pages.items():
            for nav in NAV.findall(html):
                self.assertNotIn("/privacy/", nav, name)
                self.assertNotIn("/terms/", nav, name)

    def test_footer_links_include_privacy_and_terms(self):
        for name, html in self.pages.items():
            links = FOOT_LINKS.findall(html)
            self.assertEqual(len(links), 1, name)
            self.assertIn("/privacy/", links[0], name)
            self.assertIn("/terms/", links[0], name)

    def test_language_selector_has_twelve_options_and_current_language(self):
        for name, html in self.pages.items():
            nav = FOOT_LANGS.findall(html)
            self.assertEqual(len(nav), 1, name)
            self.assertIn("<select", nav[0], name)
            self.assertIn(LANG.search(html).group(1), bs.LANGS, name)
            current = LANG.search(html).group(1)
            options = OPTION.findall(nav[0])
            self.assertEqual(len(options), 12, name)
            selected = [lang for lang, sel in options if sel]
            self.assertEqual(selected, [current], name)

    def test_inline_language_links_only_inside_noscript(self):
        for name, html in self.pages.items():
            for nav in FOOT_LANGS.findall(html):
                self.assertFalse(HREFLANG_LINK.search(NOSCRIPT.sub("", nav)), name)
                self.assertEqual(len(HREFLANG_LINK.findall("".join(NOSCRIPT.findall(nav)))), 12, name)


if __name__ == "__main__":
    unittest.main()
