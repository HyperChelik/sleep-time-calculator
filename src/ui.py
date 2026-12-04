from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import List

from calculator import SleepCalculator
from history_manager import HistoryManager
from models import CalculationMode, HistoryRecord, RecommendationLevel, SleepCycleResult, SleepSettings, TimeValue


class UI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sleep Time Calculator")
        self.root.geometry("620x520")
        self.root.configure(bg="#1e1e2e")

        self.settings = SleepSettings()
        self.calculator = SleepCalculator(self.settings)
        self.history_manager = HistoryManager()

        self._build_interface()

    def _build_interface(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2a2a3c", foreground="#ffffff", fieldbackground="#2a2a3c", rowheight=28)
        style.configure("Treeview.Heading", background="#313244", foreground="#cdd6f4", font=("Segoe UI", 10, "bold"))

        header = tk.Label(self.root, text="Калькулятор фаз сну (Sleep Time Calculator)", bg="#1e1e2e", fg="#cdd6f4", font=("Segoe UI", 14, "bold"))
        header.pack(pady=10)

        input_frame = tk.Frame(self.root, bg="#1e1e2e")
        input_frame.pack(pady=5)

        tk.Label(input_frame, text="Час (ГГ:ХХ):", bg="#1e1e2e", fg="#cdd6f4", font=("Segoe UI", 10)).grid(row=0, column=0, padx=5)
        self.time_entry = tk.Entry(input_frame, width=10, font=("Segoe UI", 11), justify="center")
        self.time_entry.insert(0, "07:00")
        self.time_entry.grid(row=0, column=1, padx=5)

        tk.Label(input_frame, text="Час засинання (хв):", bg="#1e1e2e", fg="#cdd6f4", font=("Segoe UI", 10)).grid(row=0, column=2, padx=5)
        self.fall_asleep_entry = tk.Entry(input_frame, width=6, font=("Segoe UI", 11), justify="center")
        self.fall_asleep_entry.insert(0, str(self.settings.get_fall_asleep_minutes()))
        self.fall_asleep_entry.grid(row=0, column=3, padx=5)

        tk.Button(input_frame, text="Зберегти", command=self.on_save_settings_click, bg="#45475a", fg="#ffffff").grid(row=0, column=4, padx=5)

        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Зворотний відлік (коли лягти)", command=self.on_calculate_backward_click, bg="#89b4fa", fg="#11111b", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=6)
        tk.Button(btn_frame, text="Прямий відлік (від введеного)", command=lambda: self.on_calculate_forward_click(use_now=False), bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 10, "bold")).grid(row=0, column=1, padx=6)
        tk.Button(btn_frame, text="Лягаю зараз", command=lambda: self.on_calculate_forward_click(use_now=True), bg="#f9e2af", fg="#11111b", font=("Segoe UI", 10, "bold")).grid(row=0, column=2, padx=6)

        columns = ("time", "cycles", "duration", "level")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=8)
        self.tree.heading("time", text="Час")
        self.tree.heading("cycles", text="Цикли")
        self.tree.heading("duration", text="Тривалість сну")
        self.tree.heading("level", text="Рекомендація")
        self.tree.column("time", width=90, anchor="center")
        self.tree.column("cycles", width=80, anchor="center")
        self.tree.column("duration", width=130, anchor="center")
        self.tree.column("level", width=240, anchor="w")

        self.tree.tag_configure("optimal", foreground="#a6e3a1")
        self.tree.tag_configure("moderate", foreground="#f9e2af")
        self.tree.tag_configure("insufficient", foreground="#f38ba8")
        self.tree.pack(pady=10, padx=15, fill="both", expand=True)

        bottom_frame = tk.Frame(self.root, bg="#1e1e2e")
        bottom_frame.pack(pady=8)

        tk.Button(bottom_frame, text="Історія розрахунків", command=self.on_show_history_click, bg="#45475a", fg="#ffffff").grid(row=0, column=0, padx=8)
        tk.Button(bottom_frame, text="Експорт (.txt / .csv)", command=self.on_export_click, bg="#45475a", fg="#ffffff").grid(row=0, column=1, padx=8)

    def _parse_input_time(self) -> TimeValue:
        raw = self.time_entry.get().strip()
        parts = raw.split(":")
        if len(parts) != 2 or not (parts[0].isdigit() and parts[1].isdigit()):
            raise ValueError("Введіть час у форматі ГГ:ХХ (наприклад, 07:30)")
        return TimeValue(int(parts[0]), int(parts[1]))

    def on_save_settings_click(self) -> None:
        raw = self.fall_asleep_entry.get().strip()
        if not raw.isdigit() or not self.settings.set_fall_asleep_minutes(int(raw)):
            self._show_error("Час на засинання має бути цілим числом від 5 до 120 хвилин.")
            return
        messagebox.showinfo("Налаштування", f"Час на засинання збережено: {self.settings.get_fall_asleep_minutes()} хв.")

    def on_calculate_forward_click(self, use_now: bool = False) -> None:
        try:
            start_time = TimeValue.now() if use_now else self._parse_input_time()
            if use_now:
                self.time_entry.delete(0, tk.END)
                self.time_entry.insert(0, str(start_time))
            results = self.calculator.calculate_wake_up_times(start_time)
            self._save_and_display(CalculationMode.FORWARD, start_time, results)
        except ValueError as err:
            self._show_error(str(err))

    def on_calculate_backward_click(self) -> None:
        try:
            wake_time = self._parse_input_time()
            results = self.calculator.calculate_bed_times(wake_time)
            self._save_and_display(CalculationMode.BACKWARD, wake_time, results)
        except ValueError as err:
            self._show_error(str(err))

    def _save_and_display(self, mode: CalculationMode, input_time: TimeValue, results: List[SleepCycleResult]) -> None:
        record = HistoryRecord(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            mode=mode,
            input_time=input_time,
            results=results,
        )
        self.history_manager.add_record(record)
        self._display_results(results)

    def _display_results(self, results: List[SleepCycleResult]) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        for res in results:
            tag = "insufficient"
            if res.level == RecommendationLevel.OPTIMAL:
                tag = "optimal"
            elif res.level == RecommendationLevel.MODERATE:
                tag = "moderate"
            hours = res.total_sleep_minutes / 60
            self.tree.insert("", tk.END, values=(str(res.target_time), res.cycles_count, f"{hours:.1f} год", res.level.value), tags=(tag,))

    def on_show_history_click(self) -> None:
        records = self.history_manager.get_records()
        if not records:
            messagebox.showinfo("Історія", "Історія розрахунків поки що порожня.")
            return
        summary = "\n".join(f"[{r.timestamp}] {r.mode.value} — {r.input_time}" for r in records[:15])
        messagebox.showinfo("Останні розрахунки", summary)

    def on_export_click(self) -> None:
        if not self.history_manager.get_records():
            self._show_error("Немає даних для експорту. Спочатку виконайте розрахунок.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv")],
        )
        if not file_path:
            return
        fmt = "csv" if file_path.lower().endswith(".csv") else "txt"
        if self.history_manager.export_to_file(file_path, fmt):
            messagebox.showinfo("Експорт", f"Історію успішно збережено у файл:\n{file_path}")
        else:
            self._show_error("Не вдалося зберегти файл.")

    @staticmethod
    def _show_error(message: str) -> None:
        messagebox.showerror("Помилка", message)
