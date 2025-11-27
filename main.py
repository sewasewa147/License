from check_license import validate_license

# --- Проверка лицензии ---
if not validate_license():
    print("Лицензия недействительна. Программа завершена.")
    exit(1)

# --- Основная программа ---
print("Добро пожаловать в калькулятор! Лицензия действительна.")

while True:
    print("\nДоступные операции:")
    print("1) Сложение")
    print("2) Вычитание")
    print("3) Умножение")
    print("4) Деление")
    print("0) Выход")

    command = input("Введите номер операции: ")

    if command == "0":
        print("Выход из программы...")
        break

    if command not in ["1", "2", "3", "4"]:
        print("Некорректная команда.")
        continue

    try:
        a = float(input("Введите первое число: "))
        b = float(input("Введите второе число: "))
    except ValueError:
        print("Ошибка: нужно вводить числа!")
        continue

    if command == "1":
        print("Результат:", a + b)
    elif command == "2":
        print("Результат:", a - b)
    elif command == "3":
        print("Результат:", a * b)
    elif command == "4":
        if b == 0:
            print("Ошибка: деление на ноль!")
            continue
        print("Результат:", a / b)
