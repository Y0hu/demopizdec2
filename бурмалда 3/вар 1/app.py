# ============================================================
# app.py — Главное приложение информационной системы (Модуль 4)
# ============================================================
import tkinter as tk
from tkinter import ttk, messagebox
import random, os
import database as db
from config import *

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
                    rowheight=35,
                    borderwidth=0)
    style.configure("Treeview.Heading", 
                    background=COLORS["bg"], 
                    foreground=COLORS["text_sec"], 
                    font=FONTS["button"],
                    relief="flat",
                    padding=[5, 10])
    style.map("Treeview.Heading", background=[("active", COLORS["selected"])])
    style.configure("TCombobox", padding=5)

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
            new_rgb = tuple(min(255, int(c * 1.1)) for c in rgb)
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
        self.entry.pack(fill="both", expand=True, padx=10, pady=8)
        
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)

    def _on_focus_in(self, e):
        if str(self.entry.cget("state")) != "readonly":
            self.configure(bg=COLORS["primary"])

    def _on_focus_out(self, e):
        if str(self.entry.cget("state")) != "readonly":
            self.configure(bg=COLORS["border"])

    def get(self): return self.entry.get()
    def delete(self, first, last=None):
        s = str(self.entry.cget("state"))
        if s == "readonly": self.entry.configure(state="normal")
        self.entry.delete(first, last)
        if s == "readonly": self.entry.configure(state="readonly")
    def insert(self, index, string):
        s = str(self.entry.cget("state"))
        if s == "readonly": self.entry.configure(state="normal")
        self.entry.insert(index, string)
        if s == "readonly": self.entry.configure(state="readonly")
    def focus_set(self): self.entry.focus_set()
    def bind(self, event, handler): self.entry.bind(event, handler)
    def configure(self, **kwargs):
        if "state" in kwargs:
            self.entry.configure(state=kwargs["state"])
            if kwargs["state"] == "readonly":
                self.entry.configure(readonlybackground=COLORS["row_odd"])
            del kwargs["state"]
        if kwargs: super().configure(**kwargs)
    def config(self, **kwargs): self.configure(**kwargs)

# ==================== УНИКАЛЬНАЯ КАПЧА ====================
class CaptchaWidget(tk.Frame):
    def __init__(self, parent, on_success, on_fail):
        super().__init__(parent, bg=COLORS["surface"])
        self.on_success = on_success
        self.on_fail = on_fail
        self._build()
        self.shuffle()

    def _build(self):
        tk.Label(self, text="Докажите, что вы не робот:", font=FONTS["small"], bg=COLORS["surface"], fg=COLORS["text_sec"]).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0,5))
        
        self.canvas = tk.Canvas(self, width=140, height=50, bg="#1E1E1E", highlightthickness=0)
        self.canvas.grid(row=1, column=0, rowspan=2, padx=(0, 15))
        self.canvas.bind("<Button-1>", lambda e: self.shuffle())
        
        self.entry = ModernEntry(self, width=12, font=("Consolas", 12, "bold"))
        self.entry.grid(row=1, column=1, sticky="s")
        
        btn_f = tk.Frame(self, bg=COLORS["surface"])
        btn_f.grid(row=2, column=1, sticky="n", pady=5)
        
        ModernButton(btn_f, text="OK", bg=COLORS["primary"], fg="white", width=12, command=self._check).pack(fill="x")
        
        self.status = tk.Label(self, text="", font=FONTS["small"], bg=COLORS["surface"])
        self.status.grid(row=3, column=0, columnspan=2, pady=2, sticky="w")

    def shuffle(self):
        chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
        self.captcha_text = "".join(random.choices(chars, k=5))
        self.canvas.delete("all")
        
        for _ in range(15):
            self.canvas.create_line(
                random.randint(0, 140), random.randint(0, 50),
                random.randint(0, 140), random.randint(0, 50),
                fill=random.choice(["#333", "#444", "#555"])
            )
            
        for i, char in enumerate(self.captcha_text):
            x = 20 + i * 22
            y = 25 + random.randint(-4, 4)
            self.canvas.create_text(x, y, text=char, font=("Consolas", 20, "bold"), fill=random.choice(["#00FF00", "#FF00FF", "#00FFFF", "#FFFF00"]))
            
        self.entry.delete(0, "end")
        self.status.config(text="", fg=COLORS["text"])

    def _check(self):
        if self.entry.get().strip().upper() == self.captcha_text:
            self.status.config(text=MSG_CAPTCHA_OK, fg=COLORS["success"])
            self.on_success()
        else:
            self.status.config(text=MSG_CAPTCHA_FAIL, fg=COLORS["error"])
            self.on_fail()
            self.shuffle()

