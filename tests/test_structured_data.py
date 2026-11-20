"""Structured data on the home and support pages: WebSite + VideoGame on every home, FAQPage on every support page (same text as the visible FAQ)."""
import html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site as bs  # noqa: E402

LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
FAQ_Q = re.compile(r'<h3 class="h3 faq-q">(.*?)</h3>\s*<p>(.*?)</p>', re.S)
TAGS = re.compile(r"<[^>]+>")
HOME_TAGS = ["en"] + bs.LANGS  # the root / is English; each language has its own home


def visible(fragment):
    return html.unescape(TAGS.sub("", fragment)).strip()


def blocks_of(text, kind):
    return [b for b in (json.loads(m) for m in LD.findall(text)) if b.get("@type") == kind]


class HomeData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = bs.build()

    def page(self, lang):
        return self.files["index.html"] if lang == "en" else self.files["%s/index.html" % lang]

    def test_website_on_every_home(self):
        for lang in HOME_TAGS:
            sites = blocks_of(self.page(lang), "WebSite")
            self.assertEqual(len(sites), 1, lang)
            s = sites[0]
            self.assertEqual(s["name"], bs.DATA[lang]["name"], lang)
            self.assertEqual(s["inLanguage"], lang, lang)
            self.assertEqual(s["url"], bs.SITE + ("/" if lang == "en" else "/%s/" % lang), lang)

    def test_videogame_on_every_home(self):
        for lang in HOME_TAGS:
            games = blocks_of(self.page(lang), "VideoGame")
            self.assertEqual(len(games), 1, lang)
            g = games[0]
            for k in ("name", "description", "genre", "gamePlatform", "operatingSystem", "url", "inLanguage"):
                self.assertTrue(g.get(k), "%s: %s" % (lang, k))
            self.assertEqual(g["gamePlatform"], "iOS", lang)
            self.assertEqual(g["operatingSystem"], "iOS", lang)
            self.assertEqual(g["inLanguage"], lang, lang)

    def test_no_price_rating_date_or_store_link(self):
        for lang in HOME_TAGS:
            for kind in ("WebSite", "VideoGame"):
                for b in blocks_of(self.page(lang), kind):
                    for k in ("offers", "aggregateRating", "datePublished", "releaseDate", "review"):
                        self.assertNotIn(k, b, "%s %s: %s" % (lang, kind, k))
            self.assertNotIn("apps.apple.com", self.page(lang).split("</head>")[0])


class SupportFaq(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = bs.build()

    def support_page(self, lang):
        return self.files["support/index.html"] if lang == "en" else self.files["%s/support/index.html" % lang]

    def test_faqpage_on_every_support_page_and_matches_visible_faq(self):
        for lang in ["en"] + bs.LANGS:
            text = self.support_page(lang)
            pages = blocks_of(text, "FAQPage")
            self.assertEqual(len(pages), 1, lang)
            shown = [(visible(q), visible(a)) for q, a in FAQ_Q.findall(text)]
            self.assertTrue(shown, lang)
            self.assertEqual(len(pages[0]["mainEntity"]), len(shown), lang)
            for item, (q, a) in zip(pages[0]["mainEntity"], shown):
                self.assertEqual(item["@type"], "Question", lang)
                self.assertEqual(item["name"], q, lang)
                self.assertEqual(item["acceptedAnswer"]["@type"], "Answer", lang)
                self.assertEqual(item["acceptedAnswer"]["text"], a, lang)
            self.assertEqual(pages[0]["inLanguage"], lang, lang)

    def test_faq_answer_has_no_leftover_placeholders(self):
        for lang in ["en"] + bs.LANGS:
            for b in blocks_of(self.support_page(lang), "FAQPage"):
                for item in b["mainEntity"]:
                    t = item["acceptedAnswer"]["text"]
                    self.assertNotRegex(t, r"\{(mail|privacy|gaoptout)\}|\[\[", lang)

    def test_jsonld_is_valid_json_and_safe_in_script(self):
        for lang in ["en"] + bs.LANGS:
            text = self.support_page(lang)
            for m in LD.findall(text):
                json.loads(m)
                self.assertNotIn("</script", m.lower())


if __name__ == "__main__":
    unittest.main()
