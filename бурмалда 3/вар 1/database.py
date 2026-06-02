# ============================================================
# database.py — УНИВЕРСАЛЬНЫЙ МОДУЛЬ БД ДЛЯ ВАР 1
# ============================================================
import sqlite3
import os
import json
import openpyxl
import re
from config import DB_PATH, TABLE_USERS

def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn

# Helper functions for data parsing and classification
def get_item_type(name):
    materials = {
        "булочка", "фарш говяжий", "помидор", "сыр чеддер", "кетчуп",
        "закваска сметанная", "молоко нормализованное", "изюм",
        "масло сливочное", "мука", "сода", "яйца"
    }
    if name.lower() in materials:
        return "Материал"
    return "Продукция"

def get_item_unit(name):
    name_l = name.lower()
    if "кг" in name_l:
        return "кг"
    if "шт" in name_l:
        return "шт"
    if "л" in name_l:
        return "л"
    if name_l in ["булочка", "яйца", "сода"]:
        return "шт"
    if name_l in ["фарш говяжий", "помидор", "сыр чеддер", "кетчуп", "закваска сметанная", "молоко нормализованное", "изюм", "масло сливочное", "мука"]:
        return "кг"
    return "шт"

def parse_price(fpath):
    wb = openpyxl.load_workbook(fpath, data_only=True)
    sheet = wb.active
    prices = {}
    for r in range(2, sheet.max_row + 1):
        item = sheet.cell(r, 1).value
        price = sheet.cell(r, 2).value
        if item is not None and price is not None:
            prices[str(item).strip()] = float(price)
    return prices

def parse_specification(fpath):
    wb = openpyxl.load_workbook(fpath, data_only=True)
    sheet = wb.active
    product_name = ""
    qty = 1.0
    manufacturer = ""
    materials = []
    
    for r in range(1, sheet.max_row + 1):
        for c in range(1, sheet.max_column + 1):
            val = sheet.cell(r, c).value
            if val:
                val_str = str(val).strip()
                if "Продукция:" in val_str:
                    for cc in range(c + 1, sheet.max_column + 1):
                        v2 = sheet.cell(r, cc).value
                        if v2:
                            product_name = str(v2).strip()
                            break
                if "Количество:" in val_str:
                    for cc in range(c + 1, sheet.max_column + 1):
                        v2 = sheet.cell(r, cc).value
                        if v2:
                            m = re.search(r"(\d+)", str(v2))
                            if m:
                                qty = float(m.group(1))
                            break
                if "Изготовитель:" in val_str:
                    for cc in range(c + 1, sheet.max_column + 1):
                        v2 = sheet.cell(r, cc).value
                        if v2:
                            manufacturer = str(v2).strip()
                            break
                if val_str == "Материалы":
                    for rr in range(r + 2, sheet.max_row + 1):
                        indices = [col for col in range(1, sheet.max_column + 1) if sheet.cell(rr, col).value is not None]
                        if len(indices) >= 3:
                            mat_name = sheet.cell(rr, indices[0]).value
                            unit = sheet.cell(rr, indices[1]).value
                            mqty = sheet.cell(rr, indices[2]).value
                            if mat_name and mqty is not None:
                                if str(mat_name).strip() == "Материалы" or str(mqty).strip() == "Количество":
                                    continue
                                try:
                                    materials.append({
                                        "name": str(mat_name).strip(),
                                        "unit": str(unit).strip() if unit else "",
                                        "norm": float(mqty)
                                    })
                                except ValueError:
                                    pass
                    break
    return {
        "product": product_name,
        "qty": qty,
        "manufacturer": manufacturer,
        "materials": materials
    }