# ==================== УНИКАЛЬНЫЙ ЭКРАН АВТОРИЗАЦИИ (Split-screen) ====================
class LoginFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["surface"])
        self.app = app
        self.captcha_passed = False
        self.fail_count = 0
        self._build()

    def _build(self):
        # Левая часть — бренд
        left_f = tk.Frame(self, bg=COLORS["primary"], width=450)
        left_f.pack(side="left", fill="y")
        left_f.pack_propagate(False)
        
        tk.Label(left_f, text=COMPANY_NAME, font=("Segoe UI", 14), 
                 bg=COLORS["primary"], fg=COLORS["border"], anchor="w", wraplength=370, justify="left").pack(side="bottom", padx=40, pady=(0, 60), fill="x")
        tk.Label(left_f, text=APP_TITLE, font=("Segoe UI", 28, "bold"), 
                 bg=COLORS["primary"], fg="white", justify="left", anchor="sw", wraplength=370).pack(side="bottom", padx=40, pady=10, fill="x")

        # Правая часть — форма
        right_f = tk.Frame(self, bg=COLORS["surface"])
        right_f.pack(side="right", fill="both", expand=True)
        
        form_c = tk.Frame(right_f, bg=COLORS["surface"])
        form_c.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(form_c, text="Вход в систему", font=("Segoe UI", 24, "bold"), bg=COLORS["surface"], fg=COLORS["text"]).pack(anchor="w", pady=(0, 5))
        tk.Label(form_c, text="Пожалуйста, авторизуйтесь для продолжения", font=FONTS["body"], bg=COLORS["surface"], fg=COLORS["text_sec"]).pack(anchor="w", pady=(0, 30))

        tk.Label(form_c, text="Логин", font=FONTS["small"], bg=COLORS["surface"], fg=COLORS["text_sec"]).pack(anchor="w")
        self.login_entry = ModernEntry(form_c, width=35)
        self.login_entry.pack(fill="x", pady=(2, 15))

        tk.Label(form_c, text="Пароль", font=FONTS["small"], bg=COLORS["surface"], fg=COLORS["text_sec"]).pack(anchor="w")
        self.pass_entry = ModernEntry(form_c, width=35, show="●")
        self.pass_entry.pack(fill="x", pady=(2, 15))

        self.msg_label = tk.Label(form_c, text="", font=FONTS["small"], bg=COLORS["surface"])
        self.msg_label.pack(anchor="w", pady=5)

        if ENABLE_CAPTCHA:
            self.captcha = CaptchaWidget(form_c, self._captcha_ok, self._captcha_fail)
            self.captcha.pack(anchor="w", pady=10)

        ModernButton(form_c, text="Войти", bg=COLORS["text"], fg="white", width=20, command=self._login, pady=8).pack(anchor="w", pady=(20, 0))

        self.login_entry.focus_set()
        self.login_entry.bind("<Return>", lambda e: self.pass_entry.focus_set())
        self.pass_entry.bind("<Return>", lambda e: self._login())

    def _captcha_ok(self):
        self.captcha_passed = True

    def _captcha_fail(self):
        self.captcha_passed = False
        self.fail_count += 1
        if self.fail_count >= MAX_FAILED_ATTEMPTS:
            login = self.login_entry.get().strip()
            if login:
                conn = db.get_connection()
                conn.execute(f"UPDATE {TABLE_USERS} SET is_blocked=1 WHERE login=?", (login,))
                conn.commit(); conn.close()
            self._show_msg(MSG_AUTH_BLOCKED, "error")

    def _login(self):
        login = self.login_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not login or not password:
            self._show_msg(MSG_FIELDS_EMPTY, "error"); return
        if ENABLE_CAPTCHA and not self.captcha_passed:
            self._show_msg("Сначала пройдите капчу", "error"); return
            
        user, err = db.check_login(login, password)
        if err == "blocked":
            self._show_msg(MSG_AUTH_BLOCKED, "error")
        elif err:
            self.fail_count += 1
            if ENABLE_CAPTCHA:
                self.captcha_passed = False
                self.captcha.shuffle()
            if self.fail_count >= MAX_FAILED_ATTEMPTS:
                self._show_msg(MSG_AUTH_BLOCKED, "error")
            else:
                self._show_msg(MSG_AUTH_ERROR, "error")
        else:
            self._show_msg(MSG_AUTH_SUCCESS, "success")
            self.after(500, lambda: self.app.show_main(user))

    def _show_msg(self, text, kind="error"):
        color = COLORS["error"] if kind == "error" else COLORS["success"]
        self.msg_label.config(text=text, fg=color)

