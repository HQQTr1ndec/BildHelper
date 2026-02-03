
import csv
from loguru import logger
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText

# Классы Room и Apartment почти без изменений
class Room:
    def __init__(self, name, length, width, height):
        self.name = name
        self.length = float(length)
        self.width = float(width)
        self.height = float(height)

    def calculate_wall_area(self):
        logger.success("Площадь стен посчитана")
        return 2 * (self.length + self.width) * self.height

    def calculate_ceiling_area(self):
        logger.success("Площадь потолка посчитана")
        return self.length * self.width

    def calculate_floor_area(self):
        logger.success("Площадь пола посчитана")
        return self.length * self.width


class Apartment:
    def __init__(self):
        self.rooms = []
        self.total_wall_area = 0.0
        self.total_ceiling_area = 0.0
        self.total_floor_area = 0.0

    def add_room(self, room: Room):
        self.rooms.append(room)
        # обновление сумм
        self.total_wall_area += room.calculate_wall_area()
        self.total_ceiling_area += room.calculate_ceiling_area()
        self.total_floor_area += room.calculate_floor_area()
        logger.success("Комната добавлена")

    def calculate_total_cost(self, wall_cost, ceiling_cost, floor_cost):
        total_cost = (self.total_wall_area * wall_cost +
                      self.total_ceiling_area * ceiling_cost +
                      self.total_floor_area * floor_cost)
        logger.success(f"Результат посчитан total_cost = {total_cost}")
        return total_cost


