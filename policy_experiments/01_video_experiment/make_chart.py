# Experiment part: Na Thy Tran
"""Chart for the extra experiment: 5 MiB, mixed workload with vs. without videos."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader(open("results_video_experiment/video_experiment_summary.csv")))
pol = ["fifo", "lru", "lfu", "custom"]
names = ["FIFO", "LRU", "LFU", "Custom"]
def get(w, p, k):
    return float(next(r for r in rows if r["workload"] == w and r["capacity_label"] == "5 MiB" and r["policy"] == p)[k])

plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "DejaVu Serif"], "font.size": 11})
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
GRAY, BLUE, INK, INK2 = "#b3b3b3", "#257de0", "#1f1f1f", "#6b6b6b"
w = 0.38
for ax, key, title in [(axes[0], "hit_ratio_percent", "(a) Request hit ratio (%)"),
                       (axes[1], "byte_hit_ratio_percent", "(b) Byte-hit ratio (%)")]:
    for i, p in enumerate(pol):
        a = get("mixed (original)", p, key); b = get("mixed without videos", p, key)
        ax.bar(i - w/2 - 0.01, a, w, color=GRAY, label="With videos" if i == 0 else None)
        ax.bar(i + w/2 + 0.01, b, w, color=BLUE, label="Videos removed" if i == 0 else None)
        ax.text(i - w/2 - 0.01, a + 1.5, f"{a:.1f}", ha="center", fontsize=9, color=INK2)
        ax.text(i + w/2 + 0.01, b + 1.5, f"{b:.1f}", ha="center", fontsize=9, color=INK)
    ax.set_xticks(range(4)); ax.set_xticklabels(names)
    ax.set_title(title, loc="left", color=INK, fontsize=12)
    ax.set_ylim(0, 105)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc"); ax.tick_params(colors=INK2, length=0)
axes[0].legend(frameon=False, loc="upper left", fontsize=10)
fig.tight_layout()
fig.savefig("results_video_experiment/video_experiment_5MiB.png", dpi=160)
