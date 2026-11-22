import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from models import Process, ScheduleResult
from fcfs import FCFS
from sjf import SJF
from srtf import SRTF
from rr import RoundRobin
from priority_non_preemptive import PriorityNonPreemptive
from priority_preemptive import PriorityPreemptive


# ── Default processes (pid, arrival_time, burst_time, priority) ──────────────
# Lower priority number = higher importance 
DEFAULT_PROCESSES = [
    Process("P1", arrival_time=0, burst_time=8, priority=2),
    Process("P2", arrival_time=1, burst_time=4, priority=1),
    Process("P3", arrival_time=2, burst_time=9, priority=3),
    Process("P4", arrival_time=3, burst_time=5, priority=2),
    Process("P5", arrival_time=4, burst_time=2, priority=1),
]


def input_processes() -> list[Process]:
    """Read processes from user. Press Enter to use defaults."""
    print("\nProcess Input")
    print("Press Enter without typing anything to use default processes.")

    count_raw = input("Number of processes: ").strip()
    if count_raw == "":
        return [p.copy() for p in DEFAULT_PROCESSES]

    try:
        count = int(count_raw)
        if count <= 0:
            raise ValueError
    except ValueError:
        print("Invalid count. Using default processes.")
        return [p.copy() for p in DEFAULT_PROCESSES]

    processes: list[Process] = []
    for i in range(count):
        idx = i + 1
        print(f"\nProcess {idx}")

        pid = input(f"  PID (default P{idx}): ").strip() or f"P{idx}"

        while True:
            try:
                arrival = int(input("  Arrival Time (>= 0): ").strip())
                if arrival < 0:
                    raise ValueError
                break
            except ValueError:
                print("  Invalid arrival time. Enter an integer >= 0.")

        while True:
            try:
                burst = int(input("  Burst Time (> 0): ").strip())
                if burst <= 0:
                    raise ValueError
                break
            except ValueError:
                print("  Invalid burst time. Enter an integer > 0.")

        while True:
            try:
                priority = int(input("  Priority (lower number = higher priority): ").strip())
                break
            except ValueError:
                print("  Invalid priority. Enter an integer.")

        processes.append(Process(pid, arrival_time=arrival, burst_time=burst, priority=priority))

    return processes


# ── Display helpers ───────────────────────────────────────────────────────────

def print_gantt(result: ScheduleResult) -> None:
    """Print a text-based Gantt chart."""
    print("  Gantt Chart:")
    bar = "  |"
    times = "   "
    for entry in result.gantt:
        label = entry.pid.center(entry.end - entry.start)
        bar += f"{label}|"
        times += str(entry.start).ljust(entry.end - entry.start)
    times += str(result.gantt[-1].end)
    print(bar)
    print(times)


def print_table(result: ScheduleResult) -> None:
    """Print process metrics table."""
    header = f"  {'PID':<6} {'AT':>4} {'BT':>4} {'Pri':>4} {'CT':>6} {'TAT':>6} {'WT':>6}"
    sep = "  " + "-" * (len(header) - 2)
    print(header)
    print(sep)
    for p in sorted(result.processes, key=lambda x: x.pid):
        print(f"  {p.pid:<6} {p.arrival_time:>4} {p.burst_time:>4} {p.priority:>4} "
              f"{p.completion_time:>6} {p.turnaround_time:>6} {p.waiting_time:>6}")


def print_result(title: str, result: ScheduleResult) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print_gantt(result)
    print()
    print_table(result)
    print()
    print(f"  Avg Waiting Time     : {result.avg_waiting_time:.2f}")
    print(f"  Avg Turnaround Time  : {result.avg_turnaround_time:.2f}")
    print(f"  CPU Utilization      : {result.cpu_utilization:.2f}%")


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    processes = input_processes()
    rr_quantum = 3   # time quantum for Round Robin

    algorithms = [
        ("FCFS  — First Come First Served",              FCFS()),
        ("SJF   — Shortest Job First (Non-Preemptive)",  SJF()),
        ("SRTF  — Shortest Remaining Time First (SJJF)", SRTF()),
        (f"RR    — Round Robin (Quantum = {rr_quantum})", RoundRobin(quantum=rr_quantum)),
        ("PRNP  — Priority Scheduling (Non-Preemptive)", PriorityNonPreemptive()),
        ("PRP   — Priority Scheduling (Preemptive)",     PriorityPreemptive()),
    ]

    print("\nCPU Scheduling Simulator — Python Edition")
    print("Processes:")
    print(f"  {'PID':<6} {'ArrivalTime':>12} {'BurstTime':>10} {'Priority':>9}")
    for p in processes:
        print(f"  {p.pid:<6} {p.arrival_time:>12} {p.burst_time:>10} {p.priority:>9}")

    for title, algo in algorithms:
        result = algo.schedule(processes)
        print_result(title, result)

    print(f"\n{'='*60}\n")


if __name__ == "__main__":
    main()
