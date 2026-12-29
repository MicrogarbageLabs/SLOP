# Data and scripts for 2026-004

| File | What it is |
|---|---|
| `donut.py` | The donut: the 768-cell solver and the z-transform versions |
| `experiments.py` | Runs everything in the paper and writes `results/` |
| `figures.py` | Draws `../figures/` from `results/` |
| `results/summary.json` | Every number quoted in the paper |
| `results/*.csv` | The curves |

Needs Python 3.7 or later and NumPy (we used 1.21.1). It takes about half a minute.

    python experiments.py
    python figures.py
