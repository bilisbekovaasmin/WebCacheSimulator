# Experiment part: Na Thy Tran
"""Extra experiment: how much do the oversized videos hold back each policy?

Builds a copy of the mixed workload without the video requests, runs all four
policies on both traces at six cache capacities with the team's cache_sim,
and writes a summary CSV and two charts.

Usage (from a folder containing cache_sim, resources.csv, requests_mixed.csv):
    python3 run_video_experiment.py
"""
import csv
import subprocess
from pathlib import Path

POLICIES = ["fifo", "lru", "lfu", "custom"]
CAPACITIES = [("100 KiB", 102400), ("500 KiB", 512000), ("1 MiB", 1048576),
              ("2 MiB", 2097152), ("5 MiB", 5242880), ("10 MiB", 10485760)]
OUT = Path("results_video_experiment")


def build_no_video_trace():
    """Copy requests_mixed.csv, dropping every request for a video/mp4 resource."""
    resources = {(r["scheme"], r["host"], r["path"]): r
                 for r in csv.DictReader(open("resources.csv", newline=""))}
    kept = removed = 0
    with open("requests_mixed.csv", newline="") as src, \
         open("requests_mixed_no_video.csv", "w", newline="") as dst:
        reader = csv.DictReader(src)
        writer = csv.DictWriter(dst, fieldnames=reader.fieldnames)
        writer.writeheader()
        for row in reader:
            info = resources[(row["scheme"], row["host"], row["path"])]
            if info["content_type"] == "video/mp4":
                removed += 1
            else:
                writer.writerow(row)
                kept += 1
    return kept, removed


def run(trace, capacity, policy):
    metrics = OUT / "runs" / f"{Path(trace).stem}_{capacity}_{policy}.csv"
    subprocess.run(["./cache_sim", "simulate", "resources.csv", trace,
                    str(capacity), policy, "-", str(metrics)],
                   check=True, stdout=subprocess.DEVNULL)
    with open(metrics, newline="") as f:
        return next(r for r in csv.DictReader(f) if r["client_id"] == "OVERALL")


def main():
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    kept, removed = build_no_video_trace()
    print(f"no-video trace: kept {kept} requests, removed {removed} video requests")

    rows = []
    for trace, label in [("requests_mixed.csv", "mixed (original)"),
                         ("requests_mixed_no_video.csv", "mixed without videos")]:
        for cap_label, cap in CAPACITIES:
            for policy in POLICIES:
                m = run(trace, cap, policy)
                rows.append({"workload": label, "capacity_label": cap_label,
                             "capacity_bytes": cap, "policy": policy,
                             **{k: m[k] for k in m if k != "client_id"}})

    fields = list(rows[0].keys())
    with open(OUT / "video_experiment_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} runs to {OUT / 'video_experiment_summary.csv'}")


if __name__ == "__main__":
    main()