def parse_production(fpath):
    wb = openpyxl.load_workbook(fpath, data_only=True)
    sheet = wb.active
    prod_num = ""
    prod_date = ""
    products = []
    materials = []
    
    for r in range(1, sheet.max_row + 1):
        for c in range(1, sheet.max_column + 1):
            val = sheet.cell(r, c).value
            if val:
                val_str = str(val).strip()
                m = re.search(r"Производство\s+№\s*(\d+)\s+от\s+(.+)$", val_str)
                if m:
                    prod_num = m.group(1)
                    prod_date = m.group(2).replace("\xa0", " ").strip()
                
                if val_str == "Продукция":
                    for rr in range(r + 1, sheet.max_row + 1):
                        indices = [col for col in range(1, sheet.max_column + 1) if sheet.cell(rr, col).value is not None]
                        if not indices:
                            continue
                        row_vals_str = [str(sheet.cell(rr, col).value).strip() for col in indices]
                        if "Материалы" in row_vals_str:
                            break
                        if len(indices) >= 5:
                            item_no = sheet.cell(rr, indices[0]).value
                            if not str(item_no).strip().isdigit():
                                continue
                            name = sheet.cell(rr, indices[1]).value
                            code = sheet.cell(rr, indices[2]).value
                            qty = sheet.cell(rr, indices[3]).value
                            unit = sheet.cell(rr, indices[4]).value
                            if name and qty is not None:
                                products.append({
                                    "name": str(name).strip(),
                                    "code": str(code).strip(),
                                    "qty": float(qty),
                                    "unit": str(unit).strip()
                                })
                
                if val_str == "Материалы":
                    for rr in range(r + 1, sheet.max_row + 1):
                        indices = [col for col in range(1, sheet.max_column + 1) if sheet.cell(rr, col).value is not None]
                        if not indices:
                            continue
                        if len(indices) >= 5:
                            item_no = sheet.cell(rr, indices[0]).value
                            if not str(item_no).strip().isdigit():
                                continue
                            name = sheet.cell(rr, indices[1]).value
                            code = sheet.cell(rr, indices[2]).value
                            qty = sheet.cell(rr, indices[3]).value
                            unit = sheet.cell(rr, indices[4]).value
                            if name and qty is not None:
                                materials.append({
                                    "name": str(name).strip(),
                                    "code": str(code).strip(),
                                    "qty": float(qty),
                                    "unit": str(unit).strip()
                                })
                    break
    return {
        "num": prod_num,
        "date": prod_date,
        "products": products,
        "materials": materials
    }

def parse_order(fpath):
    wb = openpyxl.load_workbook(fpath, data_only=True)
    sheet = wb.active
    order_num = ""
    order_date = ""
    executor = ""
    customer = ""
    items = []
    
    for r in range(1, sheet.max_row + 1):
        for c in range(1, sheet.max_column + 1):
            val = sheet.cell(r, c).value
            if val:
                val_str = str(val).strip()
                m = re.search(r"Заказ\s+покупателя\s+№\s*(\d+)\s+от\s+(.+)$", val_str)
                if m:
                    order_num = m.group(1)
                    order_date = m.group(2).replace("\xa0", " ").strip()
                if "Исполнитель:" in val_str:
                    for cc in range(c + 1, sheet.max_column + 1):
                        v2 = sheet.cell(r, cc).value
                        if v2:
                            executor = str(v2).strip()
                            break
                if "Заказчик:" in val_str:
                    for cc in range(c + 1, sheet.max_column + 1):
                        v2 = sheet.cell(r, cc).value
                        if v2:
                            customer = str(v2).strip()
                            break
                if val_str == "№" or val_str == "п/п":
                    for rr in range(r + 1, sheet.max_row + 1):
                        row_vals = [sheet.cell(rr, col).value for col in range(1, sheet.max_column + 1)]
                        row_vals_clean = [v for v in row_vals if v is not None]
                        if not row_vals_clean:
                            continue
                        first_val = str(row_vals_clean[0]).strip()
                        if "Итого" in first_val or "Всего" in first_val:
                            break
                        indices = [col for col in range(1, sheet.max_column + 1) if sheet.cell(rr, col).value is not None]
                        if len(indices) >= 5:
                            item_name = sheet.cell(rr, indices[1]).value
                            qty = sheet.cell(rr, indices[2]).value
                            unit = sheet.cell(rr, indices[3]).value
                            price = sheet.cell(rr, indices[4]).value
                            items.append({
                                "name": str(item_name).strip(),
                                "qty": float(qty) if qty is not None else 0.0,
                                "unit": str(unit).strip(),
                                "price": float(price) if price is not None else 0.0
                            })
                    break
    return {
        "num": order_num,
        "date": order_date,
        "executor": executor,
        "customer": customer,
        "items": items
    }

def auto_locate_source_dir():
    base = os.path.dirname(os.path.abspath(__file__))
    var_num = 1 if "вар 1" in base else 2
    grandparent = os.path.dirname(os.path.dirname(base))
    var_dir = os.path.join(grandparent, f"вариант {var_num}", "Модуль 1")
    if os.path.exists(var_dir):
        for entry in os.listdir(var_dir):
            if entry.startswith(f"Прил_1_В{var_num}_"):
                return os.path.join(var_dir, entry)
    return None

