from typing import List
from models import Process, GanttEntry, ScheduleResult
from scheduler_base import Scheduler


class SJF(Scheduler):
    """Shortest Job First — Non-Preemptive."""

    def schedule(self, processes: List[Process]) -> ScheduleResult:
        procs = [p.copy() for p in processes]

        gantt: List[GanttEntry] = []
        done: List[Process] = []
        remaining = list(procs)
        current_time = 0

        while remaining:
            # Processes that have already arrived
            available = [p for p in remaining if p.arrival_time <= current_time]

            if not available:
                # Jump to the next process arrival
                next_arrival = min(p.arrival_time for p in remaining)
                gantt.append(GanttEntry("Idle", current_time, next_arrival))
                current_time = next_arrival
                continue

            # Pick shortest burst; arrival time breaks ties
            available.sort(key=lambda p: (p.burst_time, p.arrival_time))
            p = available[0]
            remaining.remove(p)

            start = current_time
            current_time += p.burst_time
            p.completion_time = current_time
            gantt.append(GanttEntry(p.pid, start, current_time))
            done.append(p)

        self._compute_metrics(done)

        return ScheduleResult(
            processes=done,
            gantt=gantt,
            avg_waiting_time=self._avg_wt(done),
            avg_turnaround_time=self._avg_tat(done),
            cpu_utilization=self._cpu_util(done, current_time),
        )
