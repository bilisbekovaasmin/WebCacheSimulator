# Experiment part: Na Thy Tran
"""Improvement study: tune the size bias of the team's custom policy.

The custom score uses origin latency / size^alpha. alpha = 1 is the team's
original policy; smaller alpha gives less advantage to small files.
Runs alpha in ALPHAS on every workload at 5 MiB (plus FIFO/LRU/LFU as
baselines) and a capacity sweep for alpha = 0.5 and 1.0.
"""
import csv, os, subprocess
from pathlib import Path

ALPHAS = [0.0, 0.25, 0.5, 0.75, 1.0, 1.25]
WORKLOADS = {"sequential": "requests_sequential.csv", "repetitive": "requests_repetitive.csv",
             "mixed": "requests_mixed.csv", "mixed_no_video": "requests_mixed_no_video.csv"}
CAPS = [("100 KiB", 102400), ("500 KiB", 512000), ("1 MiB", 1048576),
        ("2 MiB", 2097152), ("5 MiB", 5242880), ("10 MiB", 10485760)]
OUT = Path("results_alpha_study"); (OUT / "runs").mkdir(parents=True, exist_ok=True)

def run(trace, cap, policy, alpha=None):
    tag = f"{Path(trace).stem}_{cap}_{policy}" + ("" if alpha is None else f"_a{alpha}")
    out = OUT / "runs" / f"{tag}.csv"
    env = dict(os.environ)
    if alpha is not None: env["CACHE_SIZE_ALPHA"] = str(alpha)
    subprocess.run(["./cache_sim", "simulate", "resources.csv", trace, str(cap), policy, "-", str(out)],
                   check=True, stdout=subprocess.DEVNULL, env=env)
    return next(r for r in csv.DictReader(open(out)) if r["client_id"] == "OVERALL")

rows = []
def add(w, cap_label, cap, policy, alpha, m):
    rows.append({"workload": w, "capacity_label": cap_label, "capacity_bytes": cap, "policy": policy,
                 "alpha": "" if alpha is None else alpha, **{k: v for k, v in m.items() if k != "client_id"}})

for w, trace in WORKLOADS.items():
    for p in ["fifo", "lru", "lfu"]:
        add(w, "5 MiB", 5242880, p, None, run(trace, 5242880, p))
    for a in ALPHAS:
        add(w, "5 MiB", 5242880, "custom", a, run(trace, 5242880, "custom", a))
    for cl, c in CAPS:
        if c == 5242880: continue
        for a in [0.5, 1.0]:
            add(w, cl, c, "custom", a, run(trace, c, "custom", a))

with open(OUT / "alpha_study_summary.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
print(f"wrote {len(rows)} runs")
