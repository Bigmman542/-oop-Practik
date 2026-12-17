import math
import tkinter as tk
from functools import total_ordering
from tkinter import messagebox, ttk
from typing import Generic, Protocol, TypeVar


# Завдання 1
class University:
    def __init__(self, name: str, city: str, founded: int):
        self.name = name
        self.city = city
        self.founded = founded

    def info(self) -> str:
        return (f"Університет «{self.name}», м. {self.city}, "
                f"рік заснування: {self.founded}")


class Faculty(University):
    def __init__(self, name: str, city: str, founded: int,
                 faculty_name: str, dean: str):
        super().__init__(name, city, founded)
        self.faculty_name = faculty_name
        self.dean = dean

    def info(self) -> str:
        return (super().info() + f"\n    Факультет: {self.faculty_name}, "
                                 f"декан: {self.dean}")


class Department(Faculty):
    def __init__(self, name: str, city: str, founded: int,
                 faculty_name: str, dean: str,
                 department_name: str, head: str, staff_count: int):
        super().__init__(name, city, founded, faculty_name, dean)
        self.department_name = department_name
        self.head = head
        self.staff_count = staff_count

    def info(self) -> str:
        return (super().info() + f"\n        Кафедра: {self.department_name}, "
                                 f"завідувач: {self.head}, "
                                 f"викладачів: {self.staff_count}")


def describe_all(items) -> str:
    lines = []
    for i, obj in enumerate(items, 1):
        lines.append(f"{i}. [{type(obj).__name__}] {obj.info()}")
    return "\n".join(lines)


def sample_university_array():
    return [
        University("КПІ ім. Ігоря Сікорського", "Київ", 1898),
        Faculty("КПІ ім. Ігоря Сікорського", "Київ", 1898,
                "Факультет інформатики та обчислювальної техніки",
                "Широчин В. П."),
        Department("КПІ ім. Ігоря Сікорського", "Київ", 1898,
                   "Факультет інформатики та обчислювальної техніки",
                   "Широчин В. П.",
                   "Обчислювальна техніка", "Жабін В. І.", 35),
    ]


# Завдання 2
class RevolutionBody:
    def name(self) -> str:
        return "Фігура обертання"

    def volume(self) -> float:
        raise NotImplementedError

    def surface_area(self) -> float:
        raise NotImplementedError

    def info(self) -> str:
        return (f"{self.name()}: V = {self.volume():.3f}, "
                f"S повна = {self.surface_area():.3f}")


class Cone(RevolutionBody):
    def __init__(self, r: float, h: float):
        if r <= 0 or h <= 0:
            raise ValueError("Радіус і висота мають бути додатними")
        self.r = r
        self.h = h

    def name(self) -> str:
        return "Конус"

    def slant(self) -> float:
        return math.hypot(self.r, self.h)

    def lateral_area(self) -> float:
        return math.pi * self.r * self.slant()

    def volume(self) -> float:
        return math.pi * self.r ** 2 * self.h / 3

    def surface_area(self) -> float:
        return math.pi * self.r * (self.r + self.slant())

    def info(self) -> str:
        return (f"Конус (r={self.r:g}, h={self.h:g}): "
                f"твірна l = {self.slant():.3f}, "
                f"S бічна = {self.lateral_area():.3f}, "
                f"S повна = {self.surface_area():.3f}, "
                f"V = {self.volume():.3f}")


class Cylinder(RevolutionBody):
    def __init__(self, r: float, h: float):
        if r <= 0 or h <= 0:
            raise ValueError("Радіус і висота мають бути додатними")
        self.r = r
        self.h = h

    def name(self) -> str:
        return "Циліндр"

    def volume(self) -> float:
        return math.pi * self.r ** 2 * self.h

    def surface_area(self) -> float:
        return 2 * math.pi * self.r * (self.r + self.h)

    def info(self) -> str:
        return (f"Циліндр (r={self.r:g}, h={self.h:g}): "
                f"S повна = {self.surface_area():.3f}, V = {self.volume():.3f}")


class Sphere(RevolutionBody):
    def __init__(self, r: float):
        if r <= 0:
            raise ValueError("Радіус має бути додатним")
        self.r = r

    def name(self) -> str:
        return "Куля"

    def volume(self) -> float:
        return 4 / 3 * math.pi * self.r ** 3

    def surface_area(self) -> float:
        return 4 * math.pi * self.r ** 2

    def info(self) -> str:
        return (f"Куля (r={self.r:g}): "
                f"S = {self.surface_area():.3f}, V = {self.volume():.3f}")


