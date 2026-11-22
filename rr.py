from collections import deque
from typing import List
from models import Process, GanttEntry, ScheduleResult
from scheduler_base import Scheduler


class RoundRobin(Scheduler):
    
    def __init__(self, quantum: int = 2):
        if quantum <= 0:
            raise ValueError("Time quantum must be a positive integer.")
        self.quantum = quantum

    def schedule(self, processes: List[Process]) -> ScheduleResult:
        procs = [p.copy() for p in processes]
        procs.sort(key=lambda p: p.arrival_time)

        gantt: List[GanttEntry] = []
        done: List[Process] = []
        queue: deque[Process] = deque()
        not_arrived = list(procs)
        current_time = 0

        # Enqueue processes that arrive at time 0
        arrived, not_arrived = self._pop_arrived(not_arrived, current_time)
        queue.extend(arrived)

        while queue or not_arrived:
            if not queue:
                # CPU idle — jump to next arrival
                next_t = min(p.arrival_time for p in not_arrived)
                gantt.append(GanttEntry("Idle", current_time, next_t))
                current_time = next_t
                arrived, not_arrived = self._pop_arrived(not_arrived, current_time)
                queue.extend(arrived)
                continue

            p = queue.popleft()
            exec_time = min(self.quantum, p.remaining_time)
            start = current_time
            current_time += exec_time
            p.remaining_time -= exec_time
            gantt.append(GanttEntry(p.pid, start, current_time))

            # Enqueue processes that arrived during this time slice
            arrived, not_arrived = self._pop_arrived(not_arrived, current_time)
            queue.extend(arrived)

            if p.remaining_time == 0:
                p.completion_time = current_time
                done.append(p)
            else:
                queue.append(p)   # re-queue for next turn

        self._compute_metrics(done)
        done.sort(key=lambda p: p.pid)   # restore original display order

        return ScheduleResult(
            processes=done,
            gantt=gantt,
            avg_waiting_time=self._avg_wt(done),
            avg_turnaround_time=self._avg_tat(done),
            cpu_utilization=self._cpu_util(done, current_time),
        )

    # ── helper 
    
    @staticmethod
    def _pop_arrived(not_arrived: List[Process], current_time: int):
        """Split not_arrived into (just_arrived, still_waiting)."""
        arrived = [p for p in not_arrived if p.arrival_time <= current_time]
        remaining = [p for p in not_arrived if p.arrival_time > current_time]
        return arrived, remaining
