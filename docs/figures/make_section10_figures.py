"""Figure for proposal Section 10 (timeline and milestones): Gantt chart for ECE 414 (Fall 2026) and ECE 416
(Spring 2027).

python docs/figures/make_section10_figures.py   ->  docs/figures/fig_gantt.png

Same style as the other proposal figures: Liberation Serif, black and greys. Fall 2026 bars are the dates of the
work as recorded in the repository history; Spring 2027 dates are planned and approximate (semester weeks counted
from 19 Jan 2027). Tasks marked critical are on the critical path described in Section 10.3.
"""
import datetime as dt
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.transforms
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
K = "#111111"
G1 = "#3a3a3a"   # done
G2 = "#bdbdbd"   # planned
G3 = "#e6e6e6"
G4 = "#f4f4f4"
plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 8.5, "axes.edgecolor": "#555555",
                     "axes.linewidth": 0.8, "xtick.color": "#333333", "ytick.color": "#333333"})

D = lambda s: dt.date.fromisoformat(s)
TODAY = D("2026-12-14")
SPRING_START = D("2027-01-19")

# (label, start, end, state, critical); state: done / now / plan;  a string row is a group header
ROWS = [
    "ECE 414, Fall 2026: proposal (whole team)",
    ("Team, title and technical goals", "2026-09-01", "2026-09-24", "done", False),
    ("Introduction, impact and ethics (Sections 3–5)", "2026-09-17", "2026-10-01", "done", False),
    ("Standards, constraints and risk (Section 6)", "2026-10-01", "2026-10-14", "done", False),
    ("P1: laptop recognizer v1–v5 (Goal 1)", "2026-09-28", "2026-10-22", "done", False),
    ("Timing of translation and speech models (Goal 2)", "2026-10-15", "2026-10-22", "done", False),
    ("Design methodology, block diagram (Section 7)", "2026-10-14", "2026-10-28", "done", False),
    ("Literature review: article and patents (Section 8)", "2026-10-20", "2026-10-30", "done", False),
    ("Proposal defense (presentation, 20 Nov)", "2026-11-09", "2026-11-20", "done", False),
    ("Proposal report (Sections 9–11, final edit)", "2026-11-23", "2026-12-18", "now", False),
    "Winter break",
    ("Order Jetson kit and parts (Goal 3)", "2026-12-14", "2027-01-15", "plan", True),
    ("v6 mixed training; diagnose live gap (Goal 1)", "2026-12-14", "2027-01-29", "plan", False),
    "ECE 416, Spring 2027: Goal 1, sign recognition (A. Hasanova)",
    ("Vocabulary with Deaf users; consent and recordings", "2027-01-25", "2027-03-12", "plan", False),
    ("Fine-tune on own-camera recordings", "2027-02-15", "2027-03-26", "plan", False),
    ("Recalibrate threshold for the device camera", "2027-03-22", "2027-04-02", "plan", False),
    "Goal 2, language and speech (D. Cakir, Z. H. Cakici)",
    ("P2: paper and Wizard-of-Oz screen tests", "2027-01-25", "2027-02-12", "plan", False),
    ("Sentence builder and touchscreen interface", "2027-01-19", "2027-02-26", "plan", False),
    ("Translation and speech output (TR, ES)", "2027-02-08", "2027-03-12", "plan", False),
    ("Reply channel: speech recognition", "2027-02-22", "2027-04-02", "plan", False),
    "Goal 3, embedded integration (M. Simmons)",
    ("P3: Jetson setup; MediaPipe at ≥ 15 frames/s", "2027-01-19", "2027-02-05", "plan", True),
    ("Deploy and optimize all models (ONNX, TensorRT)", "2027-02-08", "2027-04-02", "plan", True),
    ("P4: enclosure design and 3D printing", "2027-02-15", "2027-03-26", "plan", False),
    ("Power, temperature and battery tests", "2027-03-22", "2027-04-09", "plan", False),
    "Whole team",
    ("P5 alpha: assembly and integration", "2027-03-29", "2027-04-09", "plan", True),
    ("Verification against Table 16", "2027-04-05", "2027-04-23", "plan", True),
    ("P5 beta: validation with Deaf ASL users", "2027-04-19", "2027-04-30", "plan", True),
    ("Final report, demonstration and poster", "2027-04-19", "2027-05-07", "plan", True),
]

