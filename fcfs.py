from typing import List
from models import Process, GanttEntry, ScheduleResult
from scheduler_base import Scheduler


class FCFS(Scheduler):

    def schedule(self, processes: List[Process]) -> ScheduleResult:
        # Work on copies so originals stay untouched
        procs = [p.copy() for p in processes]
        procs.sort(key=lambda p: p.arrival_time)

        gantt: List[GanttEntry] = []
        current_time = 0

        for p in procs:
            # CPU sits idle until the process arrives
            if current_time < p.arrival_time:
                gantt.append(GanttEntry("Idle", current_time, p.arrival_time))
                current_time = p.arrival_time

            start = current_time
            current_time += p.burst_time
            p.completion_time = current_time
            gantt.append(GanttEntry(p.pid, start, current_time))

        self._compute_metrics(procs)

        return ScheduleResult(
            processes=procs,
            gantt=gantt,
            avg_waiting_time=self._avg_wt(procs),
            avg_turnaround_time=self._avg_tat(procs),
            cpu_utilization=self._cpu_util(procs, current_time),
        )
