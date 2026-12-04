"""Small independent fixtures; no model, database or production data required."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from legal_numbering import canonical_number, is_quoted_number
from legal_parser import extract_provisions
from query_router import route_query
from retrieval import retrieve, search


class NumberingTests(unittest.TestCase):
    def test_suffixes(self):
        for marker, expected in [("5.", "5"), ("6)", "6"), ("1a.", "1a"),
                                 ("1 bis.", "1a"), ("1bis", "1a"), ("1 ter.", "1b"),
                                 ("1 quater.", "1c"), ("1 quinquies.", "1d"),
                                 ("1 sexies.", "1e"), ("2 septies.", "2f"),
                                 ("3 octies.", "3g"), ("4 nonies.", "4h"), ("5 decies.", "5i")]:
            with self.subTest(marker=marker):
                self.assertEqual(canonical_number(marker), expected)

    def test_quotes_and_invalid(self):
        for marker in ("‘5.", "«5.", "not a number", "1 unknown"):
            with self.subTest(marker=marker):
                with self.assertRaises(ValueError):
                    canonical_number(marker)
        self.assertTrue(is_quoted_number("‘5."))
        self.assertTrue(is_quoted_number("«5."))
        self.assertFalse(is_quoted_number("5."))

    def test_bilingual_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            ids = []
            for marker, quote in [("1a.", "‘5."), ("1 <span>bis</span>.", "«5.")]:
                path = Path(tmp) / "fixture.html"
                path.write_text(f'<div class="eli-subdivision" id="art_9"><p class="title-article-norm">Article 9</p><div class="norm"><span class="no-parag">{marker}</span> obligation</div><div class="norm"><span class="no-parag">{quote}</span> quoted amendment</div></div>', encoding="utf-8")
                records = extract_provisions(path)
                self.assertIn("quoted amendment", records[0]["text"])
                self.assertEqual(len(records), 2)
                ids.append([r["provision_id"] for r in records])
            self.assertEqual(ids[0], ids[1])
            self.assertEqual(ids[0], ["art_9", "art_9_1a"])

    def test_routing_and_zero_scores(self):
        class ZeroIndex:
            def get_scores(self, tokens):
                return [0.0]
        records = [{"provision_id": "art_5_1b"}]
        self.assertEqual(route_query("Article 5(1 ter)"), ("reference", "art_5_1b"))
        self.assertEqual(route_query("Article 4 bis"), ("reference", "art_4a"))
        self.assertEqual(route_query("Article premier"), ("reference", "art_1"))
        self.assertEqual(retrieve("Article 5(1b)", records, ZeroIndex()), ("reference", records))
        self.assertEqual(retrieve("3", records, ZeroIndex()), ("clarify", []))
        self.assertEqual(search("xyzabcdef", records, ZeroIndex()), [])


if __name__ == "__main__":
    unittest.main()
