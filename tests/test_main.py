import io
import unittest
from contextlib import chdir, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import main
import storage


class TerminalTest(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.enterContext(chdir(folder))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))

    def run_app(self, *answers):
        with patch("builtins.input", side_effect=answers):
            main.main()
        return self.output.getvalue()


class TestMenu(TerminalTest):
    def test_menu_and_exit(self):
        output = self.run_app("0")
        for item in ("1. Показать список привычек", "2. Добавить привычку",
                     "3. Отметить привычку выполненной", "4. Удалить привычку",
                     "5. Показать статистику", "0. Выйти из программы"):
            self.assertIn(item, output)
        self.assertTrue(output.rstrip().endswith("Работа программы завершена."))

    def test_invalid_choices_repeat_menu(self):
        output = self.run_app("", "  ", "abc", "-1", "6", "0")
        self.assertEqual(output.count("Неверный пункт меню"), 5)
        self.assertEqual(output.count("1. Показать список привычек"), 6)


class TestDisplay(TerminalTest):
    def test_empty_list(self):
        main.show_habits([])
        self.assertEqual(self.output.getvalue().strip(), "Список привычек пуст")

    def test_numbered_statuses(self):
        main.show_habits([{"name": "Бег", "completed": True},
                          {"name": "Чтение", "completed": False}])
        self.assertIn("1. [x] Бег\n2. [ ] Чтение", self.output.getvalue())

    def test_statistics(self):
        habits = [{"name": name, "completed": name == "Бег"}
                  for name in ("Бег", "Чтение", "Сон")]
        main.show_statistics(habits)
        for line in ("Всего привычек: 3", "Выполнено: 1", "Не выполнено: 2",
                     "Прогресс: 33.33%"):
            self.assertIn(line, self.output.getvalue())

    def test_empty_statistics(self):
        main.show_statistics([])
        self.assertIn("Прогресс: 0.00%", self.output.getvalue())


class TestIntegration(TerminalTest):
    def test_scenario_and_restart(self):
        output = self.run_app("2", "Читать 20 минут", "1", "3", "1", "5", "0")
        for text in ("Привычка добавлена", "1. [ ] Читать 20 минут",
                     "Привычка выполнена", "Прогресс: 100.00%"):
            self.assertIn(text, output)
        self.assertEqual(output.count("0. Выйти"), 5)
        self.output.truncate(0)
        self.output.seek(0)
        self.assertIn("1. [x] Читать 20 минут", self.run_app("1", "0"))

    def test_save_after_each_change(self):
        snapshots = []

        def save(habits):
            snapshots.append([h.copy() for h in habits])

        with patch("storage.save_habits", side_effect=save):
            output = self.run_app("2", "Бег", "3", "1", "3", "1", "4", "1", "0")
        self.assertEqual(snapshots, [[{"name": "Бег", "completed": False}],
                                     [{"name": "Бег", "completed": True}], []])
        self.assertIn("Привычка удалена", output)

    def test_delete_last_and_retry(self):
        storage.save_habits([{"name": "Бег", "completed": True}])
        output = self.run_app("4", "1", "4", "3", "0")
        self.assertIn("1. [x] Бег", output)
        self.assertEqual(output.count("Список привычек пуст"), 2)
        self.assertEqual(storage.load_habits(), [])

    def test_invalid_input_does_not_save(self):
        storage.save_habits([{"name": "Бег", "completed": False}])
        with patch("storage.save_habits") as save:
            output = self.run_app("2", "  ", "3", "abc", "4", "0", "3", "2",
                                  "4", "-1", "3", "", "1", "0")
            save.assert_not_called()
        self.assertIn("Название привычки не может быть пустым", output)
        self.assertEqual(output.count("Неверный номер привычки"), 5)
        self.assertIn("1. [ ] Бег", output)

    def test_corrupt_file_stops_before_menu(self):
        path = Path("habits.json")
        path.write_bytes(b"{")
        with patch("builtins.input", side_effect=AssertionError("Unexpected input")) as prompt:
            main.main()
            prompt.assert_not_called()
        self.assertIn("Файл habits.json повреждён", self.output.getvalue())
        self.assertEqual(path.read_bytes(), b"{")

    def test_failed_save_does_not_report_success(self):
        with patch("storage.save_habits", side_effect=PermissionError):
            output = self.run_app("2", "Бег", "0")
        self.assertIn("Не удалось сохранить", output)
        self.assertNotIn("Привычка добавлена", output)