MILESTONES = [
    ("M1", "2026-12-18"), ("M2", "2027-02-05"), ("M3", "2027-03-12"),
    ("M4", "2027-04-09"), ("M5", "2027-04-23"), ("M6", "2027-05-07"),
]
SPRING_BREAK = ("2027-03-14", "2027-03-21")   # approximate
WINTER = ("2026-12-19", "2027-01-18")


def main():
    n = len(ROWS)
    fig = plt.figure(figsize=(6.5, 7.6))
    ax = fig.add_axes([0.40, 0.075, 0.585, 0.87])
    x0, x1 = D("2026-08-31"), D("2027-05-17")
    ax.set_xlim(x0, x1)
    ax.set_ylim(n + 0.6, -1.6)
    # background bands: winter break, spring break
    for a, b, lab in ((WINTER[0], WINTER[1], "winter\nbreak"), (SPRING_BREAK[0], SPRING_BREAK[1], "spring\nbreak")):
        ax.axvspan(D(a), D(b), color=G4, zorder=0)
        ax.text(D(a) + (D(b) - D(a)) / 2, n + 0.15, lab, ha="center", va="top", fontsize=6.8, color="#555555",
                style="italic", linespacing=0.95)
    # month grid
    for m in range(9, 18):
        y, mm = (2026, m) if m <= 12 else (2027, m - 12)
        ax.axvline(dt.date(y, mm, 1), color="#d0d0d0", lw=0.5, zorder=0.5)
    labels = []
    for i, r in enumerate(ROWS):
        if isinstance(r, str):
            ax.add_patch(Rectangle((mdates.date2num(x0), i - 0.5), mdates.date2num(x1) - mdates.date2num(x0), 1,
                                   fc=G3, ec="none", zorder=0.6))
            labels.append("")
            ax.text(0.012, i, r, transform=matplotlib.transforms.blended_transform_factory(fig.transFigure,
                    ax.transData), ha="left", va="center", fontsize=8.3, fontweight="bold")
            continue
        lab, a, b, state, crit = r
        labels.append(lab)
        fc = {"done": G1, "now": "#7a7a7a", "plan": "white"}[state]
        hatch = None if state != "plan" else None
        w = mdates.date2num(D(b)) - mdates.date2num(D(a))
        ax.add_patch(Rectangle((mdates.date2num(D(a)), i - 0.32), w, 0.64, fc=fc if state != "plan" else G2,
                               ec=K if crit else "#666666", lw=1.6 if crit else 0.6, hatch=hatch, zorder=2))
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels)
    ax.tick_params(axis="y", length=0, pad=4)
    # milestones on their own row at the top
    for name, d in MILESTONES:
        ax.plot([D(d)], [-0.35], marker="D", ms=6.5, color=K, zorder=4, clip_on=False)
        ax.text(D(d), -0.35 - 0.55, name, ha="center", va="bottom", fontsize=7.5, fontweight="bold")
        ax.axvline(D(d), color="#777777", lw=0.5, ls=(0, (2, 2)), zorder=1)
    ax.axvline(TODAY, color=K, lw=1.0, zorder=3)
    ax.text(TODAY, n + 0.15, "14 Dec 2026 ", ha="right", va="top", fontsize=6.8, color=K)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    for t in ax.get_xticklabels():
        t.set_fontsize(7.2)
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", length=0, pad=2)
    for s in ("left", "right", "bottom"):
        ax.spines[s].set_visible(False)
    handles = [Patch(fc=G1, ec="#666666", lw=0.6, label="Completed"),
               Patch(fc="#7a7a7a", ec="#666666", lw=0.6, label="In progress"),
               Patch(fc=G2, ec="#666666", lw=0.6, label="Planned"),
               Patch(fc=G2, ec=K, lw=1.6, label="Planned, critical path"),
               Line2D([], [], marker="D", ls="none", color=K, ms=5.5, label="Milestone (M1–M6)"),
               Line2D([], [], color=K, lw=1.0, label="Today")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=7.6,
               bbox_to_anchor=(0.5, 0.0), handlelength=1.6, columnspacing=1.4)
    out = os.path.join(HERE, "fig_gantt.png")
    fig.savefig(out, dpi=300)
    print("wrote", out)


if __name__ == "__main__":
    main()