# ==================== АДМИН-ПАНЕЛЬ ====================
class AdminPanel(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self._build()
        self.refresh()

    def _build(self):
        tk.Label(self, text="Администрирование", font=("Segoe UI", 20, "bold"), bg=COLORS["bg"], fg=COLORS["text"]).pack(anchor="w", padx=30, pady=(30, 10))
        
        main_pane = tk.Frame(self, bg=COLORS["bg"])
        main_pane.pack(fill="both", expand=True, padx=30, pady=10)

        # Левая часть — список
        left_f = tk.Frame(main_pane, bg=COLORS["surface"], padx=20, pady=20)
        left_f.pack(side="left", fill="both", expand=True, padx=(0, 15))

        tk.Label(left_f, text="Пользователи системы", font=FONTS["heading"], bg=COLORS["surface"]).pack(anchor="w", pady=(0, 10))

        cols = ("id", "login", "role", "is_blocked")
        self.tree = ttk.Treeview(left_f, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=100 if c != "id" else 50)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Правая часть — формы
        right_f = tk.Frame(main_pane, bg=COLORS["bg"], width=350)
        right_f.pack(side="right", fill="y")
        right_f.pack_propagate(False)

        form = tk.Frame(right_f, bg=COLORS["surface"], padx=20, pady=20)
        form.pack(fill="x", pady=(0, 15))
        
        tk.Label(form, text="Редактор профиля", font=FONTS["heading"], bg=COLORS["surface"]).pack(anchor="w", pady=(0, 15))
        
        tk.Label(form, text="Логин", font=FONTS["small"], bg=COLORS["surface"]).pack(anchor="w")
        self.e_login = ModernEntry(form)
        self.e_login.pack(fill="x", pady=(2, 10))

        tk.Label(form, text="Пароль", font=FONTS["small"], bg=COLORS["surface"]).pack(anchor="w")
        self.e_pass = ModernEntry(form)
        self.e_pass.pack(fill="x", pady=(2, 10))

        tk.Label(form, text="Группа", font=FONTS["small"], bg=COLORS["surface"]).pack(anchor="w")
        self.e_role = ttk.Combobox(form, state="readonly", font=FONTS["body"])
        self.e_role.pack(fill="x", pady=(2, 15))

        btns = tk.Frame(form, bg=COLORS["surface"])
        btns.pack(fill="x")
        ModernButton(btns, text="Добавить", bg=COLORS["success"], fg="white", command=self._add_user).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ModernButton(btns, text="Сохранить", bg=COLORS["primary"], fg="white", command=self._save_user).pack(side="left", expand=True, fill="x", padx=5)
        ModernButton(btns, text="Разблок.", bg=COLORS["accent"], fg="white", command=self._unblock_user).pack(side="left", expand=True, fill="x", padx=(5, 0))
        
        self.msg = tk.Label(form, text="", font=FONTS["small"], bg=COLORS["surface"])
        self.msg.pack(pady=5)

        g_form = tk.Frame(right_f, bg=COLORS["surface"], padx=20, pady=20)
        g_form.pack(fill="both", expand=True)
        tk.Label(g_form, text="Группы доступа", font=FONTS["heading"], bg=COLORS["surface"]).pack(anchor="w", pady=(0, 10))
        
        self.group_list = tk.Listbox(g_form, font=FONTS["body"], height=6, bd=0, bg=COLORS["bg"], highlightthickness=1, highlightbackground=COLORS["border"])
        self.group_list.pack(fill="both", expand=True, pady=(0, 10))

        self.e_group = ModernEntry(g_form)
        self.e_group.pack(fill="x", pady=(0, 10))

        g_btns = tk.Frame(g_form, bg=COLORS["surface"])
        g_btns.pack(fill="x")
        ModernButton(g_btns, text="Создать", bg=COLORS["text"], fg="white", command=self._add_group).pack(side="left", expand=True, fill="x", padx=(0, 5))
        ModernButton(g_btns, text="Удалить", bg=COLORS["error"], fg="white", command=self._delete_group).pack(side="left", expand=True, fill="x", padx=(5, 0))

        self.sel_id = None

    def refresh(self):
        for row in self.tree.get_children(): self.tree.delete(row)
        for u in db.get_all_users():
            bl = "Да" if u["is_blocked"] else "Нет"
            tag = "blocked" if u["is_blocked"] else ""
            self.tree.insert("", "end", values=(u["id"], u["login"], u["role"], bl), tags=(tag,))
        self.tree.tag_configure("blocked", background=COLORS["blocked"], foreground=COLORS["error"])

        self.group_list.delete(0, "end")
        groups = db.get_user_groups()
        for g in groups: self.group_list.insert("end", g)
        self.e_role.config(values=groups)
        if groups: self.e_role.set(groups[0])

    def _on_select(self, _):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0], "values")
        self.sel_id = vals[0]
        self.e_login.delete(0, "end"); self.e_login.insert(0, vals[1])
        self.e_role.set(vals[2])
        self.e_pass.delete(0, "end")

    def _add_user(self):
        login = self.e_login.get().strip()
        pwd = self.e_pass.get().strip()
        role = self.e_role.get()
        if not login or not pwd: self.msg.config(text=MSG_FIELDS_EMPTY, fg=COLORS["error"]); return
        ok, err = db.add_user(login, pwd, role)
        if not ok: self.msg.config(text="Логин занят", fg=COLORS["error"])
        else: self.msg.config(text="Добавлен", fg=COLORS["success"]); self.refresh()

    def _save_user(self):
        if not self.sel_id: return
        db.update_user(int(self.sel_id), login=self.e_login.get().strip(), password=self.e_pass.get().strip() or None, role=self.e_role.get())
        self.msg.config(text="Сохранено", fg=COLORS["success"]); self.refresh()

    def _unblock_user(self):
        if not self.sel_id: return
        db.update_user(int(self.sel_id), is_blocked=0)
        self.msg.config(text="Разблокирован", fg=COLORS["success"]); self.refresh()

    def _add_group(self):
        name = self.e_group.get().strip()
        if name and db.add_user_group(name)[0]:
            self.e_group.delete(0, "end"); self.refresh()

    def _delete_group(self):
        sel = self.group_list.curselection()
        if not sel: return
        name = self.group_list.get(sel[0])
        if name not in ["Администратор", "Пользователь"] and messagebox.askyesno("Удаление", f"Удалить группу '{name}'?"):
            db.delete_user_group(name)
            self.refresh()

