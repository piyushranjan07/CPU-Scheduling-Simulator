import tkinter as tk
from tkinter import ttk, messagebox

from models import Process
from fcfs import FCFS
from sjf import SJF
from srtf import SRTF
from rr import RoundRobin
from priority_preemptive import PriorityPreemptive
from priority_non_preemptive import PriorityNonPreemptive

BG_DARK = "#0a0e17"
BG_PANEL = "#111827"
BG_CARD = "#1a2332"
ACCENT = "#63b3ed"
ACCENT2 = "#68d391"
ACCENT3 = "#f6ad55"
TEXT_MAIN = "#e5e7eb"
TEXT_MUTED = "#6b7280"
BORDER_COL = "#2c374a"
IDLE_COLOR = "#374151"
PROCESS_COLORS = [
    "#63b3ed",
    "#68d391",
    "#f6ad55",
    "#fc8181",
    "#b794f4",
    "#81e6d9",
    "#faf089",
    "#fbb6ce",
]


class SchedulerGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CPU Scheduling Simulator")
        self.root.geometry("1120x780")
        self.root.minsize(920, 650)
        self.root.configure(bg=BG_DARK)

        self._style_ttk()
        self._build_ui()
        self._add_sample_data()
        self._on_algorithm_change()

    def _style_ttk(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Root.TFrame", background=BG_DARK)
        style.configure("Card.TFrame", background=BG_CARD)

        style.configure(
            "HeaderTitle.TLabel",
            background=BG_PANEL,
            foreground=ACCENT,
            font=("Consolas", 17, "bold"),
        )
        style.configure(
            "HeaderSub.TLabel",
            background=BG_PANEL,
            foreground=TEXT_MUTED,
            font=("Consolas", 11),
        )
        style.configure(
            "Section.TLabel",
            background=BG_DARK,
            foreground=TEXT_MUTED,
            font=("Consolas", 10, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background=BG_CARD,
            foreground=TEXT_MAIN,
            font=("Consolas", 11),
        )

        style.configure(
            "TButton",
            background=BG_CARD,
            foreground=TEXT_MAIN,
            font=("Consolas", 10),
            borderwidth=1,
            relief="solid",
            padding=(8, 5),
        )
        style.map(
            "TButton",
            background=[("active", "#223047")],
            foreground=[("active", TEXT_MAIN)],
        )

        style.configure(
            "Run.TButton",
            background=ACCENT,
            foreground=BG_DARK,
            font=("Consolas", 12, "bold"),
            borderwidth=0,
            padding=(14, 8),
        )
        style.map("Run.TButton", background=[("active", ACCENT2)])

        style.configure(
            "TCombobox",
            fieldbackground=BG_CARD,
            background=BG_CARD,
            foreground=TEXT_MAIN,
            bordercolor=BORDER_COL,
            lightcolor=BORDER_COL,
            darkcolor=BORDER_COL,
            font=("Consolas", 10),
        )

        style.configure(
            "Treeview",
            background=BG_CARD,
            fieldbackground=BG_CARD,
            foreground=TEXT_MAIN,
            rowheight=26,
            bordercolor=BORDER_COL,
            font=("Consolas", 10),
        )
        style.map("Treeview", background=[("selected", "#37506e")])
        style.configure(
            "Treeview.Heading",
            background="#1e293b",
            foreground=ACCENT,
            font=("Consolas", 10, "bold"),
            relief="flat",
        )

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg=BG_PANEL, highlightthickness=1, highlightbackground=BORDER_COL)
        header.pack(side="top", fill="x")
        ttk.Label(header, text="  CPU Scheduling Simulator", style="HeaderTitle.TLabel").pack(
            side="left", padx=8, pady=10
        )
        ttk.Label(header, text="FCFS | SJF | SRTF | RR | Priority", style="HeaderSub.TLabel").pack(
            side="right", padx=12, pady=12
        )

        container = ttk.Frame(self.root, style="Root.TFrame")
        container.pack(fill="both", expand=True, padx=10, pady=10)
        container.grid_columnconfigure(0, weight=3)
        container.grid_columnconfigure(1, weight=5)
        container.grid_rowconfigure(0, weight=1)

        left = ttk.Frame(container, style="Root.TFrame")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right = ttk.Frame(container, style="Root.TFrame")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(3, weight=1)

        self._build_left(left)
        self._build_right(right)

    def _card(self, parent: tk.Widget) -> tk.Frame:
        card = tk.Frame(parent, bg=BG_CARD, highlightthickness=1, highlightbackground=BORDER_COL)
        return card

    def _build_left(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="PROCESSES", style="Section.TLabel").pack(anchor="w", pady=(6, 6))

        process_card = self._card(parent)
        process_card.pack(fill="x")

        cols = ("PID", "Arrival", "Burst", "Priority")
        self.process_table = ttk.Treeview(process_card, columns=cols, show="headings", height=9)
        for col, width in [("PID", 70), ("Arrival", 80), ("Burst", 80), ("Priority", 85)]:
            self.process_table.heading(col, text=col)
            self.process_table.column(col, width=width, anchor="center")
        self.process_table.pack(side="left", fill="x", expand=True, padx=(8, 0), pady=8)
        self.process_table.bind("<Double-1>", self._edit_process_cell)

        scrollbar = ttk.Scrollbar(process_card, orient="vertical", command=self.process_table.yview)
        self.process_table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(4, 8), pady=8)

        entry_row = ttk.Frame(parent, style="Root.TFrame")
        entry_row.pack(fill="x", pady=(8, 6))

        self.pid_var = tk.StringVar(value="P1")
        self.arrival_var = tk.StringVar(value="0")
        self.burst_var = tk.StringVar(value="5")
        self.priority_var = tk.StringVar(value="1")

        self._small_entry(entry_row, "PID", self.pid_var, 70).pack(side="left", padx=(0, 6))
        self._small_entry(entry_row, "Arr", self.arrival_var, 60).pack(side="left", padx=6)
        self._small_entry(entry_row, "Burst", self.burst_var, 60).pack(side="left", padx=6)

        prio_frame = self._small_entry(entry_row, "Prio", self.priority_var, 60)
        prio_frame.pack(side="left", padx=6)
        self.priority_entry = next(
            (child for child in prio_frame.winfo_children() if isinstance(child, tk.Entry)),
            None,
        )

        btn_row = ttk.Frame(parent, style="Root.TFrame")
        btn_row.pack(fill="x", pady=(2, 14))
        ttk.Button(btn_row, text="Add", command=self.add_process).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Remove", command=self.remove_process).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Clear All", command=self.clear_processes).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Load Defaults", command=self._add_sample_data).pack(side="left", padx=6)

        ttk.Label(parent, text="ALGORITHM", style="Section.TLabel").pack(anchor="w", pady=(2, 6))
        algo_card = self._card(parent)
        algo_card.pack(fill="x")

        tk.Label(algo_card, text="Algorithm:", bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas", 10)).grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )

        self.algo_var = tk.StringVar(value="FCFS")
        self.algo_combo = ttk.Combobox(
            algo_card,
            textvariable=self.algo_var,
            state="readonly",
            values=[
                "FCFS",
                "SJF",
                "SRTF",
                "Round Robin",
                "Priority (Preemptive)",
                "Priority (Non-Preemptive)",
            ],
            width=24,
        )
        self.algo_combo.grid(row=0, column=1, padx=6, pady=10, sticky="w")
        self.algo_combo.bind("<<ComboboxSelected>>", self._on_algorithm_change)

        self.quantum_label = tk.Label(algo_card, text="Quantum:", bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas", 10))
        self.quantum_spin = tk.Spinbox(
            algo_card,
            from_=1,
            to=100,
            width=6,
            bg=BG_CARD,
            fg=TEXT_MAIN,
            insertbackground=TEXT_MAIN,
            relief="solid",
            highlightthickness=1,
            highlightbackground=BORDER_COL,
            highlightcolor=BORDER_COL,
            buttonbackground=BG_PANEL,
            font=("Consolas", 10),
        )
        self.quantum_spin.delete(0, "end")
        self.quantum_spin.insert(0, "2")

        run_row = ttk.Frame(parent, style="Root.TFrame")
        run_row.pack(fill="x", pady=(14, 6))
        ttk.Button(run_row, text="Run Simulation", style="Run.TButton", command=self.run_algorithm).pack(side="left")

        # Always-visible metrics summary.
        self.metrics_summary = tk.Label(
            parent,
            text="Avg WT: -   |   Avg TAT: -   |   CPU: -",
            bg=BG_DARK,
            fg=TEXT_MUTED,
            font=("Consolas", 10, "bold"),
        )
        self.metrics_summary.pack(anchor="w", pady=(8, 0))

    def _build_right(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="GANTT CHART", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(6, 6))
        gantt_card = self._card(parent)
        gantt_card.grid(row=1, column=0, sticky="ew")

        self.gantt_canvas = tk.Canvas(
            gantt_card,
            height=112,
            bg=BG_PANEL,
            highlightthickness=0,
            xscrollincrement=1,
        )
        self.gantt_canvas.pack(side="top", fill="x", expand=True, padx=8, pady=8)
        self.gantt_scroll = ttk.Scrollbar(gantt_card, orient="horizontal", command=self.gantt_canvas.xview)
        self.gantt_canvas.configure(xscrollcommand=self.gantt_scroll.set)
        self.gantt_scroll.pack(fill="x", padx=8, pady=(0, 8))

        ttk.Label(parent, text="RESULTS", style="Section.TLabel").grid(row=2, column=0, sticky="w", pady=(14, 6))
        results_card = self._card(parent)
        results_card.grid(row=3, column=0, sticky="nsew")

        result_cols = ("PID", "Arrival", "Burst", "Priority", "Completion", "Turnaround", "Waiting")
        self.result_table = ttk.Treeview(results_card, columns=result_cols, show="headings", height=11)
        widths = [70, 70, 70, 75, 95, 95, 80]
        for col, width in zip(result_cols, widths):
            self.result_table.heading(col, text=col)
            self.result_table.column(col, width=width, anchor="center")
        self.result_table.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)

        rs_scroll = ttk.Scrollbar(results_card, orient="vertical", command=self.result_table.yview)
        self.result_table.configure(yscrollcommand=rs_scroll.set)
        rs_scroll.pack(side="right", fill="y", padx=(4, 8), pady=8)

        ttk.Label(parent, text="METRICS", style="Section.TLabel").grid(row=4, column=0, sticky="w", pady=(14, 6))
        metrics_card = self._card(parent)
        metrics_card.grid(row=5, column=0, sticky="ew")
        metrics_card.grid_columnconfigure(0, weight=1)
        metrics_card.grid_columnconfigure(1, weight=1)
        metrics_card.grid_columnconfigure(2, weight=1)

        self.avg_wt_var = tk.StringVar(value="-")
        self.avg_tat_var = tk.StringVar(value="-")
        self.cpu_var = tk.StringVar(value="-")

        self._metric(metrics_card, 0, "Avg Waiting", self.avg_wt_var, ACCENT)
        self._metric(metrics_card, 1, "Avg Turnaround", self.avg_tat_var, ACCENT2)
        self._metric(metrics_card, 2, "CPU Utilization", self.cpu_var, ACCENT3)

    def _small_entry(self, parent: tk.Widget, label: str, var: tk.StringVar, width: int) -> tk.Frame:
        frame = tk.Frame(parent, bg=BG_DARK)
        tk.Label(frame, text=label, bg=BG_DARK, fg=TEXT_MUTED, font=("Consolas", 9)).pack(anchor="w")
        entry = tk.Entry(
            frame,
            textvariable=var,
            width=8,
            bg=BG_CARD,
            fg=TEXT_MAIN,
            insertbackground=TEXT_MAIN,
            relief="solid",
            highlightthickness=1,
            highlightbackground=BORDER_COL,
            highlightcolor=BORDER_COL,
            font=("Consolas", 10),
        )
        entry.pack(anchor="w", ipady=2)
        entry.configure(width=max(6, width // 10))
        return frame

    def _metric(self, parent: tk.Widget, col: int, title: str, value_var: tk.StringVar, color: str) -> None:
        frame = tk.Frame(parent, bg=BG_CARD)
        frame.grid(row=0, column=col, sticky="ew", padx=12, pady=10)
        tk.Label(frame, text=title, bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w")
        tk.Label(frame, textvariable=value_var, bg=BG_CARD, fg=color, font=("Consolas", 13, "bold")).pack(
            anchor="w", pady=(2, 0)
        )

    def _uses_priority(self) -> bool:
        return self.algo_var.get() in ("Priority (Preemptive)", "Priority (Non-Preemptive)")

    def _on_algorithm_change(self, _event=None) -> None:
        self.toggle_quantum()
        self._apply_priority_mode()

    def _apply_priority_mode(self) -> None:
        uses_priority = self._uses_priority()
        if uses_priority:
            if self.priority_entry is not None:
                self.priority_entry.config(state="normal")
            return

        self.priority_var.set("0")
        if self.priority_entry is not None:
            self.priority_entry.config(state="disabled")

        for item in self.process_table.get_children():
            values = list(self.process_table.item(item, "values"))
            if len(values) >= 4 and str(values[3]) != "0":
                values[3] = 0
                self.process_table.item(item, values=values)

    def toggle_quantum(self, _event=None) -> None:
        is_rr = self.algo_var.get() == "Round Robin"
        if is_rr:
            self.quantum_label.grid(row=0, column=2, padx=(14, 6), pady=10, sticky="w")
            self.quantum_spin.grid(row=0, column=3, padx=(0, 10), pady=10, sticky="w")
        else:
            self.quantum_label.grid_remove()
            self.quantum_spin.grid_remove()

    def _edit_process_cell(self, event) -> None:
        region = self.process_table.identify("region", event.x, event.y)
        if region != "cell":
            return

        item_id = self.process_table.identify_row(event.y)
        col_id = self.process_table.identify_column(event.x)
        if not item_id or not col_id:
            return

        x, y, width, height = self.process_table.bbox(item_id, col_id)
        col_idx = int(col_id.replace("#", "")) - 1

        # Allow editing only Arrival, Burst, and Priority.
        if col_idx == 0:
            return
        if col_idx == 3 and not self._uses_priority():
            return

        old_values = list(self.process_table.item(item_id, "values"))
        editor = tk.Entry(self.process_table, bg=BG_PANEL, fg=TEXT_MAIN, insertbackground=TEXT_MAIN)
        editor.place(x=x, y=y, width=width, height=height)
        editor.insert(0, old_values[col_idx])
        editor.focus_set()

        def commit(_evt=None):
            old_values[col_idx] = editor.get().strip()
            self.process_table.item(item_id, values=old_values)
            editor.destroy()

        def cancel(_evt=None):
            editor.destroy()

        editor.bind("<Return>", commit)
        editor.bind("<Escape>", cancel)
        editor.bind("<FocusOut>", commit)

    def add_process(self) -> None:
        pid = self.pid_var.get().strip()
        if not pid:
            messagebox.showerror("Input Error", "PID cannot be empty.")
            return
        try:
            arrival = int(self.arrival_var.get().strip())
            burst = int(self.burst_var.get().strip())
            if arrival < 0 or burst <= 0:
                raise ValueError

            if self._uses_priority():
                priority = int(self.priority_var.get().strip())
            else:
                priority = 0
        except ValueError:
            messagebox.showerror("Input Error", "Arrival must be >= 0 and Burst must be > 0.")
            return

        self.process_table.insert("", "end", values=(pid, arrival, burst, priority))
        next_idx = len(self.process_table.get_children()) + 1
        self.pid_var.set(f"P{next_idx}")

    def remove_process(self) -> None:
        selected = self.process_table.selection()
        if selected:
            self.process_table.delete(selected[0])
            return
        items = self.process_table.get_children()
        if items:
            self.process_table.delete(items[-1])

    def clear_processes(self) -> None:
        for item in self.process_table.get_children():
            self.process_table.delete(item)
        self.clear_results()

    def _add_sample_data(self) -> None:
        self.clear_processes()
        samples = [
            ("P1", 0, 8, 2),
            ("P2", 1, 4, 1),
            ("P3", 2, 9, 3),
            ("P4", 3, 5, 2),
            ("P5", 4, 2, 1),
        ]
        for row in samples:
            self.process_table.insert("", "end", values=row)
        self.pid_var.set("P6")
        self._apply_priority_mode()

    def _read_processes(self):
        items = self.process_table.get_children()
        if not items:
            messagebox.showwarning("No Processes", "Please add at least one process.")
            return None

        processes = []
        try:
            for item in items:
                vals = self.process_table.item(item, "values")
                pid = str(vals[0]).strip()
                arrival = int(str(vals[1]).strip())
                burst = int(str(vals[2]).strip())
                priority = int(str(vals[3]).strip())
                if not pid or arrival < 0 or burst <= 0:
                    raise ValueError("Invalid process values")
                processes.append(Process(pid=pid, arrival_time=arrival, burst_time=burst, priority=priority))
        except Exception:
            messagebox.showerror(
                "Input Error",
                "Invalid table values. Check PID, Arrival, Burst, and Priority columns.",
            )
            return None
        return processes

    def _get_scheduler(self):
        selected = self.algo_var.get()
        if selected == "FCFS":
            return FCFS(), selected
        if selected == "SJF":
            return SJF(), selected
        if selected == "SRTF":
            return SRTF(), selected
        if selected == "Round Robin":
            try:
                quantum = int(self.quantum_spin.get())
                if quantum <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Input Error", "Quantum must be a positive integer.")
                return None, None
            return RoundRobin(quantum), selected
        if selected == "Priority (Preemptive)":
            return PriorityPreemptive(), selected
        if selected == "Priority (Non-Preemptive)":
            return PriorityNonPreemptive(), selected
        messagebox.showerror("Algorithm Error", "Unknown algorithm selected.")
        return None, None

    def run_algorithm(self) -> None:
        processes = self._read_processes()
        if processes is None:
            return

        scheduler, algo_name = self._get_scheduler()
        if scheduler is None:
            return

        try:
            result = scheduler.schedule(processes)
        except Exception as exc:
            messagebox.showerror("Scheduling Error", str(exc))
            return

        self._render_gantt(result.gantt)
        self._render_results(result.processes)
        self.avg_wt_var.set(f"{result.avg_waiting_time:.2f}")
        self.avg_tat_var.set(f"{result.avg_turnaround_time:.2f}")
        self.cpu_var.set(f"{result.cpu_utilization:.1f}%")
        self.metrics_summary.config(
            text=(
                f"Avg WT: {result.avg_waiting_time:.2f}   |   "
                f"Avg TAT: {result.avg_turnaround_time:.2f}   |   "
                f"CPU: {result.cpu_utilization:.1f}%"
            )
        )
        self.root.title(f"CPU Scheduling Simulator - {algo_name}")

    def clear_results(self) -> None:
        for item in self.result_table.get_children():
            self.result_table.delete(item)
        self.gantt_canvas.delete("all")
        self.avg_wt_var.set("-")
        self.avg_tat_var.set("-")
        self.cpu_var.set("-")
        self.metrics_summary.config(text="Avg WT: -   |   Avg TAT: -   |   CPU: -")

    def _render_results(self, processes) -> None:
        for item in self.result_table.get_children():
            self.result_table.delete(item)

        for idx, p in enumerate(processes):
            tag = "odd" if idx % 2 else "even"
            self.result_table.insert(
                "",
                "end",
                values=(
                    p.pid,
                    p.arrival_time,
                    p.burst_time,
                    p.priority,
                    p.completion_time,
                    p.turnaround_time,
                    p.waiting_time,
                ),
                tags=(tag,),
            )

        self.result_table.tag_configure("even", background=BG_CARD)
        self.result_table.tag_configure("odd", background="#162132")

    def _render_gantt(self, gantt_entries) -> None:
        self.gantt_canvas.delete("all")
        if not gantt_entries:
            self.gantt_canvas.create_text(16, 28, anchor="w", fill=TEXT_MUTED, font=("Consolas", 11), text="Run simulation to see Gantt chart")
            self.gantt_canvas.config(scrollregion=(0, 0, 600, 110))
            return

        total_time = gantt_entries[-1].end
        unit = 54
        margin = 16
        bar_y = 18
        bar_h = 46
        canvas_w = max(760, margin * 2 + total_time * unit)

        color_map = {}
        color_idx = 0
        for entry in gantt_entries:
            start_x = margin + entry.start * unit
            width = max(2, (entry.end - entry.start) * unit)

            if entry.pid == "Idle":
                color = IDLE_COLOR
            else:
                if entry.pid not in color_map:
                    color_map[entry.pid] = PROCESS_COLORS[color_idx % len(PROCESS_COLORS)]
                    color_idx += 1
                color = color_map[entry.pid]

            self.gantt_canvas.create_rectangle(
                start_x,
                bar_y,
                start_x + width,
                bar_y + bar_h,
                fill=color,
                outline="#0f172a",
                width=1,
            )

            if width > 24:
                self.gantt_canvas.create_text(
                    start_x + width / 2,
                    bar_y + bar_h / 2,
                    text=str(entry.pid),
                    fill="#0f172a",
                    font=("Consolas", 10, "bold"),
                )

            self.gantt_canvas.create_text(
                start_x,
                bar_y + bar_h + 16,
                text=str(entry.start),
                fill=TEXT_MUTED,
                anchor="n",
                font=("Consolas", 9),
            )

        end_x = margin + gantt_entries[-1].end * unit
        self.gantt_canvas.create_text(
            end_x,
            bar_y + bar_h + 16,
            text=str(gantt_entries[-1].end),
            fill=TEXT_MUTED,
            anchor="n",
            font=("Consolas", 9),
        )

        self.gantt_canvas.config(scrollregion=(0, 0, canvas_w, 110))


if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulerGUI(root)
    root.mainloop()
