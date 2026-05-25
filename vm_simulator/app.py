import csv
import json
import random
from pathlib import Path
from tkinter import BOTH, END, LEFT, RIGHT, X, Y, Button, Canvas, Entry, Frame, Label, Listbox, StringVar, Text, Tk, filedialog, ttk

from .alert_popup import AlertPopup
from .app_logger import Logger
from .charts import ChartRenderer
from .engine import PageReplacementEngine
from .metrics import MetricsCalculator
from .theme import ALGORITHMS, THEME
from .validators import parse_frame_count, parse_page_range, parse_reference_string


class SimulatorApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("Virtual Memory and Page Replacement Simulator")
        self.root.geometry("1480x900")
        self.root.minsize(1180, 760)
        self.root.configure(bg=THEME["bg"])

        self.engine = PageReplacementEngine()
        self.logger = Logger()
        self.current_result = None
        self.all_results = {}
        self.current_step_index = 0

        self._build_style()
        self._build_ui()
        self._load_preset()

    def _build_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=THEME["bg"], foreground=THEME["text"], fieldbackground=THEME["panel"], font=("Segoe UI", 9))
        style.configure("TNotebook", background=THEME["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", background=THEME["steel"], foreground=THEME["text"], padding=(16, 9), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", THEME["panel2"])], foreground=[("selected", THEME["cyan"])])
        style.configure("Treeview", background=THEME["dark"], foreground=THEME["text"], fieldbackground=THEME["dark"], rowheight=30, bordercolor=THEME["border"])
        style.configure("Treeview.Heading", background=THEME["panel3"], foreground=THEME["cyan"], font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", THEME["steel2"])], foreground=[("selected", THEME["text"])])
        style.configure("Vertical.TScrollbar", background=THEME["steel"], troughcolor=THEME["dark"], bordercolor=THEME["bg"], arrowcolor=THEME["cyan"])
        style.configure("Horizontal.TScrollbar", background=THEME["steel"], troughcolor=THEME["dark"], bordercolor=THEME["bg"], arrowcolor=THEME["cyan"])
        style.configure("TCombobox", fieldbackground=THEME["dark"], background=THEME["steel"], foreground=THEME["text"], arrowcolor=THEME["cyan"])

    def _build_ui(self):
        self._build_header()
        main = Frame(self.root, bg=THEME["bg"])
        main.pack(fill=BOTH, expand=True, padx=12, pady=12)

        left = self._panel(main, "INPUT / CONTROL PANEL", accent=THEME["cyan"])
        left.pack(side=LEFT, fill=Y, padx=(0, 12))
        left.configure(width=318)
        left.pack_propagate(False)
        self._build_controls(left)

        right = Frame(main, bg=THEME["bg"])
        right.pack(side=RIGHT, fill=BOTH, expand=True)
        notebook = ttk.Notebook(right)
        notebook.pack(fill=BOTH, expand=True)

        sim_tab = Frame(notebook, bg=THEME["bg"])
        chart_tab = Frame(notebook, bg=THEME["bg"])
        notebook.add(sim_tab, text="SIMULATION VIEW")
        notebook.add(chart_tab, text="COMPARISON CHARTS")
        self._build_simulation_tab(sim_tab)
        self._build_chart_tab(chart_tab)

    def _build_header(self):
        header = Canvas(self.root, bg=THEME["dark"], height=66, highlightthickness=0)
        header.pack(fill=X)
        header.create_rectangle(0, 0, 1480, 66, fill=THEME["dark"], outline="")
        header.create_rectangle(0, 0, 1480, 4, fill=THEME["cyan"], outline="")
        header.create_rectangle(0, 62, 1480, 66, fill=THEME["orange"], outline="")
        header.create_text(22, 23, anchor="w", text="VIRTUAL MEMORY CONTROL CONSOLE", fill=THEME["text"], font=("Consolas", 18, "bold"))
        header.create_text(24, 48, anchor="w", text="DEMAND PAGING | PAGE REPLACEMENT | MATPLOTLIB ANALYTICS", fill=THEME["muted"], font=("Consolas", 10))
        header.create_text(1448, 33, anchor="e", text="SYSTEM READY", fill=THEME["green"], font=("Consolas", 11, "bold"))

    def _panel(self, parent, title=None, accent=None):
        panel = Frame(parent, bg=THEME["panel"], highlightbackground=THEME["border"], highlightthickness=1)
        if title:
            top = Frame(panel, bg=THEME["panel"])
            top.pack(fill=X, padx=12, pady=(10, 5))
            Label(top, text=title, bg=THEME["panel"], fg=accent or THEME["cyan"], font=("Segoe UI", 10, "bold")).pack(side=LEFT)
            Frame(top, bg=accent or THEME["cyan"], height=2).pack(side=RIGHT, fill=X, expand=True, padx=(10, 0), pady=8)
        return panel

    def _field(self, parent, label, variable):
        Label(parent, text=label, bg=THEME["panel"], fg=THEME["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        outer = Frame(parent, bg=THEME["border"], padx=1, pady=1)
        outer.pack(fill=X, padx=12)
        entry = Entry(outer, textvariable=variable, bg=THEME["dark"], fg=THEME["text"], insertbackground=THEME["cyan"], relief="flat", font=("Consolas", 10))
        entry.pack(fill=X, ipady=7)
        return entry

    def _button(self, parent, text, command, color=None):
        base = color or THEME["steel"]
        button = Button(
            parent,
            text=text,
            command=command,
            bg=base,
            fg=THEME["text"],
            activebackground=THEME["cyan"],
            activeforeground=THEME["dark"],
            bd=0,
            padx=10,
            pady=9,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        button.bind("<Enter>", lambda _event: button.configure(bg=THEME["border_hot"], fg=THEME["dark"]))
        button.bind("<Leave>", lambda _event: button.configure(bg=base, fg=THEME["text"]))
        return button

    def _build_controls(self, parent):
        self.ref_var = StringVar()
        self.frames_var = StringVar(value="3")
        self.range_var = StringVar(value="0-9")
        self.length_var = StringVar(value="20")
        self.algorithm_var = StringVar(value="FIFO")

        self._field(parent, "REFERENCE STRING", self.ref_var)
        self._field(parent, "NUMBER OF FRAMES", self.frames_var)
        self._field(parent, "PAGE RANGE / LIMIT", self.range_var)
        self._field(parent, "RANDOM LENGTH", self.length_var)

        Label(parent, text="ALGORITHM", bg=THEME["panel"], fg=THEME["muted"], font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
        combo = ttk.Combobox(parent, textvariable=self.algorithm_var, values=ALGORITHMS, state="readonly", font=("Segoe UI", 10))
        combo.pack(fill=X, padx=12, ipady=4)

        actions = [
            ("RUN SELECTED ALGORITHM", self.run_selected, THEME["cyan2"]),
            ("RUN ALL ALGORITHMS", self.run_all, THEME["green"]),
            ("GENERATE RANDOM REFERENCE STRING", self.generate_random, THEME["steel2"]),
            ("LOAD BELADY FIFO EXAMPLE", self.load_belady, THEME["amber"]),
            ("EXPORT RESULTS", self.export_results, THEME["steel"]),
            ("CLEAR", self.clear, THEME["red"]),
        ]
        for text, command, color in actions:
            self._button(parent, text, command, color).pack(fill=X, padx=12, pady=(10, 0))

        Label(parent, text="METRICS PANEL", bg=THEME["panel"], fg=THEME["cyan"], font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(16, 4))
        self.metrics_list = Listbox(parent, bg=THEME["dark"], fg=THEME["text"], selectbackground=THEME["steel2"], relief="flat", height=12, font=("Consolas", 9), highlightthickness=1, highlightbackground=THEME["border"])
        self.metrics_list.pack(fill=X, padx=12, pady=(0, 12))

    def _build_simulation_tab(self, parent):
        upper = Frame(parent, bg=THEME["bg"])
        upper.pack(fill=BOTH, expand=True)

        table_panel = self._panel(upper, "STEP-BY-STEP FRAME ALLOCATION", accent=THEME["violet"])
        table_panel.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 12))
        columns = ("step", "page", "frames", "status", "victim", "pointer", "queue", "bits", "trace", "note")
        self.tree = ttk.Treeview(table_panel, columns=columns, show="headings")
        headings = ["Step", "Page", "Frames", "Status", "Victim", "Ptr", "Queue", "Ref Bits", "Trace", "Decision"]
        widths = [55, 60, 140, 82, 78, 55, 145, 145, 180, 270]
        for column, heading, width in zip(columns, headings, widths):
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=width, minwidth=50, stretch=column in {"note", "trace"})
        ybar = ttk.Scrollbar(table_panel, orient="vertical", command=self.tree.yview)
        xbar = ttk.Scrollbar(table_panel, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True, padx=(12, 0), pady=(0, 12))
        ybar.pack(side=RIGHT, fill=Y, pady=(0, 12), padx=(0, 12))
        xbar.pack(fill=X, padx=12, pady=(0, 12))
        self.tree.bind("<<TreeviewSelect>>", self.on_step_select)

        visual_panel = self._panel(upper, "MEMORY FRAME VISUALIZER", accent=THEME["amber"])
        visual_panel.pack(side=RIGHT, fill=BOTH)
        visual_panel.configure(width=440)
        visual_panel.pack_propagate(False)
        self.memory_chart = ChartRenderer(visual_panel, 4.35, 3)
        self.memory_chart.widget().pack(fill=BOTH, expand=True, padx=10, pady=8)
        nav = Frame(visual_panel, bg=THEME["panel"])
        nav.pack(fill=X, padx=10, pady=(0, 10))
        self._button(nav, "PREVIOUS STEP", self.previous_step, THEME["steel"]).pack(side=LEFT, fill=X, expand=True, padx=(0, 4))
        self._button(nav, "NEXT STEP", self.next_step, THEME["steel"]).pack(side=RIGHT, fill=X, expand=True, padx=(4, 0))

        log_panel = self._panel(parent, "LOG CONSOLE", accent=THEME["green"])
        log_panel.pack(fill=BOTH, expand=False, pady=(12, 0))
        self.log_text = Text(log_panel, height=10, bg=THEME["dark"], fg=THEME["text"], insertbackground=THEME["cyan"], relief="flat", font=("Consolas", 9), highlightthickness=1, highlightbackground=THEME["border"])
        self.log_text.tag_config("INFO", foreground=THEME["text"])
        self.log_text.tag_config("WARN", foreground=THEME["amber"])
        self.log_text.tag_config("ERROR", foreground=THEME["red"])
        self.log_text.tag_config("HIT", foreground=THEME["green"])
        self.log_text.tag_config("FAULT", foreground=THEME["amber"])
        self.log_text.configure(state="disabled")
        self.log_text.pack(fill=BOTH, expand=True, padx=12, pady=(0, 12))
        self.logger.bind(self.log_text)

    def _build_chart_tab(self, parent):
        chart_panel = self._panel(parent, "MATPLOTLIB PERFORMANCE ANALYSIS", accent=THEME["cyan"])
        chart_panel.pack(fill=BOTH, expand=True)
        self.comparison_chart = ChartRenderer(chart_panel, 10, 6)
        self.comparison_chart.widget().pack(fill=BOTH, expand=True, padx=10, pady=10)

    def _load_preset(self):
        self.ref_var.set("7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2")
        self.logger.write("Console initialized. Ready for simulation.")

    def parse_range(self):
        return parse_page_range(self.range_var.get())

    def parse_frames(self):
        return parse_frame_count(self.frames_var.get())

    def parse_references(self):
        return parse_reference_string(self.ref_var.get(), self.parse_range())

    def handle_failure(self, title, exc):
        self.logger.write(f"{title}: {exc}", "ERROR")
        AlertPopup.show(self.root, title, str(exc))

    def run_selected(self):
        try:
            references = self.parse_references()
            frames = self.parse_frames()
            algorithm = self.algorithm_var.get()
            self.logger.write(f"Running {algorithm} with {frames} frames.")
            result = self.engine.run(algorithm, references, frames)
            self.current_result = result
            self.all_results = {algorithm: result}
            self.populate_result(result)
            self.update_metrics({algorithm: result})
            self.current_step_index = len(result.steps) - 1
            self.show_step(self.current_step_index)
            self.log_result(result)
        except Exception as exc:
            self.handle_failure("Algorithm execution failure", exc)

    def run_all(self):
        try:
            references = self.parse_references()
            frames = self.parse_frames()
            self.logger.write(f"Running all algorithms with {frames} frames.")
            results = self.engine.run_all(references, frames)
            self.all_results = results
            self.current_result = results.get(self.algorithm_var.get(), results["FIFO"])
            self.populate_result(self.current_result)
            self.update_metrics(results)
            self.current_step_index = len(self.current_result.steps) - 1
            self.show_step(self.current_step_index)
            max_frames = max(frames + 3, min(8, max(references) + 1))
            frame_values, frame_faults = self.engine.faults_by_frame_count(references, max_frames)
            self.comparison_chart.draw_comparison(results, frame_values, frame_faults)
            self.log_result(self.current_result)
            self.logger.write("Comparison charts rendered with matplotlib.")
            self._log_belady_if_present(frame_values, frame_faults)
        except Exception as exc:
            self.handle_failure("Comparison execution failure", exc)

    def populate_result(self, result):
        self.tree.delete(*self.tree.get_children())
        for step in result.steps:
            self.tree.insert(
                "",
                END,
                values=(step.step, step.page, " | ".join(map(str, step.frames)), step.status, step.victim, step.pointer, step.queue_state, step.ref_bits, step.trace_state, step.note),
                tags=(step.status,),
            )
        self.tree.tag_configure("HIT", foreground=THEME["green"])
        self.tree.tag_configure("FAULT", foreground=THEME["amber"])

    def update_metrics(self, results):
        self.metrics_list.delete(0, END)
        for result in results.values():
            summary = MetricsCalculator.summary(result)
            self.metrics_list.insert(END, f"{summary['Algorithm']}: F={summary['Faults']} H={summary['Hits']}")
            self.metrics_list.insert(END, f"  Hit {summary['Hit Ratio']} | Fault {summary['Fault Ratio']}")
        if len(results) == 1:
            summary = MetricsCalculator.summary(next(iter(results.values())))
            self.metrics_list.insert(END, f"References: {summary['References']}")
            self.metrics_list.insert(END, f"Efficiency: {summary['Efficiency']}")

    def log_result(self, result):
        self.logger.write(f"{result.algorithm} completed: {result.faults} faults, {result.hits} hits.")
        for step in result.steps:
            level = "HIT" if step.status == "HIT" else "FAULT"
            self.logger.write(f"Step {step.step:02d} ref={step.page} frames={step.frames} {step.status} victim={step.victim} {step.note}", level)

    def show_step(self, index):
        if not self.current_result or not self.current_result.steps:
            return
        index = max(0, min(index, len(self.current_result.steps) - 1))
        self.current_step_index = index
        self.memory_chart.draw_memory(self.current_result.steps[index], self.current_result.frame_count)
        item = self.tree.get_children()[index]
        self.tree.selection_set(item)
        self.tree.see(item)

    def on_step_select(self, _event):
        selected = self.tree.selection()
        if selected and self.current_result:
            index = self.tree.index(selected[0])
            self.current_step_index = index
            self.memory_chart.draw_memory(self.current_result.steps[index], self.current_result.frame_count)

    def next_step(self):
        self.show_step(self.current_step_index + 1)

    def previous_step(self):
        self.show_step(self.current_step_index - 1)

    def generate_random(self):
        try:
            low, high = self.parse_range()
            raw_length = self.length_var.get().strip()
            if not raw_length.isdigit() or int(raw_length) <= 0:
                raise ValueError("Random length must be a positive integer.")
            references = [str(random.randint(low, high)) for _ in range(int(raw_length))]
            self.ref_var.set(", ".join(references))
            self.logger.write(f"Generated random reference string of length {raw_length}.")
        except Exception as exc:
            self.handle_failure("Random generation failure", exc)

    def load_belady(self):
        self.ref_var.set("1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5")
        self.frames_var.set("3")
        self.range_var.set("0-9")
        self.logger.write("Loaded FIFO Belady anomaly example. Run all algorithms to view evidence.", "WARN")

    def _log_belady_if_present(self, frame_values, frame_faults):
        fifo = frame_faults.get("FIFO", [])
        for index in range(1, len(fifo)):
            if fifo[index] > fifo[index - 1]:
                self.logger.write(f"Belady anomaly evidence: FIFO faults increased from {fifo[index - 1]} at {frame_values[index - 1]} frames to {fifo[index]} at {frame_values[index]} frames.", "WARN")
                return

    def export_results(self):
        try:
            if not self.all_results:
                raise ValueError("No simulation results available to export.")
            path = filedialog.asksaveasfilename(title="Export Results", defaultextension=".json", filetypes=[("JSON", "*.json"), ("CSV", "*.csv")])
            if not path:
                return
            path_obj = Path(path)
            if path_obj.suffix.lower() == ".csv":
                self._export_csv(path_obj)
            else:
                self._export_json(path_obj)
            self.logger.write(f"Exported results to {path_obj}.")
        except Exception as exc:
            self.handle_failure("Export/save failure", exc)

    def _export_csv(self, path):
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["algorithm", "step", "page", "frames", "status", "victim", "pointer", "queue", "ref_bits", "trace", "note"])
            for result in self.all_results.values():
                for step in result.steps:
                    writer.writerow([result.algorithm, step.step, step.page, " ".join(map(str, step.frames)), step.status, step.victim, step.pointer, step.queue_state, step.ref_bits, step.trace_state, step.note])

    def _export_json(self, path):
        payload = {}
        for name, result in self.all_results.items():
            payload[name] = {
                "references": result.references,
                "frame_count": result.frame_count,
                "faults": result.faults,
                "hits": result.hits,
                "hit_ratio": result.hit_ratio,
                "fault_ratio": result.fault_ratio,
                "steps": [step.__dict__ for step in result.steps],
            }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def clear(self):
        self.tree.delete(*self.tree.get_children())
        self.metrics_list.delete(0, END)
        self.current_result = None
        self.all_results = {}
        self.memory_chart.draw_memory(None, 1)
        self.comparison_chart.figure.clear()
        self.comparison_chart.canvas.draw_idle()
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", END)
        self.log_text.configure(state="disabled")
        self.logger.write("Console cleared.")

    def run(self):
        self.root.mainloop()
