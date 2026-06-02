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
COMPANY_NAME = 'ООО Молочный комбинат "Полесье"'
APP_TITLE = "Информационная система МК Полесье"

# Стандартная цветовая схема (базовые серо-синие тона)
COLORS = {
    "primary":      "#4A6984",   # Приглушенный синий
    "primary_light":"#6989A6",   # Светло-синий
    "accent":       "#7A96A3",   # Акцент
    "bg":           "#F2F2F2",   # Стандартный фон
    "surface":      "#FFFFFF",   
    "error":        "#C84B31",   
    "success":      "#3D8C40",   
    "text":         "#000000",   
    "text_sec":     "#333333",   
    "border":       "#D3D3D3",   
    "header_fg":    "#FFFFFF",   
    "row_even":     "#FFFFFF",   
    "row_odd":      "#F5F5F5",   
    "selected":     "#E6E6E6",   
    "blocked":      "#FADBD8",   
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
API_METHOD = "snils"
API_FALLBACK_URL = "http://localhost:4444/TransferSimulator/"
