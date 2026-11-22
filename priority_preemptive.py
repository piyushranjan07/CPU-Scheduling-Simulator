from typing import List, Optional
from models import Process, GanttEntry, ScheduleResult
from scheduler_base import Scheduler


class PriorityPreemptive(Scheduler):
    
    def schedule(self, processes: List[Process]) -> ScheduleResult:
        procs = [p.copy() for p in processes]

        gantt: List[GanttEntry] = []
        done: List[Process] = []
        remaining = list(procs)
        current_time = 0

        current_proc: Optional[Process] = None
        slice_start = 0

        while remaining or current_proc:
            available = [p for p in remaining if p.arrival_time <= current_time]

            if not available and current_proc is None:
                next_t = min(p.arrival_time for p in remaining)
                gantt.append(GanttEntry("Idle", current_time, next_t))
                current_time = next_t
                continue

            # Select the highest-priority arrived process
            if available:
                best = min(available, key=lambda p: (p.priority, p.arrival_time))
            else:
                best = None

            # Preempt if a higher-priority process is available
            if best and (current_proc is None or best.priority < current_proc.priority):
                if current_proc and current_time > slice_start:
                    gantt.append(GanttEntry(current_proc.pid, slice_start, current_time))
                    remaining.append(current_proc)   # put preempted back in pool
                current_proc = best
                remaining.remove(best)
                slice_start = current_time

            # Determine next event time
            finish_time = current_time + current_proc.remaining_time
            future_arrivals = [p.arrival_time for p in remaining if p.arrival_time > current_time]
            next_event = min([finish_time] + future_arrivals) if future_arrivals else finish_time

            elapsed = next_event - current_time
            current_proc.remaining_time -= elapsed
            current_time = next_event

            if current_proc.remaining_time == 0:
                gantt.append(GanttEntry(current_proc.pid, slice_start, current_time))
                current_proc.completion_time = current_time
                done.append(current_proc)
                current_proc = None
                slice_start = current_time

        gantt = self._merge_gantt(gantt)
        self._compute_metrics(done)

        return ScheduleResult(
            processes=done,
            gantt=gantt,
            avg_waiting_time=self._avg_wt(done),
            avg_turnaround_time=self._avg_tat(done),
            cpu_utilization=self._cpu_util(done, current_time),
        )


    @staticmethod
    def _merge_gantt(gantt: List[GanttEntry]) -> List[GanttEntry]:
        if not gantt:
            return gantt
        merged = [gantt[0]]
        for entry in gantt[1:]:
            if entry.pid == merged[-1].pid:
                merged[-1] = GanttEntry(entry.pid, merged[-1].start, entry.end)
            else:
                merged.append(entry)
        return merged
