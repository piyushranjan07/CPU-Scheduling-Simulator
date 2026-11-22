from dataclasses import dataclass, field
from typing import List


@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 0

    # Computed fields (set after scheduling)
    waiting_time: int = 0
    turnaround_time: int = 0
    completion_time: int = 0
    remaining_time: int = field(init=False)

    def __post_init__(self):
        self.remaining_time = self.burst_time

    def copy(self) -> "Process":
        """Return a fresh copy with remaining_time reset."""
        return Process(
            pid=self.pid,
            arrival_time=self.arrival_time,
            burst_time=self.burst_time,
            priority=self.priority,
        )

    def __repr__(self):
        return self.pid


@dataclass
class GanttEntry:
    pid: str
    start: int
    end: int

    def __repr__(self):
        return f"[{self.pid}: {self.start}→{self.end}]"


@dataclass
class ScheduleResult:
    processes: List[Process]
    gantt: List[GanttEntry]
    avg_waiting_time: float
    avg_turnaround_time: float
    cpu_utilization: float
