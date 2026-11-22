from abc import ABC, abstractmethod
from typing import List
from models import Process, ScheduleResult


class Scheduler(ABC):
    """Abstract base class that every scheduling algorithm inherits from."""

    @abstractmethod
    def schedule(self, processes: List[Process]) -> ScheduleResult:
        """Run the scheduling algorithm and return a ScheduleResult."""
        pass

    # ── Shared metric helpers

    def _compute_metrics(self, processes: List[Process]) -> None:
        """Compute WT and TAT for every process once completion_time is set."""
        for p in processes:
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time

    def _avg_wt(self, processes: List[Process]) -> float:
        if not processes:
            return 0.0
        return sum(p.waiting_time for p in processes) / len(processes)

    def _avg_tat(self, processes: List[Process]) -> float:
        if not processes:
            return 0.0
        return sum(p.turnaround_time for p in processes) / len(processes)

    def _cpu_util(self, processes: List[Process], total_time: int) -> float:
        if total_time == 0:
            return 0.0
        busy = sum(p.burst_time for p in processes)
        return (busy / total_time) * 100.0
