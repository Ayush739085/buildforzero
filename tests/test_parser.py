"""Unit tests for parser.py (standard library only)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import parser


class TestItemPattern(unittest.TestCase):
    def _match(self, line):
        return parser.ITEM_PATTERN.match(line)

    def test_normal_link(self):
        m = self._match("* [Foo](https://example.com) - A tool")
        self.assertIsNotNone(m)
        self.assertEqual(m.group("name"), "Foo")
        self.assertEqual(m.group("url"), "https://example.com")
        self.assertEqual(m.group("desc"), "A tool")

    def test_dash_variants(self):
        for dash in ("-", "–", "—", ":"):
            m = self._match(f"* [Foo](https://example.com) {dash} desc")
            self.assertIsNotNone(m, dash)

    def test_url_with_parentheses(self):
        m = self._match("* [Foo](https://en.wikipedia.org/wiki/Foo_(bar)) - desc")
        self.assertIsNotNone(m)
        # regex captures up to the first closing paren, as documented
        self.assertEqual(m.group("url"), "https://en.wikipedia.org/wiki/Foo_(bar")

    def test_no_bullet_no_match(self):
        self.assertIsNone(self._match("Foo https://example.com"))


class TestSlugify(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(parser.slugify("Hello World"), "hello-world")

    def test_special_chars(self):
        self.assertEqual(parser.slugify("Foo & Bar!"), "foo-bar")

    def test_empty(self):
        self.assertEqual(parser.slugify(""), "")


class TestCategorySlug(unittest.TestCase):
    def test_known(self):
        self.assertEqual(parser.category_slug("Cloud Providers"), "cloud-providers")

    def test_fallback(self):
        self.assertEqual(parser.category_slug("Weird Stuff"), "weird-stuff")

    def test_empty_fallback(self):
        self.assertEqual(parser.category_slug(""), "other")


class TestDetectTags(unittest.TestCase):
    def test_no_credit_card_positive(self):
        self.assertIn("No Credit Card", parser.detect_tags("x", "no credit card needed", "cat"))

    def test_no_credit_card_negative(self):
        self.assertNotIn("No Credit Card", parser.detect_tags("x", "pay monthly", "cat"))

    def test_api_positive(self):
        self.assertIn("API", parser.detect_tags("x", "rest api", "cat"))

    def test_api_negative(self):
        self.assertNotIn("API", parser.detect_tags("x", "a gui app", "cat"))


class TestCleanText(unittest.TestCase):
    def test_strips_markdown_link(self):
        self.assertEqual(parser.clean_text("[name](http://x)"), "name")

    def test_strips_inline_code(self):
        self.assertEqual(parser.clean_text("`code`"), "code")

    def test_collapses_whitespace(self):
        self.assertEqual(parser.clean_text("a   b\n\nc"), "a b c")


class TestParseReadme(unittest.TestCase):
    MD = (
        "## Cloud\n"
        "### PaaS\n"
        "* [A](https://a.com) - desc A\n"
        "* [B](https://b.com) - desc B\n"
        "```\n"
        "* [Skip](https://skip.com) - inside code\n"
        "```\n"
        "* [A2](https://a.com) - duplicate url\n"
        "* malformed line\n"
        "## Database\n"
        "* [C](https://c.com) - db tool\n"
    )

    def test_code_block_skipped(self):
        tools, _ = parser.parse_readme(self.MD)
        self.assertFalse(any(t["name"] == "Skip" for t in tools))

    def test_duplicate_url_skipped(self):
        tools, _ = parser.parse_readme(self.MD)
        urls = [t["url"] for t in tools]
        self.assertEqual(urls.count("https://a.com"), 1)

    def test_h2_h3_category_naming(self):
        tools, cats = parser.parse_readme(self.MD)
        paas = next(t for t in tools if t["name"] == "A")
        self.assertEqual(paas["category"], "Cloud / PaaS")
        self.assertIn("Cloud / PaaS", cats)

    def test_malformed_line_skipped(self):
        tools, _ = parser.parse_readme(self.MD)
        self.assertEqual(len(tools), 3)

    def test_category_slug_present(self):
        tools, _ = parser.parse_readme(self.MD)
        self.assertTrue(all("category_slug" in t for t in tools))


class TestFetchReadme(unittest.TestCase):
    def test_success(self):
        fake = MagicMock()
        fake.read.return_value = b"hello"
        fake.headers.get_content_charset.return_value = "utf-8"
        fake.__enter__.return_value = fake
        fake.__exit__.return_value = False
        with patch("parser.urllib.request.urlopen", return_value=fake):
            self.assertEqual(parser.fetch_readme("http://x"), "hello")

    def test_http_error(self):
        import urllib.error
        with patch("parser.urllib.request.urlopen", side_effect=urllib.error.HTTPError("u", 404, "nf", {}, None)):
            with self.assertRaises(RuntimeError):
                parser.fetch_readme("http://x")

    def test_url_error(self):
        import urllib.error
        with patch("parser.urllib.request.urlopen", side_effect=urllib.error.URLError("boom")):
            with self.assertRaises(RuntimeError):
                parser.fetch_readme("http://x")


class TestBuildPayloadAndWrite(unittest.TestCase):
    def test_build_payload(self):
        tools = [{"id": "a-1", "name": "A", "url": "u", "category": "C", "category_slug": "c", "description": "d", "tags": []}]
        p = parser.build_payload(tools, ["C"])
        self.assertEqual(p["metadata"]["total_tools"], 1)
        self.assertEqual(p["tools"], tools)

    def test_write_json(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "sub" / "out.json"
            parser.write_json({"a": 1}, out)
            self.assertTrue(out.exists())
            self.assertEqual(json.loads(out.read_text()), {"a": 1})


if __name__ == "__main__":
    unittest.main()