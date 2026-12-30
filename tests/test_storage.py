import json
import unittest
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

import storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.enterContext(chdir(directory))
        self.path = Path("habits.json")

    def test_missing_file_returns_empty_list(self):
        self.assertEqual(storage.load_habits(), [])
        self.assertFalse(self.path.exists())

    def test_tc09_round_trip(self):
        habits = [
            {"name": "Читать 20 минут", "completed": True},
            {"name": "Сделать зарядку", "completed": False},
        ]
        storage.save_habits(habits)
        saved = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(saved, habits)
        self.assertIs(saved[0]["completed"], True)
        self.assertIs(saved[1]["completed"], False)
        self.assertEqual(storage.load_habits(), habits)

    def test_load_existing_file(self):
        self.path.write_text('[{"name": "Бег", "completed": false}]', encoding="utf-8")
        self.assertEqual(storage.load_habits(), [{"name": "Бег", "completed": False}])

    def test_save_empty_list(self):
        storage.save_habits([])
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), [])
        self.assertEqual(storage.load_habits(), [])

    def test_save_replaces_previous_data(self):
        storage.save_habits([
            {"name": "Бег", "completed": False},
            {"name": "Чтение", "completed": True},
        ])
        updated = [{"name": "Бег", "completed": True}]
        storage.save_habits(updated)
        self.assertEqual(storage.load_habits(), updated)
        storage.save_habits([])
        self.assertEqual(storage.load_habits(), [])

    def assert_corrupt_file_preserved(self, content):
        self.path.write_bytes(content)
        with self.assertRaisesRegex(ValueError, r"Файл habits\.json повреждён"):
            storage.load_habits()
        self.assertEqual(self.path.read_bytes(), content)

    def test_corrupt_json_or_encoding(self):
        for content in (b"{", b"", b"   ", b"\xff"):
            with self.subTest(content=content):
                self.assert_corrupt_file_preserved(content)

    def test_corrupt_structure(self):
        valid = {"name": "Бег", "completed": False}
        for data in ({}, None, [None], [valid, "bad"], [{"completed": True}],
                     [{"name": "Бег"}]):
            with self.subTest(data=data):
                self.assert_corrupt_file_preserved(json.dumps(data).encode())

    def test_corrupt_fields(self):
        for name, status in (("", True), ("   ", False), (42, True),
                             ("Бег", 1), ("Бег", "false"), ("Бег", None)):
            with self.subTest(name=name, status=status):
                data = [{"name": name, "completed": status}]
                self.assert_corrupt_file_preserved(json.dumps(data).encode())
