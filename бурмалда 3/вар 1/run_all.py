# ============================================================
# run_all.py — Скрипт автоматического развёртывания (Инициализация, Импорт, Схема, Доки)
# ============================================================
import sys
import os
import subprocess

print("============================================================")
print(" Запуск автоматического развёртывания проекта (Вариант 1) ")
print("============================================================")

# 1. Проверяем наличие базы данных и запускаем инициализацию + импорт
print("\nШаг 1: Инициализация БД и импорт данных...")
try:
    import database
    database.init_system_tables()
    print("[OK] База данных успешно инициализирована и заполнена.")
except Exception as e:
    print(f"[ERROR] Не удалось инициализировать БД: {e}")
    sys.exit(1)

# 2. Генерируем ER-диаграмму
print("\nШаг 2: Генерация ER-диаграммы...")
try:
    import er_diagram
    db_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")
    out_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "er_diagram")
    er_diagram.generate_er_diagram(db_file, out_file)
except Exception as e:
    print(f"[ERROR] Не удалось сгенерировать ER-диаграмму: {e}")

# 3. Генерируем документацию
print("\nШаг 3: Генерация документации...")
try:
    import generate_docs
    generate_docs.generate_documentation()
except Exception as e:
    print(f"[ERROR] Не удалось сгенерировать документацию: {e}")

print("\n============================================================")
print(" Все компоненты успешно подготовлены и настроены!")
print(" Запустите app.py для работы с основным GUI приложением.")
print(" Запустите validator_app.py для работы с Модулем 6 (API).")
print("============================================================")
