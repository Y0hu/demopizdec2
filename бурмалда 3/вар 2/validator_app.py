# ============================================================
# validator_app.py — Модуль 6: Интеграция с API + Валидация Email (Вар 2)
# ============================================================
import tkinter as tk
from tkinter import ttk, messagebox
import requests
import os
import re
from config import *

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

def center_window(window, width, height):
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

def setup_styles():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview", 
                    background=COLORS["surface"], 
                    fieldbackground=COLORS["surface"], 
                    foreground=COLORS["text"], 
                    font=FONTS["body"], 
                    rowheight=30)
    style.configure("Treeview.Heading", 
                    background=COLORS["primary"], 
                    foreground="white", 
                    font=FONTS["button"])

    # Исправление бага с фоновым цветом тегов Treeview в Python 3.8+ на Windows
    def fixed_map(option):
        return [elm for elm in style.map("Treeview", query_opt=option)
                if elm[:2] != ("!disabled", "!selected")]
    style.map("Treeview", 
              foreground=fixed_map("foreground"),
              background=fixed_map("background"))

class ModernButton(tk.Button):
    def __init__(self, parent, text, bg, fg, command, font=None, width=None, height=None, **kwargs):
        f = font or FONTS["button"]
        super().__init__(
            parent, text=text, bg=bg, fg=fg, command=command, font=f,
            relief="flat", bd=0, activebackground=self._get_active_color(bg),
            activeforeground=fg, cursor="hand2", width=width, height=height, **kwargs
        )
        self.bind("<Enter>", lambda e: self.configure(bg=self._get_active_color(bg)))
        self.bind("<Leave>", lambda e: self.configure(bg=bg))

    def _get_active_color(self, hex_color):
        try:
            hex_color = hex_color.lstrip('#')
            lv = len(hex_color)
            rgb = tuple(int(hex_color[i:i+lv//3], 16) for i in range(0, lv, lv//3))
            new_rgb = tuple(min(255, int(c * 1.15)) for c in rgb)
            return '#%02x%02x%02x' % new_rgb
        except Exception:
            return hex_color

class ModernEntry(tk.Frame):
    def __init__(self, parent, show=None, width=25, font=None, state="normal", **kwargs):
        super().__init__(parent, bg=COLORS["border"], padx=1, pady=1)
        f = font or FONTS["body"]
        self.entry = tk.Entry(
            self, bg=COLORS["surface"], fg=COLORS["text"], font=f,
            relief="flat", bd=0, show=show, width=width, insertbackground=COLORS["text"],
            state=state, **kwargs
        )
        self.entry.pack(fill="both", expand=True, padx=8, pady=6)
        
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)

    def _on_focus_in(self, e):
        if str(self.entry.cget("state")) != "readonly":
            self.configure(bg=COLORS["primary"])

    def _on_focus_out(self, e):
        if str(self.entry.cget("state")) != "readonly":
            self.configure(bg=COLORS["border"])

    def get(self):
        return self.entry.get()

    def delete(self, first, last=None):
        self.entry.delete(first, last)

    def insert(self, index, string):
        self.entry.insert(index, string)

    def focus_set(self):
        self.entry.focus_set()

def auto_locate_docx_template():
    base = os.path.dirname(os.path.abspath(__file__))
    var_num = 1 if "вар 1" in base else 2
    grandparent = os.path.dirname(os.path.dirname(base))
    var_dir = os.path.join(grandparent, f"вариант {var_num}", "Модуль 6")
    if os.path.exists(var_dir):
        for entry in os.listdir(var_dir):
            if entry.startswith(f"Прил_4_В{var_num}_"):
                tpath = os.path.join(var_dir, entry, "ТестКейс.docx")
                if os.path.exists(tpath):
                    return tpath
    return None

class ValidatorApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"Валидация адресов Email — {COMPANY_NAME}")
        self.root.geometry("850x700")
        self.root.minsize(750, 550)
        self.root.configure(bg=COLORS["bg"])
        center_window(self.root, 850, 700)
        setup_styles()
        self.results = []
        self._build()

    def _build(self):
        header = tk.Frame(self.root, bg=COLORS["primary"], height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="  Модуль 6: Интеграция с API и Валидация Email",
                 font=FONTS["heading"], bg=COLORS["primary"], fg="white").pack(side="left", padx=10, pady=12)

        main = tk.Frame(self.root, bg=COLORS["bg"])
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # 1. API Fetch Block
        card1 = tk.LabelFrame(main, text="Получение данных от эмулятора", font=FONTS["body"],
                               bg=COLORS["surface"], padx=15, pady=10, bd=1, relief="solid")
        card1.pack(fill="x", pady=5)

        url_f = tk.Frame(card1, bg=COLORS["surface"])
        url_f.pack(fill="x", pady=4)
        tk.Label(url_f, text="URL запроса:", bg=COLORS["surface"], font=FONTS["body"]).pack(side="left")
        self.url_var = tk.StringVar(value=API_BASE_URL + API_METHOD)
        self.url_entry = ModernEntry(url_f, width=50)
        self.url_entry.pack(side="left", padx=5)
        self.url_entry.insert(0, self.url_var.get())

        btn_f = tk.Frame(card1, bg=COLORS["surface"])
        btn_f.pack(fill="x", pady=8)
        ModernButton(btn_f, text="📥 Получить данные с сервера", bg=COLORS["primary"], fg="white", command=self._fetch_data).pack(side="left", padx=5)
        ModernButton(btn_f, text="🔄 Использовать fallback URL", bg=COLORS["border"], fg=COLORS["text"], command=self._use_fallback).pack(side="left", padx=5)

        tk.Label(card1, text="Полученные данные:", bg=COLORS["surface"], font=FONTS["body"]).pack(anchor="w", pady=(5, 0))
        self.data_text = tk.Text(card1, height=2, font=FONTS["mono"], wrap="word", bg="#FAFAFA", bd=1, relief="solid")
        self.data_text.pack(fill="x", pady=3)

        # 2. Validation Block
        card2 = tk.LabelFrame(main, text="Валидация адресов Email", font=FONTS["body"],
                               bg=COLORS["surface"], padx=15, pady=10, bd=1, relief="solid")
        card2.pack(fill="x", pady=5)

        info = tk.Label(card2, text="Критерии валидации: Отсутствие спецсимволов и соответствие стандарту user@domain.zone",
                         font=FONTS["small"], bg=COLORS["surface"], fg=COLORS["text_sec"])
        info.pack(anchor="w")

        ModernButton(card2, text="🔍 Запустить тест валидации", bg=COLORS["accent"], fg="white", command=self._validate).pack(pady=8)

        self.result_label = tk.Label(card2, text="", font=FONTS["heading"], bg=COLORS["surface"])
        self.result_label.pack()

        # 3. Results Table
        card3 = tk.LabelFrame(main, text="Таблица результатов проверки", font=FONTS["body"],
                               bg=COLORS["surface"], padx=10, pady=10, bd=1, relief="solid")
        card3.pack(fill="both", expand=True, pady=5)

        cols = ("№", "Данные", "Действие", "Ожидаемый результат", "Результат")
        self.tree = ttk.Treeview(card3, columns=cols, show="headings", height=5)
        for c in cols:
            self.tree.heading(c, text=c)
            w = 40 if c == "№" else 150 if c in ("Данные", "Действие") else 220
            self.tree.column(c, width=w)
            
        self.tree.tag_configure("pass", background="#C8E6C9", foreground="#256029")
        self.tree.tag_configure("fail", background="#FFCDD2", foreground="#C63737")

        # Добавление вертикального и горизонтального скроллбаров
        sb_x = ttk.Scrollbar(card3, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=sb_x.set)
        sb_x.pack(side="bottom", fill="x")
        
        sb_y = ttk.Scrollbar(card3, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb_y.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        sb_y.pack(side="right", fill="y")

        # 4. Save Button
        ModernButton(main, text="💾 Экспортировать результаты в ТестКейс_результат.docx", bg=COLORS["success"], fg="white", command=self._save_docx).pack(pady=5)

        self.test_num = 0

    def _fetch_data(self):
        url = self.url_entry.get().strip()
        try:
            resp = requests.get(url, timeout=5)
            resp.raise_for_status()
            data = resp.json()
            value = data.get("value", str(data))
            self.data_text.delete("1.0", "end")
            self.data_text.insert("1.0", value)
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Ошибка подключения", "Не удалось подключиться к эмулятору API. Убедитесь, что TransferSimulator запущен на порту 4444.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить данные:\n{e}")

    def _use_fallback(self):
        self.url_entry.delete(0, "end")
        self.url_entry.insert(0, API_FALLBACK_URL + API_METHOD)

    def _validate(self):
        raw = self.data_text.get("1.0", "end").strip()
        if not raw:
            messagebox.showwarning("Внимание", "Сначала получите данные от эмулятора.")
            return

        emails = raw.split()
        if not emails:
            emails = [raw]

        all_valid = True
        for email in emails:
            # 1. Проверка на запрещенные символы
            forbidden = [ch for ch in email if not re.match(r"[a-zA-Z0-9@._-]", ch)]
            test1_pass = len(forbidden) == 0
            self.test_num += 1
            action1 = f"Проверка '{email}' на запрещенные символы"
            expect1 = "Отсутствие спецсимволов (разрешены латиница, цифры, @, ., _, -)"
            result1 = "Успешно" if test1_pass else f"Не успешно (найдены: {''.join(set(forbidden))})"
            tag1 = "pass" if test1_pass else "fail"
            self.tree.insert("", "end", values=(self.test_num, email, action1, expect1, result1), tags=(tag1,))
            self.results.append((action1, expect1, result1))

            # 2. Проверка формата (user@domain.zone)
            valid_format = re.match(r"^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email) is not None
            self.test_num += 1
            action2 = f"Проверка структуры email '{email}'"
            expect2 = "Соответствие стандартному формату адреса (user@domain.zone)"
            result2 = "Успешно" if valid_format else "Не успешно (неверная структура)"
            tag2 = "pass" if valid_format else "fail"
            self.tree.insert("", "end", values=(self.test_num, email, action2, expect2, result2), tags=(tag2,))
            self.results.append((action2, expect2, result2))

            if not (test1_pass and valid_format):
                all_valid = False

        if all_valid:
            self.result_label.config(text="✅ Все адреса валидны", fg=COLORS["success"])
        else:
            self.result_label.config(text="❌ Обнаружены ошибки в адресах", fg=COLORS["error"])

    def _save_docx(self):
        if not self.results:
            messagebox.showinfo("Информация", "Нет результатов проверки для сохранения.")
            return
        if not HAS_DOCX:
            messagebox.showerror("Ошибка", "Библиотека python-docx не найдена. Установите: pip install python-docx")
            return

        template_path = auto_locate_docx_template()
        if not template_path:
            messagebox.showerror("Ошибка", "Шаблон ТестКейс.docx не найден во вложенных папках варианта.")
            return

        output_path = os.path.join(os.path.dirname(template_path), "ТестКейс_результат.docx")
        try:
            doc = Document(template_path)
            if not doc.tables:
                messagebox.showerror("Ошибка", "В документе-шаблоне не найдены таблицы.")
                return

            table = doc.tables[0]
            filled_count = 0
            
            for row in table.rows:
                cells = row.cells
                if len(cells) >= 3 and cells[0].text.strip() == "" and cells[1].text.strip() == "":
                    if filled_count < len(self.results):
                        action, expect, result = self.results[filled_count]
                        cells[0].text = action
                        cells[1].text = expect
                        cells[2].text = result
                        filled_count += 1

            while filled_count < len(self.results):
                action, expect, result = self.results[filled_count]
                row_cells = table.add_row().cells
                row_cells[0].text = action
                row_cells[1].text = expect
                row_cells[2].text = result
                filled_count += 1

            doc.save(output_path)
            messagebox.showinfo("Успех", f"Результаты сохранены в:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось обновить файл документа:\n{e}")

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    ValidatorApp().run()