def init_system_tables():
    """Создает системные и прикладные таблицы, затем импортирует данные."""
    conn = get_connection()
    
    # 1. Группы пользователей
    conn.execute("""
    CREATE TABLE IF NOT EXISTS ГруппыПользователей (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT UNIQUE NOT NULL
    );
    """)
    for g in ["Администратор", "Пользователь"]:
        conn.execute("INSERT OR IGNORE INTO ГруппыПользователей (name) VALUES (?)", (g,))
        
    # 2. Таблица Пользователи
    conn.execute(f"""
    CREATE TABLE IF NOT EXISTS {TABLE_USERS} (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        login           TEXT UNIQUE NOT NULL,
        password        TEXT NOT NULL,
        role            TEXT NOT NULL DEFAULT 'Пользователь',
        is_blocked      INTEGER DEFAULT 0,
        failed_attempts INTEGER DEFAULT 0
    );
    """)
    count = conn.execute(f"SELECT COUNT(*) FROM {TABLE_USERS}").fetchone()[0]
    if count == 0:
        conn.execute(f"INSERT INTO {TABLE_USERS} (login, password, role) VALUES (?,?,?)",
                     ("admin", "admin", "Администратор"))
        
    # 3. Прикладные таблицы (3НФ)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS Заказчики (
        id              TEXT PRIMARY KEY,
        Название        TEXT NOT NULL,
        ИНН             TEXT,
        Телефон         TEXT,
        Адрес           TEXT,
        Поставщик       INTEGER DEFAULT 0,
        Покупатель      INTEGER DEFAULT 0
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS Номенклатура (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        Название        TEXT UNIQUE NOT NULL,
        Тип             TEXT NOT NULL CHECK(Тип IN ('Продукция', 'Материал')),
        ЕдИзм           TEXT NOT NULL
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS Цены (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        НоменклатураId  INTEGER UNIQUE NOT NULL REFERENCES Номенклатура(id) ON DELETE CASCADE,
        Цена            REAL NOT NULL CHECK(Цена >= 0)
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS Спецификации (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ПродуктId       INTEGER UNIQUE NOT NULL REFERENCES Номенклатура(id) ON DELETE CASCADE,
        Изготовитель    TEXT,
        Количество      REAL NOT NULL DEFAULT 1
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS СпецификацииСостав (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        СпецификацияId  INTEGER NOT NULL REFERENCES Спецификации(id) ON DELETE CASCADE,
        МатериалId      INTEGER NOT NULL REFERENCES Номенклатура(id) ON DELETE CASCADE,
        Норма           REAL NOT NULL CHECK(Норма > 0),
        UNIQUE(СпецификацияId, МатериалId)
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS Заказы (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        Номер           TEXT UNIQUE NOT NULL,
        Дата            TEXT NOT NULL,
        ЗаказчикId      TEXT NOT NULL REFERENCES Заказчики(id) ON DELETE CASCADE,
        Исполнитель     TEXT NOT NULL
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS ЗаказыСостав (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ЗаказId         INTEGER NOT NULL REFERENCES Заказы(id) ON DELETE CASCADE,
        ПродуктId       INTEGER NOT NULL REFERENCES Номенклатура(id) ON DELETE CASCADE,
        Количество      REAL NOT NULL CHECK(Количество > 0),
        Цена            REAL NOT NULL CHECK(Цена >= 0),
        UNIQUE(ЗаказId, ПродуктId)
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS Производство (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        Номер           TEXT UNIQUE NOT NULL,
        Дата            TEXT NOT NULL,
        ЗаказId         INTEGER REFERENCES Заказы(id) ON DELETE SET NULL
    );
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS ПроизводствоСостав (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ПроизводствоId  INTEGER NOT NULL REFERENCES Производство(id) ON DELETE CASCADE,
        НоменклатураId  INTEGER NOT NULL REFERENCES Номенклатура(id) ON DELETE CASCADE,
        ТипЗаписи       TEXT NOT NULL CHECK(ТипЗаписи IN ('Выпуск', 'Расход')),
        Количество      REAL NOT NULL CHECK(Количество > 0),
        UNIQUE(ПроизводствоId, НоменклатураId, ТипЗаписи)
    );
    """)
    
    conn.commit()
    conn.close()
    
    # Запускаем импорт данных, если прикладные таблицы пусты
    import_initial_data()

def import_initial_data():
    src_dir = auto_locate_source_dir()
    if not src_dir:
        print("[Warning] Source Excel/JSON folder not found!")
        return

    conn = get_connection()
    # Check if we already have nomenclature
    c = conn.execute("SELECT COUNT(*) FROM Номенклатура").fetchone()[0]
    if c > 0:
        conn.close()
        return # Already imported

    # 1. Заказчики
    json_path = os.path.join(src_dir, "Заказчики.json")
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            customers = json.load(f)
        for c in customers:
            conn.execute("""
                INSERT OR IGNORE INTO Заказчики (id, Название, ИНН, Телефон, Адрес, Поставщик, Покупатель)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (c["id"], c["name"], c.get("inn", ""), c.get("phone", ""), c.get("addres", ""),
                  1 if c.get("salesman") else 0, 1 if c.get("buyer") else 0))

    # 2. Цены и Номенклатура
    prices_path = os.path.join(src_dir, "Цены.xlsx")
    if os.path.exists(prices_path):
        prices_dict = parse_price(prices_path)
        for name, price in prices_dict.items():
            itype = get_item_type(name)
            iunit = get_item_unit(name)
            conn.execute("INSERT OR IGNORE INTO Номенклатура (Название, Тип, ЕдИзм) VALUES (?, ?, ?)",
                         (name, itype, iunit))
            nid = conn.execute("SELECT id FROM Номенклатура WHERE Название = ?", (name,)).fetchone()[0]
            conn.execute("INSERT OR IGNORE INTO Цены (НоменклатураId, Цена) VALUES (?, ?)", (nid, price))

    # 3. Спецификация
    spec_path = os.path.join(src_dir, "Спецификация.xlsx")
    if os.path.exists(spec_path):
        spec = parse_specification(spec_path)
        pname = spec["product"]
        if pname:
            conn.execute("INSERT OR IGNORE INTO Номенклатура (Название, Тип, ЕдИзм) VALUES (?, ?, ?)",
                         (pname, "Продукция", get_item_unit(pname)))
            pid = conn.execute("SELECT id FROM Номенклатура WHERE Название = ?", (pname,)).fetchone()[0]
            conn.execute("INSERT OR IGNORE INTO Спецификации (ПродуктId, Изготовитель, Количество) VALUES (?, ?, ?)",
                         (pid, spec["manufacturer"], spec["qty"]))
            spec_id = conn.execute("SELECT id FROM Спецификации WHERE ПродуктId = ?", (pid,)).fetchone()[0]
            
            for m in spec["materials"]:
                mname = m["name"]
                conn.execute("INSERT OR IGNORE INTO Номенклатура (Название, Тип, ЕдИзм) VALUES (?, ?, ?)",
                             (mname, "Материал", m["unit"]))
                mid = conn.execute("SELECT id FROM Номенклатура WHERE Название = ?", (mname,)).fetchone()[0]
                conn.execute("INSERT OR IGNORE INTO СпецификацииСостав (СпецификацияId, МатериалId, Норма) VALUES (?, ?, ?)",
                             (spec_id, mid, m["norm"]))

    # 4. Заказ покупателя
    order_path = os.path.join(src_dir, "Заказ покупателя.xlsx")
    if os.path.exists(order_path):
        order = parse_order(order_path)
        cust_name = order["customer"]
        cust_row = conn.execute("SELECT id FROM Заказчики WHERE Название = ? OR Название LIKE ?", (cust_name, f"%{cust_name}%")).fetchone()
        cust_id = cust_row[0] if cust_row else "CUST-MOCK"
        if not cust_row:
            conn.execute("INSERT OR IGNORE INTO Заказчики (id, Название, Покупатель) VALUES (?, ?, 1)", (cust_id, cust_name))
            
        conn.execute("INSERT OR IGNORE INTO Заказы (Номер, Дата, ЗаказчикId, Исполнитель) VALUES (?, ?, ?, ?)",
                     (order["num"], order["date"], cust_id, order["executor"]))
        ord_id = conn.execute("SELECT id FROM Заказы WHERE Номер = ?", (order["num"],)).fetchone()[0]
        
        for item in order["items"]:
            iname = item["name"]
            conn.execute("INSERT OR IGNORE INTO Номенклатура (Название, Тип, ЕдИзм) VALUES (?, ?, ?)",
                         (iname, "Продукция", item["unit"]))
            iid = conn.execute("SELECT id FROM Номенклатура WHERE Название = ?", (iname,)).fetchone()[0]
            conn.execute("INSERT OR IGNORE INTO Цены (НоменклатураId, Цена) VALUES (?, ?)", (iid, item["price"]))
            conn.execute("INSERT OR IGNORE INTO ЗаказыСостав (ЗаказId, ПродуктId, Количество, Цена) VALUES (?, ?, ?, ?)",
                         (ord_id, iid, item["qty"], item["price"]))

    # 5. Производство
    prod_path = os.path.join(src_dir, "Производство.xlsx")
    if os.path.exists(prod_path):
        prod = parse_production(prod_path)
        ord_id = None
        ord_row = conn.execute("SELECT id FROM Заказы LIMIT 1").fetchone()
        if ord_row:
            ord_id = ord_row[0]
            
        conn.execute("INSERT OR IGNORE INTO Производство (Номер, Дата, ЗаказId) VALUES (?, ?, ?)",
                     (prod["num"], prod["date"], ord_id))
        prod_id = conn.execute("SELECT id FROM Производство WHERE Номер = ?", (prod["num"],)).fetchone()[0]
        
        for p in prod["products"]:
            pname = p["name"]
            conn.execute("INSERT OR IGNORE INTO Номенклатура (Название, Тип, ЕдИзм) VALUES (?, ?, ?)",
                         (pname, "Продукция", p["unit"]))
            pid = conn.execute("SELECT id FROM Номенклатура WHERE Название = ?", (pname,)).fetchone()[0]
            conn.execute("INSERT OR IGNORE INTO ПроизводствоСостав (ПроизводствоId, НоменклатураId, ТипЗаписи, Количество) VALUES (?, ?, ?, ?)",
                         (prod_id, pid, 'Выпуск', p["qty"]))
            
        for m in prod["materials"]:
            mname = m["name"]
            conn.execute("INSERT OR IGNORE INTO Номенклатура (Название, Тип, ЕдИзм) VALUES (?, ?, ?)",
                         (mname, "Материал", m["unit"]))
            mid = conn.execute("SELECT id FROM Номенклатура WHERE Название = ?", (mname,)).fetchone()[0]
            conn.execute("INSERT OR IGNORE INTO ПроизводствоСостав (ПроизводствоId, НоменклатураId, ТипЗаписи, Количество) VALUES (?, ?, ?, ?)",
                         (prod_id, mid, 'Расход', m["qty"]))

    conn.commit()
    conn.close()
    print("[OK] Database setup and data import complete.")

# ==================== АВТОРИЗАЦИЯ И ПОЛЬЗОВАТЕЛИ ====================
def check_login(login, password):
    conn = get_connection()
    row = conn.execute(f"SELECT * FROM {TABLE_USERS} WHERE login = ?", (login,)).fetchone()
    if not row:
        conn.close()
        return None, "not_found"
    if row["is_blocked"]:
        conn.close()
        return None, "blocked"
    if row["password"] != password:
        attempts = row["failed_attempts"] + 1
        if attempts >= 3:
            conn.execute(f"UPDATE {TABLE_USERS} SET is_blocked=1, failed_attempts=? WHERE id=?",
                         (attempts, row["id"]))
        else:
            conn.execute(f"UPDATE {TABLE_USERS} SET failed_attempts=? WHERE id=?",
                         (attempts, row["id"]))
        conn.commit()
        conn.close()
        if attempts >= 3:
            return None, "blocked"
        return None, "wrong_password"
    
    conn.execute(f"UPDATE {TABLE_USERS} SET failed_attempts=0 WHERE id=?", (row["id"],))
    conn.commit()
    user = dict(row)
    conn.close()
    return user, None

def get_all_users():
    conn = get_connection()
    rows = conn.execute(f"SELECT id, login, role, is_blocked FROM {TABLE_USERS}").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def add_user(login, password, role):
    conn = get_connection()
    existing = conn.execute(f"SELECT id FROM {TABLE_USERS} WHERE login=?", (login,)).fetchone()
    if existing:
        conn.close()
        return False, "exists"
    conn.execute(f"INSERT INTO {TABLE_USERS} (login, password, role) VALUES (?,?,?)",
                 (login, password, role))
    conn.commit()
    conn.close()
    return True, "ok"

def update_user(user_id, login=None, password=None, role=None, is_blocked=None):
    conn = get_connection()
    fields, values = [], []
    if login is not None:
        fields.append("login=?"); values.append(login)
    if password is not None:
        fields.append("password=?"); values.append(password)
    if role is not None:
        fields.append("role=?"); values.append(role)
    if is_blocked is not None:
        fields.append("is_blocked=?"); values.append(is_blocked)
        if is_blocked == 0:
            fields.append("failed_attempts=0")
    
    if fields:
        values.append(user_id)
        conn.execute(f"UPDATE {TABLE_USERS} SET {', '.join(fields)} WHERE id=?", values)
        conn.commit()
    conn.close()

# ==================== УПРАВЛЕНИЕ ГРУППАМИ ====================
def get_user_groups():
    conn = get_connection()
    rows = conn.execute("SELECT name FROM ГруппыПользователей").fetchall()
    conn.close()
    return [r["name"] for r in rows]

def add_user_group(name):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO ГруппыПользователей (name) VALUES (?)", (name,))
        conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_user_group(name):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM ГруппыПользователей WHERE name = ?", (name,))
        conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

# ==================== CRUD ДИНАМИЧЕСКИЙ ====================
def get_table_names():
    conn = get_connection()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    conn.close()
    return [r["name"] for r in rows]

def get_table_data(table_name, limit=1000):
    conn = get_connection()
    try:
        rows = conn.execute(f"SELECT * FROM [{table_name}] LIMIT ?", (limit,)).fetchall()
        cols = [desc[0] for desc in conn.execute(f"SELECT * FROM [{table_name}] LIMIT 0").description]
        return cols, [dict(r) for r in rows]
    except Exception:
        return [], []
    finally:
        conn.close()

def get_primary_key(table_name):
    conn = get_connection()
    try:
        rows = conn.execute(f"PRAGMA table_info([{table_name}])").fetchall()
        for r in rows:
            if r["pk"] > 0:
                return r["name"]
        return "rowid"
    except Exception:
        return None
    finally:
        conn.close()

def get_table_columns_info(table_name):
    conn = get_connection()
    try:
        rows = conn.execute(f"PRAGMA table_info([{table_name}])").fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()

def get_foreign_keys(table_name):
    conn = get_connection()
    try:
        rows = conn.execute(f"PRAGMA foreign_key_list([{table_name}])").fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()

def get_referenced_options(ref_table):
    conn = get_connection()
    try:
        cols = [desc[0] for desc in conn.execute(f"SELECT * FROM [{ref_table}] LIMIT 0").description]
        display_col = None
        for c in ["Название", "Номер", "name", "login", "id"]:
            if c in cols:
                display_col = c
                break
        
        pk = get_primary_key(ref_table) or "id"
        if display_col and display_col != pk:
            rows = conn.execute(f"SELECT [{pk}], [{display_col}] FROM [{ref_table}]").fetchall()
            return [f"{r[0]}: {r[1]}" for r in rows]
        else:
            rows = conn.execute(f"SELECT [{pk}] FROM [{ref_table}]").fetchall()
            return [str(r[0]) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()

def insert_row(table_name, data):
    conn = get_connection()
    try:
        cols = list(data.keys())
        placeholders = ", ".join(["?"] * len(cols))
        query = f"INSERT INTO [{table_name}] ({', '.join(f'[{c}]' for c in cols)}) VALUES ({placeholders})"
        conn.execute(query, list(data.values()))
        conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def update_row(table_name, pk_col, pk_val, data):
    conn = get_connection()
    try:
        sets = [f"[{k}] = ?" for k in data.keys()]
        vals = list(data.values())
        vals.append(pk_val)
        query = f"UPDATE [{table_name}] SET {', '.join(sets)} WHERE [{pk_col}] = ?"
        conn.execute(query, vals)
        conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def delete_row(table_name, pk_col, pk_val):
    conn = get_connection()
    try:
        query = f"DELETE FROM [{table_name}] WHERE [{pk_col}] = ?"
        conn.execute(query, (pk_val,))
        conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def execute_query(query):
    conn = get_connection()
    try:
        cursor = conn.execute(query)
        if cursor.description:
            cols = [d[0] for d in cursor.description]
            rows = [list(r) for r in cursor.fetchall()]
            conn.commit()
            return cols, rows, None
        else:
            conn.commit()
            return [], [], "Запрос выполнен успешно (без возврата данных)"
    except Exception as e:
        return None, None, str(e)
    finally:
        conn.close()