# ==================== ДИНАМИЧЕСКИЙ РЕДАКТОР СТРОК (Toplevel) ====================
class DynamicRowEditor(tk.Toplevel):
    def __init__(self, parent, table_name, row_data=None, on_save=None):
        super().__init__(parent)
        self.table_name = table_name
        self.row_data = row_data
        self.on_save = on_save
        self.title(table_name)
        self.geometry("450x600")
        self.configure(bg=COLORS["bg"])
        self.transient(parent)
        self.grab_set()
        self.pk_col = db.get_primary_key(table_name)
        self.cols_info = db.get_table_columns_info(table_name)
        self.fk_map = {fk["from"]: fk for fk in db.get_foreign_keys(table_name)}
        self.entries = {}
        self._build()
        center_window(self, 450, 600)

    def _build(self):
        tk.Label(self, text=self.table_name, font=("Segoe UI", 18, "bold"), bg=COLORS["bg"], fg=COLORS["text"]).pack(pady=(20, 10))
        
        canvas = tk.Canvas(self, bg=COLORS["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        form = tk.Frame(canvas, bg=COLORS["bg"])

        form.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=form, anchor="nw", width=420)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="top", fill="both", expand=True, padx=15)

        for col in self.cols_info:
            cname = col["name"]
            is_pk = col["pk"] > 0
            if is_pk and not self.row_data: continue
            
            lbl = cname + (" *" if col["notnull"] else "")
            tk.Label(form, text=lbl, font=FONTS["small"], bg=COLORS["bg"], fg=COLORS["text_sec"]).pack(anchor="w", pady=(10, 0))
            
            fk = self.fk_map.get(cname)
            if fk:
                ref_table = fk["table"]
                options = db.get_referenced_options(ref_table)
                entry = ttk.Combobox(form, values=options, state="readonly", font=FONTS["body"])
                entry.pack(fill="x", pady=5)
                if self.row_data:
                    current_val = self.row_data.get(cname)
                    if current_val is not None:
                        prefix = f"{current_val}:"
                        found = False
                        for opt in options:
                            if opt.startswith(prefix) or opt == str(current_val):
                                entry.set(opt)
                                found = True
                                break
                        if not found:
                            entry.set(str(current_val))
                elif options:
                    entry.set(options[0])
            else:
                entry = ModernEntry(form)
                entry.pack(fill="x", pady=2)
                
                if is_pk and self.row_data:
                    entry.insert(0, str(self.row_data.get(cname, "")))
                    entry.config(state="readonly")
                elif self.row_data:
                    val = self.row_data.get(cname)
                    entry.insert(0, str(val) if val is not None else "")
            
            self.entries[cname] = entry

        btn_f = tk.Frame(self, bg=COLORS["bg"])
        btn_f.pack(fill="x", padx=15, pady=20)
        ModernButton(btn_f, text="Отмена", bg=COLORS["border"], fg=COLORS["text"], command=self.destroy).pack(side="left", expand=True, fill="x", padx=(0,5))
        ModernButton(btn_f, text="Сохранить", bg=COLORS["primary"], fg="white", command=self._save).pack(side="left", expand=True, fill="x", padx=(5,0))

    def _save(self):
        data = {}
        for cname, entry in self.entries.items():
            if not isinstance(entry, ttk.Combobox) and str(entry.entry.cget("state")) == "readonly":
                continue
                
            val = entry.get().strip()
            
            if isinstance(entry, ttk.Combobox) and ":" in val:
                val = val.split(":", 1)[0].strip()

            col_meta = [c for c in self.cols_info if c["name"] == cname][0]
            
            if val == "":
                if col_meta["notnull"]:
                    messagebox.showerror("Ошибка", f"Поле '{cname}' обязательно!")
                    return
                val = None
            else:
                col_type = col_meta["type"].upper()
                if "INT" in col_type:
                    try: val = int(val)
                    except: messagebox.showerror("Ошибка", f"Поле '{cname}' должно быть целым числом!"); return
                elif "REAL" in col_type or "FLOAT" in col_type:
                    try: val = float(val)
                    except: messagebox.showerror("Ошибка", f"Поле '{cname}' должно быть числом!"); return
            
            data[cname] = val

        if self.row_data:
            ok, err = db.update_row(self.table_name, self.pk_col, self.row_data[self.pk_col], data)
        else:
            ok, err = db.insert_row(self.table_name, data)

        if ok:
            if self.on_save: self.on_save()
            self.destroy()
        else:
            msg = err
            if "FOREIGN KEY" in err or "foreign key" in err.lower():
                msg = "Ошибка связи (внешний ключ): Выберите существующее значение из списка или проверьте связанные таблицы!"
            messagebox.showerror("Ошибка БД", msg)

