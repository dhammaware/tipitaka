#!/usr/bin/env python3
"""Kiểm dữ liệu Thắng Pháp tiếng Việt (không cần PDF)."""
import json
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data" / "vi-abhidhamma"
TYPES = {"heading", "centered", "para", "item", "number", "footnote"}


class ViAbhidhammaTest(unittest.TestCase):
    def test_editions(self):
        editions = [p for p in ROOT.iterdir() if p.is_dir()]
        self.assertTrue(editions)
        for edition in editions:
            collection = json.loads((edition / "collection.json").read_text(encoding="utf-8"))
            self.assertEqual(collection["edition"], edition.name)
            self.assertEqual([b["code"] for b in collection["books"]],
                             ["dhs", "vbh", "dhk", "pug", "kvu", "yam", "pat"])
            listed = [part for book in collection["books"] for part in book["parts"]]
            self.assertEqual(sorted(listed), sorted(p.stem for p in edition.glob("*.json") if p.stem != "collection"))
            for part in listed:
                data = json.loads((edition / f"{part}.json").read_text(encoding="utf-8"))
                self.assertEqual((data["id"], data["edition"]), (part, edition.name))
                self.assertTrue(data["blocks"], part)
                for block in data["blocks"]:
                    text = block["text"]
                    self.assertIn(block["type"], TYPES)
                    self.assertTrue(text, part)
                    self.assertEqual(text, unicodedata.normalize("NFC", text))
                    self.assertFalse(any("\ue000" <= c <= "\uf8ff" or c == "\ufffd" for c in text), (part, block["page"]))


if __name__ == "__main__":
    unittest.main()
