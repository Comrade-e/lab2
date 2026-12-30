import storage
import tracker


def show_habits(habits):
    if not habits:
        print("Список привычек пуст")
        return
    print("Мои привычки:")
    for number, habit in enumerate(habits, 1):
        marker = "[x]" if habit["completed"] else "[ ]"
        print(f"{number}. {marker} {habit['name']}")


def show_statistics(habits):
    stats = tracker.get_statistics(habits)
    print(f"Всего привычек: {stats['total']}")
    print(f"Выполнено: {stats['completed']}")
    print(f"Не выполнено: {stats['remaining']}")
    print(f"Прогресс: {stats['progress']:.2f}%")

MENU = """
Трекер привычек
1. Показать список привычек
2. Добавить привычку
3. Отметить привычку выполненной
4. Удалить привычку
5. Показать статистику
0. Выйти из программы
"""


def change_habits(habits, choice):
    if choice == "2":
        tracker.add_habit(habits, input("Название привычки: "))
        return "Привычка добавлена."

    show_habits(habits)
    if not habits:
        return None
    try:
        number = int(input("Номер привычки: "))
    except ValueError:
        raise ValueError("Неверный номер привычки") from None

    if choice == "3":
        if not tracker.complete_habit(habits, number):
            print("Привычка уже выполнена.")
            return None
        return "Привычка выполнена."
    tracker.delete_habit(habits, number)
    return "Привычка удалена."


def main():
    try:
        habits = storage.load_habits()
    except ValueError as error:
        print(error)
        return
    except OSError:
        print("Не удалось прочитать habits.json.")
        return

    while True:
        print(MENU)
        choice = input("Выберите действие: ").strip()
        if choice == "0":
            print("Работа программы завершена.")
            return
        if choice == "1":
            show_habits(habits)
        elif choice == "5":
            show_statistics(habits)
        elif choice in ("2", "3", "4"):
            try:
                message = change_habits(habits, choice)
                if message:
                    storage.save_habits(habits)
                    print(message)
            except ValueError as error:
                print(error)
            except OSError:
                print("Не удалось сохранить привычки в habits.json.")
                return
        else:
            print("Неверный пункт меню. Выберите число от 0 до 5.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nРабота программы завершена.")

