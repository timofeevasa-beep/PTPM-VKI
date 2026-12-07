import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from database import DatabaseRepository


class TestDatabaseAdd(unittest.TestCase):

    def setUp(self):
        self.db = DatabaseRepository(":memory:")

    def tearDown(self):
        self.db.close()

    def test_add_success(self):
        result = self.db.add(1, "Alice", "Привет")
        self.assertTrue(result)
        record = self.db.get_by_id(1)
        self.assertEqual(record["name"], "Alice")

    def test_add_duplicate_id_raises(self):
        self.db.add(1, "Alice", "Привет")
        with self.assertRaises(ValueError):
            self.db.add(1, "Bob", "Ещё")

    def test_add_invalid_type_raises(self):
        with self.assertRaises(TypeError):
            self.db.add("not_int", "Alice", "Привет")

    def test_add_empty_name_raises(self):
        with self.assertRaises(ValueError):
            self.db.add(1, "", "Привет")

    def test_add_long_message_raises(self):
        with self.assertRaises(ValueError):
            self.db.add(1, "Alice", "x" * 8097)


class TestDatabaseGet(unittest.TestCase):

    def setUp(self):
        self.db = DatabaseRepository(":memory:")
        self.db.add(1, "Alice", "Привет")
        self.db.add(2, "Bob", "Пока")
        self.db.add(3, "Alice", "Ещё раз")

    def tearDown(self):
        self.db.close()

    def test_get_by_id_found(self):
        record = self.db.get_by_id(1)
        self.assertEqual(record["name"], "Alice")

    def test_get_by_id_not_found(self):
        self.assertIsNone(self.db.get_by_id(999))

    def test_get_by_name_found(self):
        records = self.db.get_by_name("Alice")
        self.assertEqual(len(records), 2)

    def test_get_by_name_not_found(self):
        self.assertEqual(self.db.get_by_name("Nobody"), [])


class TestDatabaseUpdate(unittest.TestCase):

    def setUp(self):
        self.db = DatabaseRepository(":memory:")
        self.db.add(1, "Alice", "Старое сообщение")

    def tearDown(self):
        self.db.close()

    def test_update_success(self):
        self.db.update(1, "Новое сообщение")
        record = self.db.get_by_id(1)
        self.assertEqual(record["message"], "Новое сообщение")

    def test_update_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.db.update(999, "Что-то")

    def test_update_empty_message_raises(self):
        with self.assertRaises(ValueError):
            self.db.update(1, "")


class TestDatabaseDelete(unittest.TestCase):

    def setUp(self):
        self.db = DatabaseRepository(":memory:")
        self.db.add(1, "Alice", "Привет")

    def tearDown(self):
        self.db.close()

    def test_delete_success(self):
        self.assertTrue(self.db.delete(1))
        self.assertIsNone(self.db.get_by_id(1))

    def test_delete_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.db.delete(999)


if __name__ == "__main__":
    unittest.main()