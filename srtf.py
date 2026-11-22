from typing import List, Optional
from models import Process, GanttEntry, ScheduleResult
from scheduler_base import Scheduler


class SRTF(Scheduler):
    """Shortest Remaining Time First — Preemptive SJF (SJJF)."""

    def schedule(self, processes: List[Process]) -> ScheduleResult:
        procs = [p.copy() for p in processes]

        gantt: List[GanttEntry] = []
        done: List[Process] = []
        remaining = list(procs)
        current_time = 0

        current_proc: Optional[Process] = None
        slice_start = 0

        while remaining or current_proc:
            # Available = arrived and not yet finished
            available = [p for p in remaining if p.arrival_time <= current_time]

            if not available and current_proc is None:
                # Nothing running, nothing arrived yet — jump to next arrival
                next_t = min(p.arrival_time for p in remaining)
                gantt.append(GanttEntry("Idle", current_time, next_t))
                current_time = next_t
                continue

            # Pick the process with smallest remaining time
            if available:
                best = min(available, key=lambda p: (p.remaining_time, p.arrival_time))
            else:
                best = None

            # Preemption check: switch if a shorter job is available
            if best and (current_proc is None or best.remaining_time < current_proc.remaining_time):
                # Record Gantt for the outgoing process
                if current_proc:
                    if current_time > slice_start:
                        gantt.append(GanttEntry(current_proc.pid, slice_start, current_time))
                    remaining.append(current_proc)
                current_proc = best
                remaining.remove(best)
                slice_start = current_time

            # Find the next event time:
            #   a) current process finishes
            #   b) a new process arrives (could preempt)
            finish_time = current_time + current_proc.remaining_time

            future_arrivals = [p.arrival_time for p in remaining if p.arrival_time > current_time]
            next_event = finish_time
            if future_arrivals:
                next_event = min(finish_time, min(future_arrivals))

            elapsed = next_event - current_time
            current_proc.remaining_time -= elapsed
            current_time = next_event

            if current_proc.remaining_time == 0:
                # Process finished
                gantt.append(GanttEntry(current_proc.pid, slice_start, current_time))
                current_proc.completion_time = current_time
                done.append(current_proc)
                current_proc = None
                slice_start = current_time

        # Merge consecutive Gantt entries for the same process
        gantt = self._merge_gantt(gantt)

        self._compute_metrics(done)

        return ScheduleResult(
            processes=done,
            gantt=gantt,
            avg_waiting_time=self._avg_wt(done),
            avg_turnaround_time=self._avg_tat(done),
            cpu_utilization=self._cpu_util(done, current_time),
        )

    # ── helper ──────

    @staticmethod
    def _merge_gantt(gantt: List[GanttEntry]) -> List[GanttEntry]:
        """Merge back-to-back entries with the same pid for a cleaner chart."""
        if not gantt:
            return gantt
        merged = [gantt[0]]
        for entry in gantt[1:]:
            if entry.pid == merged[-1].pid:
                merged[-1] = GanttEntry(entry.pid, merged[-1].start, entry.end)
            else:
                merged.append(entry)
        return merged
