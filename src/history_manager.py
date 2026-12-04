import csv
from typing import List
from models import HistoryRecord


class HistoryManager:
    def __init__(self, max_records: int = 100):
        self._records: List[HistoryRecord] = []
        self._max_records = max_records

    def add_record(self, record: HistoryRecord) -> None:
        self._records.insert(0, record)
        if len(self._records) > self._max_records:
            self._records = self._records[: self._max_records]

    def get_records(self) -> List[HistoryRecord]:
        return list(self._records)

    def export_to_file(self, file_path: str, file_format: str = "txt") -> bool:
        try:
            if file_format.lower() == "csv":
                with open(file_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Дата запиту", "Режим", "Вхідний час", "Цикли", "Рекомендований час", "Тривалість (хв)", "Оцінка"])
                    for rec in self._records:
                        for res in rec.results:
                            writer.writerow([
                                rec.timestamp,
                                rec.mode.value,
                                str(rec.input_time),
                                res.cycles_count,
                                str(res.target_time),
                                res.total_sleep_minutes,
                                res.level.value,
                            ])
            else:
                with open(file_path, "w", encoding="utf-8") as f:
                    for rec in self._records:
                        f.write(f"[{rec.timestamp}] {rec.mode.value} | Вхідний час: {rec.input_time}\n")
                        for res in rec.results:
                            hours = res.total_sleep_minutes / 60
                            f.write(f"  - {res.target_time} ({res.cycles_count} циклів, {hours:.1f} год) — {res.level.value}\n")
                        f.write("\n")
            return True
        except OSError:
            return False