# ==================== ПРОСМОТРЩИК ТАБЛИЦ ====================
class DataViewer(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS["bg"])
        self._build()

    def _build(self):
        tk.Label(self, text="Обозреватель данных", font=("Segoe UI", 20, "bold"), bg=COLORS["bg"], fg=COLORS["text"]).pack(anchor="w", padx=30, pady=(30, 10))
        
        top = tk.Frame(self, bg=COLORS["bg"])
        top.pack(fill="x", padx=30, pady=10)
        
        self.tables = [t for t in db.get_table_names() if t not in (TABLE_USERS, "sqlite_sequence", "ГруппыПользователей")]
        self.combo = ttk.Combobox(top, values=self.tables, state="readonly", font=FONTS["body"], width=30)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self._load_table)
        
        crud_bar = tk.Frame(top, bg=COLORS["bg"])
        crud_bar.pack(side="right")
        ModernButton(crud_bar, text="Добавить", bg=COLORS["success"], fg="white", command=self._add_row).pack(side="left", padx=4)
        ModernButton(crud_bar, text="Изменить", bg=COLORS["primary"], fg="white", command=self._edit_row).pack(side="left", padx=4)
        ModernButton(crud_bar, text="Удалить", bg=COLORS["error"], fg="white", command=self._delete_row).pack(side="left", padx=4)

        self.table_frame = tk.Frame(self, bg=COLORS["surface"], padx=2, pady=2)
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        if self.tables:
            self.combo.set(self.tables[0])
            self._load_table()

    def _load_table(self, event=None):
        tname = self.combo.get()
        if not tname: return
        for w in self.table_frame.winfo_children(): w.destroy()
            
        self.cols_info, self.rows = db.get_table_data(tname)
        if not self.cols_info: return
            
        self.tree = ttk.Treeview(self.table_frame, columns=self.cols_info, show="headings")
        for c in self.cols_info:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=130, minwidth=80)
        for i, row in enumerate(self.rows):
            vals = [row.get(c, "") for c in self.cols_info]
            self.tree.insert("", "end", values=vals, tags=("odd" if i % 2 else "even",))
        
        self.tree.tag_configure("even", background=COLORS["surface"])
        self.tree.tag_configure("odd", background=COLORS["bg"])
        
        # Добавление вертикального и горизонтального скроллбаров
        sb_x = ttk.Scrollbar(self.table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=sb_x.set)
        sb_x.pack(side="bottom", fill="x")
        
        sb_y = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb_y.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        sb_y.pack(side="right", fill="y")

    def _get_selected_row(self):
        if not hasattr(self, 'tree') or not self.tree.selection(): return None
        return dict(zip(self.cols_info, self.tree.item(self.tree.selection()[0], "values")))

    def _add_row(self): DynamicRowEditor(self, self.combo.get(), on_save=self._load_table)
    def _edit_row(self):
        r = self._get_selected_row()
        if r: DynamicRowEditor(self, self.combo.get(), row_data=r, on_save=self._load_table)
    def _delete_row(self):
        r = self._get_selected_row()
        if not r: return
        pk_col = db.get_primary_key(self.combo.get())
        if messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            ok, err = db.delete_row(self.combo.get(), pk_col, r.get(pk_col))
            if ok:
                self._load_table()
            else:
                msg = err
                if "FOREIGN KEY" in err or "foreign key" in err.lower():
                    msg = "Невозможно удалить запись, так как она связана с данными в других таблицах!"
                messagebox.showerror("Ошибка удаления", msg)

