"""zh-Hant honorific: the reader is addressed politely as 您, never the plain 你.

Scope is the site's own copy — content/zh-Hant.json (home, support, privacy, terms strings)
and the pages built from it (home, support). Journal/blog article prose is the authors' voice
and keeps its own wording, so those pages are out of scope. Proper nouns, quotes and in-game
lines are allowed through the allowlist; there is none today, so the lists are empty.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site as bs  # noqa: E402

PLAIN = "你"  # the plain second person the site's copy must not use
POLITE = "您"  # the polite second person the site's copy should use

# Fragments where 你 is part of a proper noun, a quotation or a game line — none today.
# These are cut out of each string before the plain-you check, so any 你 left behind still fails.
ALLOWED_IN_CONTENT = ()

# Pages built from content/zh-Hant.json that carry the site's own copy (not article prose).
CORE_PAGES = ("zh-Hant/index.html", "zh-Hant/support/index.html")

# One 您 per place the honorific fix touched: a feature card, and privacy sections 1, 3 and 5.
def _privacy_section(zh, n):
    return "".join(zh["privacy"]["sections"][n - 1]["p"])


def content_strings():
    """Every string in content/zh-Hant.json, with a path for the failure message."""
    out = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, "%s/%s" % (path, k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, "%s[%d]" % (path, i))
        elif isinstance(node, str):
            out.append((path, node))

    walk(json.loads((ROOT / "content" / "zh-Hant.json").read_text(encoding="utf-8")), "zh-Hant")
    return out


class ContentHonorific(unittest.TestCase):
    def test_zh_hant_content_has_no_plain_you(self):
        for path, text in content_strings():
            remainder = text
            for ok in ALLOWED_IN_CONTENT:
                remainder = remainder.replace(ok, "")
            with self.subTest(path=path):
                self.assertNotIn(PLAIN, remainder, "%s still addresses the reader with 你" % path)

    def test_zh_hant_content_keeps_the_polite_you(self):
        """The honorific fix must be real: 您 sits in the feature card and privacy sections 1, 3 and 5."""
        zh = json.loads((ROOT / "content" / "zh-Hant.json").read_text(encoding="utf-8"))
        places = [
            ("feature[2]", zh["features"][2][1]),
            ("privacy section 1", _privacy_section(zh, 1)),
            ("privacy section 3", _privacy_section(zh, 3)),
            ("privacy section 5", _privacy_section(zh, 5)),
        ]
        for where, text in places:
            with self.subTest(where=where):
                self.assertIn(POLITE, text, "%s should address the reader politely with 您" % where)

    def test_twelve_language_json_still_shares_keys(self):
        """Guard the invariant the honorific fix relies on: only the copy changed, not the shape."""
        en = json.loads((ROOT / "content" / "en.json").read_text(encoding="utf-8"))
        zh = json.loads((ROOT / "content" / "zh-Hant.json").read_text(encoding="utf-8"))
        self.assertEqual(set(zh), set(en))


class BuiltPagesHonorific(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = bs.build()

    def test_core_zh_hant_pages_have_no_plain_you(self):
        for rel in CORE_PAGES:
            with self.subTest(rel=rel):
                self.assertNotIn(PLAIN, self.files[rel], "%s still shows 你 to the reader" % rel)

    def test_all_zh_hant_pages_have_no_plain_you(self):
        """Every built zh-Hant page outside blog and journal prose shows no 你 to the reader."""
        for rel, text in self.files.items():
            if rel.endswith(".html") and rel.split("/")[0] == "zh-Hant" and "blog" not in rel and "journal" not in rel:
                with self.subTest(rel):
                    self.assertNotIn(PLAIN, text)


if __name__ == "__main__":
    unittest.main()
