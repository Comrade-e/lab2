import unittest

import tracker


def make_habits(total, completed):
    return [
        {"name": f"Habit {i + 1}", "completed": i < completed}
        for i in range(total)
    ]


class TestCalculateProgress(unittest.TestCase):
    def test_tc05_partial_completion(self):
        habits = make_habits(total=4, completed=2)
        self.assertEqual(tracker.calculate_progress(habits), 50)

    def test_tc06_all_completed(self):
        habits = make_habits(total=5, completed=5)
        self.assertEqual(tracker.calculate_progress(habits), 100)

    def test_tc07_none_completed(self):
        habits = make_habits(total=5, completed=0)
        self.assertEqual(tracker.calculate_progress(habits), 0)

    def test_tc08_empty_list(self):
        self.assertEqual(tracker.calculate_progress([]), 0)


class TestAddHabit(unittest.TestCase):
    def test_tc01_add_incomplete_habit(self):
        habits = []
        tracker.add_habit(habits, "Читать книгу")
        self.assertEqual(habits, [{"name": "Читать книгу", "completed": False}])

    def test_tc02_reject_blank_names_without_changes(self):
        for name in ("", "   ", "\t"):
            with self.subTest(name=name):
                habits = make_habits(1, 1)
                with self.assertRaisesRegex(ValueError, "Название привычки не может быть пустым"):
                    tracker.add_habit(habits, name)
                self.assertEqual(habits, make_habits(1, 1))

    def test_trim_outer_whitespace(self):
        habits = []
        tracker.add_habit(habits, "  Читать книгу  ")
        self.assertEqual(habits[0]["name"], "Читать книгу")

    def test_append_duplicate_preserving_previous_status(self):
        habits = [{"name": "Бег", "completed": True}]
        tracker.add_habit(habits, "Бег")
        self.assertEqual(habits, [
            {"name": "Бег", "completed": True},
            {"name": "Бег", "completed": False},
        ])


class TestCompleteHabit(unittest.TestCase):
    def test_tc03_complete_only_selected_habit(self):
        for number in (1, 2, 3):
            with self.subTest(number=number):
                habits = make_habits(3, 0)
                expected = make_habits(3, 0)
                expected[number - 1]["completed"] = True
                tracker.complete_habit(habits, number)
                self.assertEqual(habits, expected)

    def test_repeat_completion_keeps_one_completed_habit(self):
        habits = make_habits(2, 0)
        tracker.complete_habit(habits, 1)
        tracker.complete_habit(habits, 1)
        self.assertEqual(habits, make_habits(2, 1))

    def test_tc10_invalid_number_preserves_list(self):
        for number in (0, -1, 4, "abc", "", "   "):
            with self.subTest(number=number):
                habits = make_habits(3, 0)
                with self.assertRaisesRegex(ValueError, "Неверный номер привычки"):
                    tracker.complete_habit(habits, number)
                self.assertEqual(habits, make_habits(3, 0))

    def test_empty_list(self):
        habits = []
        with self.assertRaisesRegex(ValueError, "Неверный номер привычки"):
            tracker.complete_habit(habits, 1)
        self.assertEqual(habits, [])


class TestDeleteHabit(unittest.TestCase):
    def test_tc04_delete_selected_habit_preserves_order_and_status(self):
        for number in (1, 2, 3):
            with self.subTest(number=number):
                habits = make_habits(3, 1)
                expected = [habit for i, habit in enumerate(make_habits(3, 1), 1)
                            if i != number]
                tracker.delete_habit(habits, number)
                self.assertEqual(habits, expected)

    def test_delete_only_habit(self):
        habits = make_habits(1, 0)
        tracker.delete_habit(habits, 1)
        self.assertEqual(habits, [])

    def test_tc10_invalid_number_preserves_list(self):
        for number in (0, -1, 4, "abc", "", "   ", 1.5, True):
            with self.subTest(number=number):
                habits = make_habits(3, 1)
                with self.assertRaisesRegex(ValueError, "Неверный номер привычки"):
                    tracker.delete_habit(habits, number)
                self.assertEqual(habits, make_habits(3, 1))

    def test_delete_from_empty_list(self):
        habits = []
        with self.assertRaisesRegex(ValueError, "Неверный номер привычки"):
            tracker.delete_habit(habits, 1)
        self.assertEqual(habits, [])


class TestStatistics(unittest.TestCase):
    def test_counts_and_progress(self):
        for total, done, percent in ((0, 0, 0), (3, 0, 0), (3, 1, 33.33), (3, 3, 100)):
            with self.subTest(total=total, done=done):
                habits = make_habits(total, done)
                self.assertEqual(tracker.get_statistics(habits), {
                    "total": total,
                    "completed": done,
                    "remaining": total - done,
                    "progress": percent,
                })
                self.assertEqual(tracker.calculate_progress(habits), percent)

    def test_repeated_completion_keeps_statistics(self):
        habits = make_habits(3, 0)
        tracker.complete_habit(habits, 2)
        before = tracker.get_statistics(habits)
        tracker.complete_habit(habits, 2)
        self.assertEqual(tracker.get_statistics(habits), before)

    def test_recalculate_after_deletion(self):
        habits = make_habits(4, 2)
        tracker.delete_habit(habits, 4)
        self.assertEqual(tracker.get_statistics(habits), {
            "total": 3, "completed": 2, "remaining": 1, "progress": 66.67,
        })