def describe_bodies(items) -> str:
    return "\n".join(f"{i}. {b.info()}" for i, b in enumerate(items, 1))


def sample_bodies_array():
    return [Cone(3, 4), Cylinder(2, 5), Sphere(3), Cone(1.5, 2.5)]


# Завдання 3
class SupportsLessThan(Protocol):
    def __lt__(self, other, /) -> bool: ...


T = TypeVar("T", bound=SupportsLessThan)


def find_in_range(arr: list[T], low: T, high: T) -> list[T]:
    if high < low:
        low, high = high, low
    return [x for x in arr if not (x < low) and not (high < x)]


@total_ordering
class Student:
    def __init__(self, name: str, score: int):
        self.name = name
        self.score = score

    def __eq__(self, other):
        return self.score == other.score

    def __lt__(self, other):
        return self.score < other.score

    def __repr__(self):
        return f"{self.name}({self.score})"


def parse_student(s: str) -> Student:
    if ":" in s:
        name, score = s.rsplit(":", 1)
        return Student(name.strip(), int(score))
    return Student(s, int(s))


TYPE_PARSERS = {
    "int": int,
    "float": lambda s: float(s.replace(",", ".")),
    "str": str,
    "Student": parse_student,
}


def parse_list(text: str, type_name: str):
    parser = TYPE_PARSERS[type_name]
    return [parser(p.strip()) for p in text.split(";") if p.strip()]


# Завдання 4
A = TypeVar("A", int, float)
B = TypeVar("B", int, float)


class Pair(Generic[A, B]):
    def __init__(self, first: A, second: B):
        self.first = first
        self.second = second

    def swap(self) -> "Pair[B, A]":
        return Pair(self.second, self.first)

    def total(self) -> float:
        return self.first + self.second

    def maximum(self):
        return max(self.first, self.second)

    def __str__(self) -> str:
        return (f"Pair<{type(self.first).__name__}, "
                f"{type(self.second).__name__}>"
                f"({self.first}, {self.second})")

    __repr__ = __str__


def parse_number(text: str, type_name: str):
    text = text.strip().replace(",", ".")
    return int(text) if type_name == "int" else float(text)


# Інтерфейс
class OutputTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.controls = ttk.Frame(self)
        self.controls.pack(fill="x")
        self.out = tk.Text(self, height=14, wrap="word", font=("DejaVu Sans Mono", 10))
        self.out.pack(fill="both", expand=True, pady=(8, 0))

    def show(self, text: str):
        self.out.config(state="normal")
        self.out.delete("1.0", "end")
        self.out.insert("1.0", text)
        self.out.config(state="disabled")

    def append(self, text: str):
        self.out.config(state="normal")
        self.out.insert("end", text)
        self.out.config(state="disabled")


