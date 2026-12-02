# Policy experiments

Two experiments that use our simulator to examine the custom policy's
trade-offs. The full write-up is `Policy_Experiments_Report.pdf`.
Running the unmodified simulator on the original traces reproduces
`results/experiment_summary.csv` exactly.

1. **Mixed workload without the videos** (`01_video_experiment/`, 48 runs).
   The two videos are larger than every tested cache. They are 7.8% of the
   mixed workload's requests but 92.8% of its bytes, and they hold every
   policy's byte-hit ratio near 5%. Without them, byte-hit ratios rise to
   68–72%; the custom policy keeps the highest hit ratio but has the lowest
   byte-hit ratio and about 13% more origin traffic than FIFO.

2. **Size bias in the custom policy** (`02_alpha_study/`, 76 runs). The score
   uses latency / size^alpha instead of latency / size. Alpha = 1 is our
   submitted policy. At alpha = 0.75 the policy beats FIFO, LRU and LFU on hit
   ratio, byte-hit ratio, mean response time and origin traffic in all three
   workloads at 5 MiB. `custom_policy_alpha.c` is a separate file and does not
   replace our `custom_policy.c`; `custom_policy_alpha.patch` shows the change.

## Reproducing

From the project root, after `make`:

    python3 policy_experiments/01_video_experiment/run_video_experiment.py
    python3 policy_experiments/01_video_experiment/make_chart.py

This creates `requests_mixed_no_video.csv` and `results_video_experiment/`.

For experiment 2, build a copy of the simulator with the alpha version of the
custom policy (the submitted code stays unchanged):

    mkdir -p /tmp/alpha_build
    cp *.c *.h Makefile resources.csv requests_*.csv /tmp/alpha_build/
    cp policy_experiments/02_alpha_study/custom_policy_alpha.c /tmp/alpha_build/custom_policy.c
    cp policy_experiments/02_alpha_study/*.py /tmp/alpha_build/
    cd /tmp/alpha_build
    make clean && make LDLIBS=-lm
    python3 run_alpha_study.py
    python3 make_alpha_chart.py

Each experiment takes a few seconds. Charts require matplotlib.
