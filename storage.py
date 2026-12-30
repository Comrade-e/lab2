import json
from pathlib import Path


DATA_FILE = Path("habits.json")


def save_habits(habits):
    data = json.dumps(habits, ensure_ascii=False, indent=2)
    DATA_FILE.write_text(data, encoding="utf-8")


def _is_valid_habit(habit):
    if not isinstance(habit, dict):
        return False
    name = habit.get("name")
    return (
        isinstance(name, str)
        and bool(name.strip())
        and isinstance(habit.get("completed"), bool)
    )


def load_habits():
    try:
        habits = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Файл habits.json повреждён. Проверьте формат JSON и кодировку UTF-8.") from error

    if not isinstance(habits, list) or not all(_is_valid_habit(h) for h in habits):
        raise ValueError("Файл habits.json повреждён. Проверьте список привычек и поля name и completed.")
    return habits
