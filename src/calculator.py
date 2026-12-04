from typing import List
from models import RecommendationLevel, SleepCycleResult, SleepSettings, TimeValue


class SleepCalculator:
    def __init__(self, settings: SleepSettings):
        self._settings = settings

    def calculate_wake_up_times(self, start_time: TimeValue) -> List[SleepCycleResult]:
        results: List[SleepCycleResult] = []
        fall_asleep = self._settings.get_fall_asleep_minutes()
        cycle_len = self._settings.get_cycle_duration_minutes()

        for cycles in range(1, 7):
            sleep_minutes = cycle_len * cycles
            wake_time = start_time.add_minutes(fall_asleep + sleep_minutes)
            results.append(
                SleepCycleResult(
                    target_time=wake_time,
                    cycles_count=cycles,
                    total_sleep_minutes=sleep_minutes,
                    level=self._evaluate_level(cycles),
                )
            )
        return results

    def calculate_bed_times(self, wake_time: TimeValue) -> List[SleepCycleResult]:
        results: List[SleepCycleResult] = []
        fall_asleep = self._settings.get_fall_asleep_minutes()
        cycle_len = self._settings.get_cycle_duration_minutes()

        for cycles in range(1, 7):
            sleep_minutes = cycle_len * cycles
            bed_time = wake_time.subtract_minutes(fall_asleep + sleep_minutes)
            results.append(
                SleepCycleResult(
                    target_time=bed_time,
                    cycles_count=cycles,
                    total_sleep_minutes=sleep_minutes,
                    level=self._evaluate_level(cycles),
                )
            )
        return results

    @staticmethod
    def _evaluate_level(cycles: int) -> RecommendationLevel:
        if cycles >= 5:
            return RecommendationLevel.OPTIMAL
        if cycles == 4:
            return RecommendationLevel.MODERATE
        return RecommendationLevel.INSUFFICIENT
