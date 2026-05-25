import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from .theme import THEME


class ChartRenderer:
    def __init__(self, parent, width=5, height=3):
        self.figure = Figure(figsize=(width, height), dpi=100, facecolor=THEME["panel"])
        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.canvas.get_tk_widget().configure(bg=THEME["panel"], highlightthickness=0)

    def widget(self):
        return self.canvas.get_tk_widget()

    def _style_axis(self, axis, title):
        axis.set_facecolor(THEME["panel"])
        axis.tick_params(colors=THEME["muted"], labelsize=8)
        axis.title.set_color(THEME["text"])
        axis.xaxis.label.set_color(THEME["muted"])
        axis.yaxis.label.set_color(THEME["muted"])
        for spine in axis.spines.values():
            spine.set_color(THEME["border"])
        axis.grid(color=THEME["grid"], alpha=0.5, linewidth=0.6)
        axis.set_title(title, fontsize=10, fontweight="bold")

    def draw_memory(self, step, frame_count):
        self.figure.clear()
        axis = self.figure.add_subplot(111)
        self._style_axis(axis, f"Memory Frame Visualizer - Step {step.step if step else 0}")
        axis.set_xlim(0, frame_count)
        axis.set_ylim(0, 1)
        axis.set_xticks([])
        axis.set_yticks([])
        if not step:
            self.canvas.draw_idle()
            return
        accent = THEME["green"] if step.status == "HIT" else THEME["amber"]
        for index, value in enumerate(step.frames):
            fill = THEME["steel2"] if value != "-" else THEME["dark"]
            axis.add_patch(Rectangle((index + 0.05, 0.18), 0.9, 0.62, facecolor=fill, edgecolor=accent, linewidth=2.2))
            axis.add_patch(Rectangle((index + 0.1, 0.68), 0.8, 0.06, facecolor=THEME["panel3"], edgecolor="none", alpha=0.7))
            axis.text(index + 0.5, 0.49, str(value), ha="center", va="center", color=THEME["text"], fontsize=17, fontweight="bold")
            axis.text(index + 0.5, 0.08, f"FRAME {index}", ha="center", va="center", color=THEME["muted"], fontsize=8)
        axis.text(0.02, 0.92, f"{step.status} | REF {step.page}", transform=axis.transAxes, color=accent, fontsize=9, fontweight="bold")
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def draw_comparison(self, results, frame_values=None, frame_faults=None):
        self.figure.clear()
        ax1 = self.figure.add_subplot(221)
        ax2 = self.figure.add_subplot(222)
        ax3 = self.figure.add_subplot(223)
        ax4 = self.figure.add_subplot(224)
        names = list(results.keys())
        faults = [results[name].faults for name in names]
        hits = [results[name].hits for name in names]
        colors = [THEME["cyan"], THEME["green"], THEME["amber"], THEME["violet"]]

        ax1.bar(names, faults, color=colors)
        ax1.set_ylabel("Faults")
        self._style_axis(ax1, "Page Faults vs Algorithm")
        ax1.tick_params(axis="x", rotation=18)

        ax2.bar(names, hits, color=colors)
        ax2.set_ylabel("Hits")
        self._style_axis(ax2, "Hit Count Comparison")
        ax2.tick_params(axis="x", rotation=18)

        ax3.bar(names, faults, color=colors, alpha=0.9)
        ax3.plot(names, faults, color=THEME["text"], marker="o", linewidth=1.6)
        ax3.set_ylabel("Faults")
        self._style_axis(ax3, "Comparative Bar Chart")
        ax3.tick_params(axis="x", rotation=18)

        if frame_values and frame_faults:
            for name, values in frame_faults.items():
                ax4.plot(frame_values, values, marker="o", linewidth=1.8, label=name)
            ax4.set_xlabel("Frames")
            ax4.set_ylabel("Faults")
            ax4.legend(facecolor=THEME["panel"], edgecolor=THEME["border"], labelcolor=THEME["text"], fontsize=7)
        self._style_axis(ax4, "Faults Across Frame Counts")
        self.figure.tight_layout()
        self.canvas.draw_idle()