# ==================== SQL-ПРОЦЕССОР ====================
class QueryRunner(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS["bg"])
        self._build()

    def _build(self):
        tk.Label(self, text="Аналитика и Запросы", font=("Segoe UI", 20, "bold"), bg=COLORS["bg"], fg=COLORS["text"]).pack(anchor="w", padx=30, pady=(30, 10))
        
        editor_f = tk.Frame(self, bg=COLORS["surface"], padx=5, pady=5)
        editor_f.pack(fill="x", padx=30, pady=5)
        
        self.text_sql = tk.Text(editor_f, font=FONTS["mono"], height=8, bg=COLORS["surface"], bd=0, highlightthickness=0)
        self.text_sql.pack(fill="x")
        self.text_sql.insert("1.0", MODULE_3_QUERY.strip())
        
        btns = tk.Frame(self, bg=COLORS["bg"])
        btns.pack(fill="x", padx=30, pady=10)
        ModernButton(btns, text="Выполнить", bg=COLORS["primary"], fg="white", command=self._run_query).pack(side="left")
        self.status = tk.Label(btns, text="", font=FONTS["small"], bg=COLORS["bg"])
        self.status.pack(side="left", padx=15)

        self.res_frame = tk.Frame(self, bg=COLORS["surface"], padx=2, pady=2)
        self.res_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))

    def _run_query(self):
        query = self.text_sql.get("1.0", "end").strip()
        if not query: return
        for w in self.res_frame.winfo_children(): w.destroy()
            
        cols, rows, err = db.execute_query(query)
        if err:
            self.status.config(text="Ошибка", fg=COLORS["error"])
            tk.Label(self.res_frame, text=err, bg=COLORS["surface"], fg=COLORS["error"], font=FONTS["mono"], justify="left").pack(anchor="nw", padx=10, pady=10)
            return
            
        tree = ttk.Treeview(self.res_frame, columns=cols, show="headings")
        for c in cols: tree.heading(c, text=c); tree.column(c, width=140, minwidth=80)
        for i, row in enumerate(rows): tree.insert("", "end", values=row, tags=("odd" if i % 2 else "even",))
        tree.tag_configure("even", background=COLORS["surface"])
        tree.tag_configure("odd", background=COLORS["bg"])
        
        # Добавление вертикального и горизонтального скроллбаров
        sb_x = ttk.Scrollbar(self.res_frame, orient="horizontal", command=tree.xview)
        tree.configure(xscrollcommand=sb_x.set)
        sb_x.pack(side="bottom", fill="x")
        
        sb_y = ttk.Scrollbar(self.res_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb_y.set)
        
        tree.pack(side="left", fill="both", expand=True)
        sb_y.pack(side="right", fill="y")
        self.status.config(text=f"Успех. Строк: {len(rows)}", fg=COLORS["success"])

