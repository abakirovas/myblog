import os

# Пути для проверки
paths = [
    "myblog/__init__.py",
    "posts/__init__.py",
    "posts/models.py",
    "posts/views.py",
    "posts/forms.py",
    "posts/tests.py",
]

print("Проверка структуры проекта и __init__.py...\n")

all_ok = True
for path in paths:
    if os.path.exists(path):
        print(f"[OK] Файл найден: {path}")
    else:
        print(f"[ERROR] Файл НЕ найден: {path}")
        all_ok = False

if all_ok:
    print("\nСтруктура проекта корректна. Можно запускать тесты командой:\npython manage.py test posts")
else:
    print("\nСтруктура проекта некорректна. Исправьте ошибки выше и повторите проверку.")
