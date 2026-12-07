import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from parser import ForumParser
from database import DatabaseRepository


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


class TestForumParser(unittest.TestCase):

    def setUp(self):
        self.parser = ForumParser()
        fixture_path = os.path.join(FIXTURES_DIR, "sample_forum.html")
        with open(fixture_path, "r", encoding="utf-8") as f:
            self.html = f.read()

    def test_parse_html_extracts_comments(self):
        comments = self.parser.parse_html(self.html)
        self.assertEqual(len(comments), 4)
        self.assertEqual(comments[0]["id"], 1)
        self.assertEqual(comments[0]["name"], "Alice")
        self.assertIn("<b>Python</b>", comments[0]["message"])

    def test_parse_html_groups_by_author(self):
        comments = self.parser.parse_html(self.html)
        alice_comments = [c for c in comments if c["name"] == "Alice"]
        self.assertEqual(len(alice_comments), 2)

    def test_parse_html_empty_html(self):
        comments = self.parser.parse_html("<html></html>")
        self.assertEqual(comments, [])

    def test_save_to_db(self):
        db = DatabaseRepository(":memory:")
        comments = self.parser.parse_html(self.html)
        added = self.parser.save_to_db(comments, db)
        self.assertEqual(added, 4)
        self.assertEqual(len(db.get_by_name("Alice")), 2)
        db.close()


if __name__ == "__main__":
    unittest.main()