def add_habit(habits, name):
    name = name.strip()
    if not name:
        raise ValueError("Название привычки не может быть пустым")
    habits.append({"name": name, "completed": False})


def _habit_index(habits, number):
    if type(number) is not int or not 1 <= number <= len(habits):
        raise ValueError("Неверный номер привычки")
    return number - 1


def complete_habit(habits, number):
    index = _habit_index(habits, number)
    if habits[index]["completed"]:
        return False
    habits[index]["completed"] = True
    return True


def delete_habit(habits, number):
    index = _habit_index(habits, number)
    del habits[index]


def get_statistics(habits):
    total = len(habits)
    completed = sum(habit["completed"] for habit in habits)
    progress = round(completed * 100 / total, 2) if total else 0
    return {
        "total": total,
        "completed": completed,
        "remaining": total - completed,
        "progress": progress,
    }


def calculate_progress(habits):
    return get_statistics(habits)["progress"]