# ==================== УНИКАЛЬНОЕ ГЛАВНОЕ ОКНО (Sidebar Layout) ====================
class MainWindow(tk.Frame):
    def __init__(self, parent, app, user):
        super().__init__(parent, bg=COLORS["bg"])
        self.app = app
        self.user = user
        self.current_view = None
        self.nav_buttons = {}
        self._build()

    def _build(self):
        # Боковая панель
        self.sidebar = tk.Frame(self, bg=COLORS["primary"], width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Контентная часть
        self.content = tk.Frame(self, bg=COLORS["bg"])
        self.content.pack(side="right", fill="both", expand=True)

        # Логотип и профиль
        tk.Label(self.sidebar, text=APP_TITLE, font=("Segoe UI", 16, "bold"), 
                 bg=COLORS["primary"], fg="white", justify="left", wraplength=200).pack(anchor="w", padx=20, pady=(30, 5))
        
        profile_f = tk.Frame(self.sidebar, bg=COLORS["primary_light"], padx=15, pady=10)
        profile_f.pack(fill="x", pady=20)
        tk.Label(profile_f, text=self.user['login'], font=("Segoe UI", 12, "bold"), bg=COLORS["primary_light"], fg="white").pack(anchor="w")
        tk.Label(profile_f, text=self.user['role'], font=("Segoe UI", 9), bg=COLORS["primary_light"], fg=COLORS["border"]).pack(anchor="w")

        # Меню навигации с подсветкой активной вкладки
        self._nav_btn("tables", "📊 Таблицы БД", lambda: self._show_view(DataViewer, "tables"))
        self._nav_btn("analytics", "📈 Аналитика", lambda: self._show_view(QueryRunner, "analytics"))
        if self.user["role"] == "Администратор":
            self._nav_btn("admin", "👥 Админка", lambda: self._show_view(AdminPanel, "admin"))

        tk.Frame(self.sidebar, bg=COLORS["primary"]).pack(fill="y", expand=True)

        # Кнопка выхода
        exit_btn = tk.Button(self.sidebar, text="Выйти", bg=COLORS["error"], fg="white", font=("Segoe UI", 11, "bold"), 
                             relief="flat", bd=0, command=self.app.show_login, cursor="hand2", pady=12)
        exit_btn.pack(side="bottom", fill="x")
        exit_btn.bind("<Enter>", lambda e: exit_btn.configure(bg="#A52A2A"))
        exit_btn.bind("<Leave>", lambda e: exit_btn.configure(bg=COLORS["error"]))

        self._show_view(DataViewer, "tables")

    def _nav_btn(self, name, text, command):
        btn = tk.Button(self.sidebar, text=text, bg=COLORS["primary"], fg="white", font=("Segoe UI", 12), 
                        relief="flat", bd=0, command=command, cursor="hand2", anchor="w", padx=20, pady=12)
        btn.pack(fill="x")
        self.nav_buttons[name] = btn
        
        btn.bind("<Enter>", lambda e: self._on_hover_enter(name))
        btn.bind("<Leave>", lambda e: self._on_hover_leave(name))

    def _on_hover_enter(self, name):
        if name != self.active_name:
            self.nav_buttons[name].configure(bg=COLORS["primary_light"])

    def _on_hover_leave(self, name):
        if name != self.active_name:
            self.nav_buttons[name].configure(bg=COLORS["primary"])

    def _show_view(self, view_class, name):
        self.active_name = name
        for k, btn in self.nav_buttons.items():
            if k == name:
                btn.configure(bg=COLORS["primary_light"])
            else:
                btn.configure(bg=COLORS["primary"])
                
        if self.current_view: self.current_view.destroy()
        if view_class == AdminPanel: self.current_view = view_class(self.content, self.app)
        else: self.current_view = view_class(self.content)
        self.current_view.pack(fill="both", expand=True)

# ==================== ПРИЛОЖЕНИЕ ====================
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry("1100x750")
        self.root.minsize(1000, 700)
        self.root.configure(bg=COLORS["bg"])
        center_window(self.root, 1100, 750)
        setup_styles()
        db.init_system_tables()
        self.current_frame = None
        self.show_login()

    def _switch(self, frame_cls, *args):
        if self.current_frame: self.current_frame.destroy()
        self.current_frame = frame_cls(self.root, *args)
        self.current_frame.pack(fill="both", expand=True)

    def show_login(self): self._switch(LoginFrame, self)
    def show_main(self, user): self._switch(MainWindow, self, user)
    def run(self): self.root.mainloop()

if __name__ == "__main__":
    App().run()
