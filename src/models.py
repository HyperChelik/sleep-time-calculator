from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List


class CalculationMode(Enum):
    FORWARD = "Прямий відлік (пробудження)"
    BACKWARD = "Зворотний відлік (засинання)"


class RecommendationLevel(Enum):
    INSUFFICIENT = "Недостатньо (1–3 цикли)"
    MODERATE = "Задовільно (4 цикли)"
    OPTIMAL = "Оптимально (5–6 циклів)"


class TimeValue:
    def __init__(self, hours: int, minutes: int):
        if not self.is_valid(hours, minutes):
            raise ValueError("Некоректний формат часу (очікується 00:00–23:59)")
        self.hours = hours
        self.minutes = minutes

    @staticmethod
    def is_valid(hours: int, minutes: int) -> bool:
        return isinstance(hours, int) and isinstance(minutes, int) and 0 <= hours <= 23 and 0 <= minutes <= 59

    @staticmethod
    def now() -> "TimeValue":
        current = datetime.now()
        return TimeValue(current.hour, current.minute)

    def add_minutes(self, delta: int) -> "TimeValue":
        total = (self.hours * 60 + self.minutes + delta) % (24 * 60)
        return TimeValue(total // 60, total % 60)

    def subtract_minutes(self, delta: int) -> "TimeValue":
        total = (self.hours * 60 + self.minutes - delta) # % (24 * 60) //////////////////////////////////
        return TimeValue(total // 60, total % 60)

    def __str__(self) -> str:
        return f"{self.hours:02d}:{self.minutes:02d}"


class SleepSettings:
    def __init__(self, fall_asleep_minutes: int = 15, cycle_duration_minutes: int = 90, language: str = "uk"):
        self._fall_asleep_minutes = fall_asleep_minutes
        self._cycle_duration_minutes = cycle_duration_minutes
        self.language = language

    def set_fall_asleep_minutes(self, minutes: int) -> bool:
        if 5 <= minutes <= 120:
            self._fall_asleep_minutes = minutes
            return True
        return False

    def get_fall_asleep_minutes(self) -> int:
        return self._fall_asleep_minutes

    def get_cycle_duration_minutes(self) -> int:
        return self._cycle_duration_minutes


@dataclass
class SleepCycleResult:
    target_time: TimeValue
    cycles_count: int
    total_sleep_minutes: int
    level: RecommendationLevel


@dataclass
class HistoryRecord:
    timestamp: str
    mode: CalculationMode
    input_time: TimeValue
    results: List[SleepCycleResult] = field(default_factory=list)
