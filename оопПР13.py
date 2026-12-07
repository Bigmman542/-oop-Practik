import os, io, datetime, tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyodbc
from PIL import Image, ImageTk

F = "%d.%m.%Y"
LK = {"Код_касети": ("Касети", "Код_касети", "Назва_касети"), "Код_клієнта": ("Клієнт", "Код_клієнта", "ПІБ")}


def d(v, k):
    return "" if v is None else v.strftime(F) if k == "d" else ("Так" if v else "Ні") if k == "b" else str(v)


class P(ttk.Frame):
    def __init__(s, p, db, t, key, f, cb=None):
        super().__init__(p)
        s.db, s.t, s.key, s.f, s.cb = db, t, key, f, cb
        s.w, s.cur, s.new, s.rows, s.lm, s.lr = {}, None, False, {}, {}, {}
        s.side = ttk.Frame(s)
        s.side.pack(side="right", fill="y", padx=8)
        s.sd()
        m = ttk.Frame(s)
        m.pack(fill="both", expand=True)
        s.tc = [c for c, k in f if k != "m" and not (k == "a" and t == "Пункт_прокату")]
        s.tr = ttk.Treeview(m, columns=s.tc, show="headings", height=8, selectmode="browse")
        for c in s.tc:
            s.tr.heading(c, text=c.replace("_", " "))
            s.tr.column(c, width=130)
        s.tr.pack(fill="both", expand=True, padx=8, pady=8)
        s.tr.bind("<<TreeviewSelect>>", s.sel)
        n = ttk.Frame(m)
        n.pack(fill="x", padx=8)
        for x, c in [("|<", lambda: s.go(0)), ("<", lambda: s.go(max(s.idx() - 1, 0))),
                     (">", lambda: s.go(s.idx() + 1)), (">|", lambda: s.go(-1)), ("Новий", s.add),
                     ("Видалити", s.rm), ("Зберегти", s.save), ("Скасувати", lambda: s.load(s.cur))]:
            ttk.Button(n, text=x, command=c, width=9 if len(x) > 2 else 4).pack(side="left", padx=2)
        fm = ttk.Frame(m)
        fm.pack(fill="x", padx=8, pady=8)
        for r, (c, k) in enumerate([x for x in f if x[1] != "a"]):
            ttk.Label(fm, text=c.replace("_", " ") + ":").grid(row=r, column=0, sticky="ne", pady=2)
            if k == "m":
                w = tk.Text(fm, width=45, height=4)
            elif k == "b":
                v = tk.BooleanVar()
                w = ttk.Checkbutton(fm, variable=v)
                w.v = v
            elif k == "l":
                w = ttk.Combobox(fm, state="readonly", width=42)
            else:
                w = ttk.Entry(fm, width=45)
            w.grid(row=r, column=1, sticky="w", padx=4, pady=2)
            s.w[c] = w
        s.load()

    def sd(s): pass
    def on_sel(s, r): pass
    def on_clr(s): pass

    def idx(s):
        x = s.tr.selection()
        return s.tr.index(x[0]) if x else -1

    def go(s, i):
        k = s.tr.get_children()
        if k:
            s.tr.selection_set(k[i if i < len(k) else -1])

    def clr(s):
        if s.key in s.w:
            s.w[s.key].state(["!disabled"])
        for c, k in s.f:
            if c in s.w:
                w = s.w[c]
                if k == "m": w.delete("1.0", "end")
                elif k == "b": w.v.set(False)
                elif k == "l": w.set("")
                else: w.delete(0, "end")

    def fill(s, r):
        s.clr()
        for c, k in s.f:
            if c in s.w:
                w, v = s.w[c], r[c]
                if k == "m": w.insert("1.0", v or "")
                elif k == "b": w.v.set(bool(v))
                elif k == "l": w.set(s.lm[c].get(v, ""))
                else: w.insert(0, d(v, k))
        if s.key in s.w:
            s.w[s.key].state(["disabled"])

    def get(s, c, k):
        w = s.w[c]
        if k == "b": return bool(w.v.get())
        if k == "l": return s.lr[c].get(w.get())
        x = w.get("1.0", "end").strip() if k == "m" else w.get().strip()
        if not x: return None
        return {"i": int, "f": lambda z: float(z.replace(",", ".")),
                "d": lambda z: datetime.datetime.strptime(z, F)}.get(k, str)(x)

    def load(s, sel=None):
        q = s.db.cursor()
        for c, k in s.f:
            if k == "l":
                t, a, b = LK[c]
                rs = q.execute(f"SELECT [{a}],[{b}] FROM [{t}]").fetchall()
                s.lm[c] = {r[0]: r[1] for r in rs}
                s.lr[c] = {r[1]: r[0] for r in rs}
                s.w[c]["values"] = list(s.lr[c])
        cols = [c for c, k in s.f]
        kd = dict(s.f)
        rs = q.execute(f"SELECT {','.join('[' + c + ']' for c in cols)} FROM [{s.t}] ORDER BY [{s.key}]").fetchall()
        s.rows = {}
        s.tr.delete(*s.tr.get_children())
        for r in rs:
            rec = dict(zip(cols, r))
            i = str(rec[s.key])
            s.rows[i] = rec
            s.tr.insert("", "end", iid=i, values=[s.lm[c].get(rec[c], "") if kd[c] == "l" else d(rec[c], kd[c]) for c in s.tc])
        s.new = False
        kids = s.tr.get_children()
        if kids:
            s.tr.selection_set(str(sel) if str(sel) in s.rows else kids[0])
            s.sel()
        else:
            s.cur = None
            s.clr()
            s.on_clr()

    def sel(s, e=None):
        x = s.tr.selection()
        if x:
            s.new = False
            r = s.rows[x[0]]
            s.cur = r[s.key]
            s.fill(r)
            s.on_sel(r)

    def add(s):
        s.tr.selection_set(())
        s.new, s.cur = True, None
        s.clr()
        s.on_clr()

    def save(s):
        v = {}
        try:
            for c, k in s.f:
                if k == "a": continue
                v[c] = s.get(c, k)
                if v[c] is None and (k == "l" or c == s.key):
                    return messagebox.showwarning("Увага", "Заповніть поле " + c)
        except ValueError:
            return messagebox.showerror("Помилка", "Невірний формат даних")
        ks = [c for c in v if s.new or c != s.key]
        ph = ["NULL" if v[c] is None else "?" for c in ks]
        p = [v[c] for c in ks if v[c] is not None]
        try:
            q = s.db.cursor()
            if s.new:
                q.execute(f"INSERT INTO [{s.t}] ({','.join('[' + c + ']' for c in ks)}) VALUES ({','.join(ph)})", p)
                n = int(q.execute("SELECT @@IDENTITY").fetchone()[0]) if dict(s.f)[s.key] == "a" else v[s.key]
            else:
                q.execute(f"UPDATE [{s.t}] SET {','.join('[' + c + ']=' + h for c, h in zip(ks, ph))} WHERE [{s.key}]=?", p + [s.cur])
                n = s.cur
        except pyodbc.Error as e:
            return messagebox.showerror("Помилка БД", str(e))
        s.load(n)
        s.cb and s.cb()

    def rm(s):
        if s.cur is None or not messagebox.askyesno("Видалення", "Видалити запис?"): return
        try:
            s.db.cursor().execute(f"DELETE FROM [{s.t}] WHERE [{s.key}]=?", s.cur)
        except pyodbc.Error as e:
            return messagebox.showerror("Помилка БД", str(e))
        s.load()
        s.cb and s.cb()