# GUI-приложение
class AppGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        logger.remove()
        logger.add("app_gui.log")
        self.title("Калькулятор ремонта (GUI)")
        self.geometry("820x560")
        self.resizable(False, False)

        self.apartment = Apartment()

        # Левый фрейм: ввод комнаты
        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="nsew")

        ttk.Label(left, text="Название комнаты:").grid(row=0, column=0, sticky="w")
        self.entry_name = ttk.Entry(left, width=25)
        self.entry_name.grid(row=1, column=0, pady=2)

        ttk.Label(left, text="Длина (м):").grid(row=2, column=0, sticky="w")
        self.entry_length = ttk.Entry(left, width=25)
        self.entry_length.grid(row=3, column=0, pady=2)

        ttk.Label(left, text="Ширина (м):").grid(row=4, column=0, sticky="w")
        self.entry_width = ttk.Entry(left, width=25)
        self.entry_width.grid(row=5, column=0, pady=2)

        ttk.Label(left, text="Высота (м):").grid(row=6, column=0, sticky="w")
        self.entry_height = ttk.Entry(left, width=25)
        self.entry_height.grid(row=7, column=0, pady=2)

        btn_add = ttk.Button(left, text="Добавить комнату", command=self.add_room)
        btn_add.grid(row=8, column=0, pady=8, sticky="ew")

        # Средний фрейм: список комнат и суммарные площади
        middle = ttk.Frame(self, padding=10)
        middle.grid(row=0, column=1, sticky="nsew")

        ttk.Label(middle, text="Комнаты:").grid(row=0, column=0, sticky="w")
        self.rooms_tree = ttk.Treeview(middle, columns=("walls", "ceiling", "floor"), show="headings", height=10)
        self.rooms_tree.heading("walls", text="Площадь стен (м²)")
        self.rooms_tree.heading("ceiling", text="Площадь потолка (м²)")
        self.rooms_tree.heading("floor", text="Площадь пола (м²)")
        self.rooms_tree.column("walls", width=120, anchor="center")
        self.rooms_tree.column("ceiling", width=120, anchor="center")
        self.rooms_tree.column("floor", width=120, anchor="center")
        self.rooms_tree.grid(row=1, column=0, pady=4)

        totals_frame = ttk.Frame(middle)
        totals_frame.grid(row=2, column=0, pady=8, sticky="ew")
        ttk.Label(totals_frame, text="Итого площадь стен:").grid(row=0, column=0, sticky="w")
        self.lbl_total_walls = ttk.Label(totals_frame, text="0.00")
        self.lbl_total_walls.grid(row=0, column=1, sticky="w", padx=6)

        ttk.Label(totals_frame, text="Итого потолок:").grid(row=1, column=0, sticky="w")
        self.lbl_total_ceiling = ttk.Label(totals_frame, text="0.00")
        self.lbl_total_ceiling.grid(row=1, column=1, sticky="w", padx=6)

        ttk.Label(totals_frame, text="Итого пол:").grid(row=2, column=0, sticky="w")
        self.lbl_total_floor = ttk.Label(totals_frame, text="0.00")
        self.lbl_total_floor.grid(row=2, column=1, sticky="w", padx=6)

        # Правый фрейм: ввод цен, расчёт, csv, лог
        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=2, sticky="nsew")

        ttk.Label(right, text="Стоимость обоев (₽/м²):").grid(row=0, column=0, sticky="w")
        self.entry_wall_cost = ttk.Entry(right, width=18)
        self.entry_wall_cost.grid(row=1, column=0, pady=2)

        ttk.Label(right, text="Стоимость потолка (₽/м²):").grid(row=2, column=0, sticky="w")
        self.entry_ceiling_cost = ttk.Entry(right, width=18)
        self.entry_ceiling_cost.grid(row=3, column=0, pady=2)

        ttk.Label(right, text="Стоимость пола (₽/м²):").grid(row=4, column=0, sticky="w")
        self.entry_floor_cost = ttk.Entry(right, width=18)
        self.entry_floor_cost.grid(row=5, column=0, pady=2)

        btn_calc = ttk.Button(right, text="Рассчитать стоимость", command=self.calculate_cost)
        btn_calc.grid(row=6, column=0, pady=8, sticky="ew")

        btn_save = ttk.Button(right, text="Сохранить в CSV", command=self.save_csv)
        btn_save.grid(row=7, column=0, pady=4, sticky="ew")

        ttk.Label(right, text="Итоговая стоимость:").grid(row=8, column=0, sticky="w", pady=(8,0))
        self.lbl_total_cost = ttk.Label(right, text="0.00 ₽", font=("TkDefaultFont", 11, "bold"))
        self.lbl_total_cost.grid(row=9, column=0, sticky="w")

        ttk.Label(right, text="Логи:").grid(row=10, column=0, sticky="w", pady=(10,0))
        self.log_widget = ScrolledText(right, width=40, height=10, state="disabled")
        self.log_widget.grid(row=11, column=0, pady=4)

        # Перенаправим вывод loguru в textbox
        logger.add(self._log_to_text_widget, level="DEBUG")

    # callback для loguru: пишет в ScrolledText
    def _log_to_text_widget(self, message):
        record = message.record["message"]
        self.log_widget.configure(state="normal")
        self.log_widget.insert(tk.END, record + "\n")
        self.log_widget.configure(state="disabled")
        self.log_widget.yview(tk.END)

    def add_room(self):
        name = self.entry_name.get().strip()
        try:
            length = float(self.entry_length.get())
            width = float(self.entry_width.get())
            height = float(self.entry_height.get())
        except ValueError:
            logger.error("Неверный формат данных при вводе размеров комнаты.")
            messagebox.showerror("Ошибка", "Введите числовые значения для длины, ширины и высоты.")
            return

        if not name:
            messagebox.showerror("Ошибка", "Введите название комнаты.")
            return

        room = Room(name, length, width, height)
        self.apartment.add_room(room)

        # Добавляем в дерево
        walls = round(room.calculate_wall_area(), 2)
        ceiling = round(room.calculate_ceiling_area(), 2)
        floor = round(room.calculate_floor_area(), 2)
        self.rooms_tree.insert("", tk.END, values=(name, walls, ceiling, floor) if False else (walls, ceiling, floor), text=name)

        # обновление меток с суммами
        self.lbl_total_walls.config(text=f"{round(self.apartment.total_wall_area, 2)}")
        self.lbl_total_ceiling.config(text=f"{round(self.apartment.total_ceiling_area, 2)}")
        self.lbl_total_floor.config(text=f"{round(self.apartment.total_floor_area, 2)}")

        # очистить поля ввода комнаты
        self.entry_name.delete(0, tk.END)
        self.entry_length.delete(0, tk.END)
        self.entry_width.delete(0, tk.END)
        self.entry_height.delete(0, tk.END)

    def calculate_cost(self):
        try:
            wall_cost = float(self.entry_wall_cost.get())
            ceiling_cost = float(self.entry_ceiling_cost.get())
            floor_cost = float(self.entry_floor_cost.get())
        except ValueError:
            logger.error("Неверный формат стоимости.")
            messagebox.showerror("Ошибка", "Введите числовые значения для стоимостей.")
            return

        total_cost = self.apartment.calculate_total_cost(wall_cost, ceiling_cost, floor_cost)
        self.lbl_total_cost.config(text=f"{round(total_cost, 2)} ₽")
        messagebox.showinfo("Готово", f"Общая стоимость: {round(total_cost, 2)} ₽")

    def save_csv(self):
        if not self.apartment.rooms:
            messagebox.showwarning("Внимание", "Нет добавленных комнат для сохранения.")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="results.csv")
        if not file_path:
            return

        try:
            with open(file_path, mode='w', newline='', encoding='utf-8') as file:
                logger.info("Открыт файл для записи CSV")
                writer = csv.writer(file, delimiter=';')
                writer.writerow(["Комната", "Площадь стен", "Площадь потолка", "Площадь пола"])
                for room in self.apartment.rooms:
                    writer.writerow([
                        room.name,
                        round(room.calculate_wall_area(), 2),
                        round(room.calculate_ceiling_area(), 2),
                        round(room.calculate_floor_area(), 2)
                    ])
                writer.writerow(["Итого", round(self.apartment.total_wall_area, 2),
                                 round(self.apartment.total_ceiling_area, 2),
                                 round(self.apartment.total_floor_area, 2)])
                # если стоимости введены, добавляем строки со стоимостью
                try:
                    wall_cost = float(self.entry_wall_cost.get())
                    ceiling_cost = float(self.entry_ceiling_cost.get())
                    floor_cost = float(self.entry_floor_cost.get())
                    writer.writerow(["Стоимость работ",
                                     round(wall_cost * self.apartment.total_wall_area, 2),
                                     round(ceiling_cost * self.apartment.total_ceiling_area, 2),
                                     round(floor_cost * self.apartment.total_floor_area, 2)])
                    total_cost = self.apartment.calculate_total_cost(wall_cost, ceiling_cost, floor_cost)
                    writer.writerow(["Общая стоимость работ", round(total_cost, 2)])
                except Exception:
                    # просто пропустим, если стоимости не указаны
                    pass
            logger.success(f"Результаты сохранены в {file_path}")
            messagebox.showinfo("Сохранено", f"CSV сохранён: {file_path}")
        except Exception as e:
            logger.error(f"Ошибка при сохранении CSV: {e}")
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")


if __name__ == "__main__":
    app = AppGUI()
    app.mainloop()
