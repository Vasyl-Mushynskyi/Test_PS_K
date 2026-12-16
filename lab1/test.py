def check_number(number):
    if number <= 0:
        raise ValueError("Число має бути більшим за нуль")

    return True


number = int(input("Введіть число: "))

assert number != 0, "Число не повинно дорівнювати нулю"

print(check_number(number))