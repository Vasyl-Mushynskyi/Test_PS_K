def count_vowels(text: str) -> int:
    vowels = "аеєиіїоуюя"
    count = 0

    for letter in text.lower():
        if letter in vowels:
            count += 1

    return count

print(count_vowels("молоко"))
print(count_vowels("привіт"))
print(count_vowels("комп'ютер"))