class S(P):
    def sd(s):
        s.data = s.img = None
        s.lb = tk.Label(s.side, text="Немає фото", width=30, height=15, bg="#eee")
        s.lb.pack()
        ttk.Button(s.side, text="Завантажити фото", command=s.ld).pack(fill="x", pady=2)
        ttk.Button(s.side, text="Зберегти фото", command=s.sv).pack(fill="x")

    def show(s, b):
        try:
            im = Image.open(io.BytesIO(b))
            im.thumbnail((250, 300))
            s.img = ImageTk.PhotoImage(im)
            s.lb.config(image=s.img, text="", width=250, height=300)
        except Exception:
            s.on_clr()

    def ld(s):
        p = filedialog.askopenfilename(filetypes=[("Зображення", "*.jpg *.jpeg *.png *.bmp")])
        if p:
            s.data = open(p, "rb").read()
            s.show(s.data)

    def sv(s):
        if s.cur is None or not s.data:
            return messagebox.showwarning("Увага", "Виберіть запис і завантажте фото")
        try:
            s.db.cursor().execute("UPDATE [Студенти] SET [Фотографія]=? WHERE [Код]=?", pyodbc.Binary(s.data), s.cur)
        except pyodbc.Error as e:
            return messagebox.showerror("Помилка БД", str(e))
        messagebox.showinfo("Готово", "Фото збережено")

    def on_sel(s, r):
        x = s.db.cursor().execute("SELECT [Фотографія] FROM [Студенти] WHERE [Код]=?", s.cur).fetchone()
        s.data = bytes(x[0]) if x and x[0] else None
        s.show(s.data) if s.data else s.on_clr()

    def on_clr(s):
        s.data = None
        s.lb.config(image="", text="Немає фото", width=30, height=15)


def main():
    r = tk.Tk()
    r.title("Практична робота № 7")
    r.geometry("1100x720")
    d0 = os.path.dirname(os.path.abspath(__file__))
    p = next((os.path.join(d0, n) for n in ("Students.mdb", "Students.accdb") if os.path.exists(os.path.join(d0, n))), None) \
        or filedialog.askopenfilename(filetypes=[("Access", "*.mdb *.accdb")])
    try:
        db = pyodbc.connect(r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + p, autocommit=True)
    except Exception as e:
        return messagebox.showerror("Помилка підключення", str(e))
    nb = ttk.Notebook(r)
    nb.pack(fill="both", expand=True)
    nb.add(S(nb, db, "Студенти", "Код", [("Код", "a"), ("ПІБ", "t"), ("Група", "t"), ("Дата_народження", "d")]), text="Студенти групи")
    t2 = ttk.Notebook(nb)
    nb.add(t2, text="Перегляд таблиць")
    ren = []
    cb = lambda: ren and ren[0].load(ren[0].cur)
    t2.add(P(t2, db, "Касети", "Код_касети", [("Код_касети", "i"), ("Назва_касети", "t"), ("Тип_касети", "t"),
                                              ("Ціна", "f"), ("Інф_про_касету", "m")], cb), text="Касети")
    t2.add(P(t2, db, "Клієнт", "Код_клієнта", [("Код_клієнта", "i"), ("ПІБ", "t"), ("Інф_про_клієнта", "m")], cb), text="Клієнт")
    ren.append(P(t2, db, "Пункт_прокату", "Код_опер", [("Код_опер", "a"), ("Код_касети", "l"), ("Дата_видачі", "d"),
                                                      ("Дата_прийому", "d"), ("Код_клієнта", "l"), ("Кіл_копій", "i"),
                                                      ("Дата_повернення", "d"), ("Відмітка_повернення", "b")]))
    t2.add(ren[0], text="Пункт прокату")
    r.mainloop()


main()
