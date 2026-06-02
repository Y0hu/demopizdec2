import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 1. Путь к базе данных
DB_PATH = os.path.join(BASE_DIR, "database.db")

# 2. Настройки пользователей
TABLE_USERS = "Пользователи" 

# 3. Включить капчу при авторизации
ENABLE_CAPTCHA = True

# 4. Запрос для Модуля 3 (Расчет стоимости заказов с себестоимостью материалов)
MODULE_3_QUERY = """
SELECT 
    o.Номер AS [Номер заказа],
    o.Дата AS [Дата],
    c.Название AS [Заказчик],
    n_prod.Название AS [Продукция],
    oi.Количество AS [Количество],
    ROUND(COALESCE(SUM(spec_item.Норма * p_mat.Цена), 0), 2) AS [Себестоимость материалов за ед.],
    ROUND(oi.Количество * COALESCE(SUM(spec_item.Норма * p_mat.Цена), 0), 2) AS [Общая себестоимость материалов],
    ROUND(oi.Количество * oi.Цена, 2) AS [Стоимость заказа (продажная)]
FROM Заказы o
JOIN Заказчики c ON o.ЗаказчикId = c.id
JOIN ЗаказыСостав oi ON oi.ЗаказId = o.id
JOIN Номенклатура n_prod ON oi.ПродуктId = n_prod.id
LEFT JOIN Спецификации spec ON spec.ПродуктId = n_prod.id
LEFT JOIN СпецификацииСостав spec_item ON spec_item.СпецификацияId = spec.id
LEFT JOIN Номенклатура n_mat ON spec_item.МатериалId = n_mat.id
LEFT JOIN Цены p_mat ON p_mat.НоменклатураId = n_mat.id
GROUP BY o.id, n_prod.id
ORDER BY o.Номер;
"""

# ==================== ОФОРМЛЕНИЕ И UI ====================
COMPANY_NAME = 'ООО "Бургер плюс"'
APP_TITLE = "Информационная система Бургер плюс"

# Стандартная цветовая схема (базовые серые тона)
COLORS = {
    "primary":      "#333333",   # Темно-серый
    "primary_light":"#555555",   # Серый
    "accent":       "#666666",   # Серый акцент
    "bg":           "#F0F0F0",   # Стандартный фон
    "surface":      "#FFFFFF",   
    "error":        "#B22222",   
    "success":      "#228B22",   
    "text":         "#000000",   
    "text_sec":     "#333333",   
    "border":       "#CCCCCC",   
    "header_fg":    "#FFFFFF",   
    "row_even":     "#FFFFFF",   
    "row_odd":      "#F9F9F9",   
    "selected":     "#E0E0E0",   
    "blocked":      "#FFDDDD",   
}

FONTS = {
    "title":   ("Segoe UI", 20, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "body":    ("Segoe UI", 11),
    "small":   ("Segoe UI", 9),
    "button":  ("Segoe UI", 11, "bold"),
    "mono":    ("Consolas", 11),
}

# ==================== СООБЩЕНИЯ И ЛОКАЛИЗАЦИЯ ====================
MAX_FAILED_ATTEMPTS = 3
MSG_AUTH_SUCCESS   = "Вы успешно авторизовались"
MSG_AUTH_ERROR     = "Вы ввели неверный логин или пароль. Проверьте введенные данные"
MSG_AUTH_BLOCKED   = "Вы заблокированы. Обратитесь к администратору"
MSG_FIELDS_EMPTY   = "Заполните все обязательные поля"
MSG_CAPTCHA_FAIL   = "Текст с картинки введен неверно. Попробуйте еще раз"
MSG_CAPTCHA_OK     = "Капча пройдена!"

# ==================== API (Модуль 6) ====================
API_BASE_URL = "http://localhost:4444/TransferSimulator/"
API_METHOD = "email"
API_FALLBACK_URL = "http://localhost:4444/TransferSimulator/"
