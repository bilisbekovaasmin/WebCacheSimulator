# Experiment part: Na Thy Tran
"""Trade-off chart for the alpha study: hit ratio vs byte-hit ratio at 5 MiB."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader(open("results_alpha_study/alpha_study_summary.csv")))
INK, INK2, BLUE, GRAY = "#1f1f1f", "#6b6b6b", "#257de0", "#8a8a8a"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "DejaVu Serif"], "font.size": 10.5})
fig, axes = plt.subplots(1, 3, figsize=(13, 4.4))
titles = {"sequential": "(a) Sequential", "repetitive": "(b) Repetitive", "mixed": "(c) Mixed"}
for ax, w in zip(axes, ["sequential", "repetitive", "mixed"]):
    R = [r for r in rows if r["workload"] == w and r["capacity_label"] == "5 MiB"]
    cust = sorted([r for r in R if r["policy"] == "custom"], key=lambda r: float(r["alpha"]))
    xs = [float(r["hit_ratio_percent"]) for r in cust]; ys = [float(r["byte_hit_ratio_percent"]) for r in cust]
    ax.plot(xs, ys, color=BLUE, linewidth=2, zorder=2)
    for r, x, y in zip(cust, xs, ys):
        a = float(r["alpha"])
        big = a in (0.75, 1.0)
        ax.scatter([x], [y], s=70 if big else 40, color=BLUE, edgecolor="white", linewidth=2, zorder=3)
        if a == 0.0:
            ax.annotate("α=0", (x, y), textcoords="offset points", xytext=(6, 6), fontsize=9, color=INK2)
        elif a == 0.75:
            ax.annotate("α=0.75", (x, y), textcoords="offset points", xytext=(-8, 9), ha="right",
                        fontsize=9.5, color=INK, fontweight="bold")
        elif a == 1.0:
            ax.annotate("α=1 (team)", (x, y), textcoords="offset points", xytext=(4, -15), ha="left",
                        fontsize=9, color=INK)
        elif a == 1.25:
            ax.annotate("1.25", (x, y), textcoords="offset points", xytext=(5, 4), fontsize=8.5, color=INK2)
    for p, name in [("fifo", "FIFO"), ("lru", "LRU"), ("lfu", "LFU")]:
        b = next(r for r in R if r["policy"] == p)
        x, y = float(b["hit_ratio_percent"]), float(b["byte_hit_ratio_percent"])
        ax.scatter([x], [y], s=55, marker="s", color=GRAY, edgecolor="white", linewidth=2, zorder=3)
        off, ha = ((-8, 4), "right") if p == "fifo" else ((6, -12), "left")
        ax.annotate(name, (x, y), textcoords="offset points", xytext=off, ha=ha, fontsize=9, color=INK2)
    ax.set_title(titles[w], loc="left", fontsize=12, color=INK)
    ax.set_xlabel("Request hit ratio (%)", color=INK2)
    ax.grid(color="#e9e9e9", linewidth=0.8); ax.set_axisbelow(True)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=INK2, length=0)
    ax.margins(x=0.12, y=0.15)
axes[0].set_ylabel("Byte-hit ratio (%)", color=INK2)
fig.tight_layout()
fig.savefig("results_alpha_study/alpha_tradeoff_5MiB.png", dpi=160)
