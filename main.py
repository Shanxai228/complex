from input_module import input_complex_number, input_operation
from arithmetic_module import add, multiply, divide
from output_module import print_result
from database import init_db, save_calculation, get_history


def main():
    init_db()
    print("=== Система работы с комплексными числами ===")

    while True:
        print("\nВыберите действие:")
        print("1. Выполнить вычисление")
        print("2. Показать историю вычислений из БД")
        print("0. Выход")
        choice = input("Ваш выбор: ").strip()

        if choice == "1":
            z1 = input_complex_number("Введите первое число:")
            z2 = input_complex_number("Введите второе число:")
            op = input_operation()

            try:
                if op == "+":
                    result = add(z1, z2)
                elif op == "*":
                    result = multiply(z1, z2)
                elif op == "/":
                    result = divide(z1, z2)
                else:
                    print("Неизвестная операция.")
                    continue

                print_result(result)
                save_calculation(z1, z2, op, result, status="success")
                print("Результат сохранён в базу данных.")

            except ZeroDivisionError as e:
                print(f"Ошибка вычисления: {e}")
                save_calculation(z1, z2, op, None, status=str(e))

        elif choice == "2":
            print("\n--- История вычислений (последние 10) ---")
            history = get_history(limit=10)
            if not history:
                print("Записей пока нет.")
            else:
                for row in history:
                    print(row)

        elif choice == "0":
            print("Выход из программы.")
            break
        else:
            print("Некорректный пункт меню.")


if __name__ == "__main__":
    main()