class Task1Tab(OutputTab):
    def __init__(self, master):
        super().__init__(master)
        self.items = []
        c = self.controls
        self.vars = {k: tk.StringVar() for k in
                     ("uni", "city", "year", "fac", "dean", "dep", "head", "staff")}
        labels = [("Університет", "uni"), ("Місто", "city"), ("Рік", "year"),
                  ("Факультет", "fac"), ("Декан", "dean"), ("Кафедра", "dep"),
                  ("Завідувач", "head"), ("Викладачів", "staff")]
        for i, (txt, key) in enumerate(labels):
            ttk.Label(c, text=txt).grid(row=i // 4 * 2, column=i % 4, sticky="w", padx=3)
            ttk.Entry(c, textvariable=self.vars[key], width=22).grid(
                row=i // 4 * 2 + 1, column=i % 4, padx=3, pady=(0, 4))
        self.kind = tk.StringVar(value="Кафедра")
        ttk.Label(c, text="Тип об'єкта").grid(row=4, column=0, sticky="w", padx=3)
        ttk.Combobox(c, textvariable=self.kind, state="readonly", width=20,
                     values=["Університет", "Факультет", "Кафедра"]).grid(
            row=5, column=0, padx=3)
        ttk.Button(c, text="Додати у масив", command=self.add).grid(row=5, column=1, padx=3)
        ttk.Button(c, text="Приклад", command=self.example).grid(row=5, column=2, padx=3)
        ttk.Button(c, text="Очистити", command=self.clear).grid(row=5, column=3, padx=3)
        self.show("Додайте об'єкти вручну або натисніть «Приклад».")

    def add(self):
        v = {k: x.get().strip() for k, x in self.vars.items()}
        try:
            year = int(v["year"])
            kind = self.kind.get()
            if not v["uni"] or not v["city"]:
                raise ValueError("Заповніть назву університету та місто")
            if kind == "Університет":
                obj = University(v["uni"], v["city"], year)
            elif kind == "Факультет":
                obj = Faculty(v["uni"], v["city"], year, v["fac"], v["dean"])
            else:
                obj = Department(v["uni"], v["city"], year, v["fac"], v["dean"],
                                 v["dep"], v["head"], int(v["staff"]))
        except ValueError as e:
            messagebox.showerror("Помилка введення", str(e) if "Заповніть" in str(e)
                                 else "Рік і кількість викладачів — цілі числа")
            return
        self.items.append(obj)
        self.refresh()

    def example(self):
        self.items = sample_university_array()
        self.refresh()

    def clear(self):
        self.items = []
        self.show("Масив порожній.")

    def refresh(self):
        self.show("Масив об'єктів (різні типи):\n\n" + describe_all(self.items))


class Task2Tab(OutputTab):
    def __init__(self, master):
        super().__init__(master)
        self.items = []
        c = self.controls
        self.kind = tk.StringVar(value="Конус")
        self.r = tk.StringVar()
        self.h = tk.StringVar()
        ttk.Label(c, text="Фігура").grid(row=0, column=0, sticky="w", padx=3)
        ttk.Label(c, text="Радіус r").grid(row=0, column=1, sticky="w", padx=3)
        ttk.Label(c, text="Висота h").grid(row=0, column=2, sticky="w", padx=3)
        ttk.Combobox(c, textvariable=self.kind, state="readonly", width=12,
                     values=["Конус", "Циліндр", "Куля"]).grid(row=1, column=0, padx=3)
        ttk.Entry(c, textvariable=self.r, width=10).grid(row=1, column=1, padx=3)
        ttk.Entry(c, textvariable=self.h, width=10).grid(row=1, column=2, padx=3)
        ttk.Button(c, text="Додати у масив", command=self.add).grid(row=1, column=3, padx=3)
        ttk.Button(c, text="Приклад", command=self.example).grid(row=1, column=4, padx=3)
        ttk.Button(c, text="Очистити", command=self.clear).grid(row=1, column=5, padx=3)
        self.show("Додайте фігури вручну або натисніть «Приклад».\n"
                  "(Для кулі висота не потрібна.)")

    def add(self):
        try:
            r = float(self.r.get().replace(",", "."))
            kind = self.kind.get()
            if kind == "Куля":
                obj = Sphere(r)
            else:
                h = float(self.h.get().replace(",", "."))
                obj = Cone(r, h) if kind == "Конус" else Cylinder(r, h)
        except ValueError as e:
            msg = str(e) if "додатн" in str(e) else "Введіть числа (r і h)"
            messagebox.showerror("Помилка введення", msg)
            return
        self.items.append(obj)
        self.refresh()

    def example(self):
        self.items = sample_bodies_array()
        self.refresh()

    def clear(self):
        self.items = []
        self.show("Масив порожній.")

    def refresh(self):
        self.show("Масив фігур обертання (різні типи):\n\n" + describe_bodies(self.items))


class Task3Tab(OutputTab):
    EXAMPLES = {
        "int": ("5; 12; -3; 27; 8; 15; 40; 0", "5", "15"),
        "float": ("1.5; 2.75; 0.3; 4.1; 3.14; 9.9", "1", "4"),
        "str": ("apple; banana; cherry; date; fig; grape", "b", "e"),
        "Student": ("Іван:85; Олена:92; Петро:60; Марія:74; Дмитро:55", "60", "90"),
    }

    def __init__(self, master):
        super().__init__(master)
        c = self.controls
        self.type = tk.StringVar(value="int")
        self.data = tk.StringVar()
        self.low = tk.StringVar()
        self.high = tk.StringVar()
        ttk.Label(c, text="Тип").grid(row=0, column=0, sticky="w", padx=3)
        ttk.Label(c, text="Масив (елементи через « ; »; для Student — ім'я:бал)").grid(
            row=0, column=1, sticky="w", padx=3)
        ttk.Label(c, text="Від").grid(row=0, column=2, sticky="w", padx=3)
        ttk.Label(c, text="До").grid(row=0, column=3, sticky="w", padx=3)
        cb = ttk.Combobox(c, textvariable=self.type, state="readonly", width=9,
                          values=list(TYPE_PARSERS))
        cb.grid(row=1, column=0, padx=3)
        cb.bind("<<ComboboxSelected>>", lambda e: self.example())
        ttk.Entry(c, textvariable=self.data, width=50).grid(row=1, column=1, padx=3)
        ttk.Entry(c, textvariable=self.low, width=8).grid(row=1, column=2, padx=3)
        ttk.Entry(c, textvariable=self.high, width=8).grid(row=1, column=3, padx=3)
        ttk.Button(c, text="Знайти", command=self.run).grid(row=1, column=4, padx=3)
        ttk.Button(c, text="Приклад", command=self.example).grid(row=1, column=5, padx=3)
        self.example()
        self.show("Оберіть тип, введіть масив і межі діапазону, натисніть «Знайти».")

    def example(self):
        d, lo, hi = self.EXAMPLES[self.type.get()]
        self.data.set(d)
        self.low.set(lo)
        self.high.set(hi)

    def run(self):
        t = self.type.get()
        try:
            arr = parse_list(self.data.get(), t)
            parser = TYPE_PARSERS[t]
            lo = parser(self.low.get().strip())
            hi = parser(self.high.get().strip())
        except (ValueError, IndexError):
            messagebox.showerror("Помилка введення",
                                 f"Не вдалося розпізнати дані як тип {t}")
            return
        found = find_in_range(arr, lo, hi)
        self.show(f"Тип елементів: {t}\n"
                  f"Масив:   {arr}\n"
                  f"Діапазон: [{lo!r} ; {hi!r}]\n\n"
                  f"Знайдено {len(found)} елем.: {found}")


class Task4Tab(OutputTab):
    def __init__(self, master):
        super().__init__(master)
        self.pairs = []
        c = self.controls
        self.v1, self.v2 = tk.StringVar(), tk.StringVar()
        self.t1, self.t2 = tk.StringVar(value="int"), tk.StringVar(value="float")
        ttk.Label(c, text="Перше значення").grid(row=0, column=0, sticky="w", padx=3)
        ttk.Label(c, text="Тип").grid(row=0, column=1, sticky="w", padx=3)
        ttk.Label(c, text="Друге значення").grid(row=0, column=2, sticky="w", padx=3)
        ttk.Label(c, text="Тип").grid(row=0, column=3, sticky="w", padx=3)
        ttk.Entry(c, textvariable=self.v1, width=12).grid(row=1, column=0, padx=3)
        ttk.Combobox(c, textvariable=self.t1, state="readonly", width=7,
                     values=["int", "float"]).grid(row=1, column=1, padx=3)
        ttk.Entry(c, textvariable=self.v2, width=12).grid(row=1, column=2, padx=3)
        ttk.Combobox(c, textvariable=self.t2, state="readonly", width=7,
                     values=["int", "float"]).grid(row=1, column=3, padx=3)
        ttk.Button(c, text="Створити пару", command=self.add).grid(row=1, column=4, padx=3)
        ttk.Button(c, text="Приклад", command=self.example).grid(row=1, column=5, padx=3)
        ttk.Button(c, text="Очистити", command=self.clear).grid(row=1, column=6, padx=3)
        self.show("Створіть пару чисел різних типів або натисніть «Приклад».")

    def add(self):
        try:
            p = Pair(parse_number(self.v1.get(), self.t1.get()),
                     parse_number(self.v2.get(), self.t2.get()))
        except ValueError:
            messagebox.showerror("Помилка введення", "Введіть коректні числа")
            return
        self.pairs.append(p)
        self.refresh()

    def example(self):
        self.pairs = [Pair(3, 4.5), Pair(2.5, 7), Pair(10, 20), Pair(1.5, 2.5)]
        self.refresh()

    def clear(self):
        self.pairs = []
        self.show("Список пар порожній.")

    def refresh(self):
        lines = []
        for i, p in enumerate(self.pairs, 1):
            lines.append(f"{i}. {p}\n"
                         f"   swap()    -> {p.swap()}\n"
                         f"   total()   -> {p.total():g}\n"
                         f"   maximum() -> {p.maximum()}")
        self.show("\n".join(lines))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ККР з ООП — частина 3")
        self.geometry("960x560")
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=6, pady=6)
        nb.add(Task1Tab(nb), text="1. Університет")
        nb.add(Task2Tab(nb), text="2. Фігури обертання")
        nb.add(Task3Tab(nb), text="3. Пошук у діапазоні")
        nb.add(Task4Tab(nb), text="4. Клас-пара")
        self.nb = nb


if __name__ == "__main__":
    App().mainloop()
