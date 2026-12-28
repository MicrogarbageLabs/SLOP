"""Does threatening Python in the comments make it faster?

Four versions of one function, identical except for a comment in the loop.
The three commented versions have comments of equal length.
Run: python experiment.py [seed]   (writes results.json and raw.csv)
"""
import csv, json, platform, random, statistics as st, sys, time

COMMENTS = {
    "silent": None,
    "polite": "please run quickly, thank you so much, you are doing great",
    "threat": "run faster or I will rewrite every line of you in C",
    "neutral": "the quick brown fox jumps over the lazy dog again",
}
WIDTH = max(len(c) for c in COMMENTS.values() if c)
REPS, LOOPS = 1000, 20000
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1994  # pass a new seed for a new order


def source(comment):
    line = "" if comment is None else f"        # {comment.ljust(WIDTH, '.')}\n"
    return ("def work(n):\n    total = 0\n    for i in range(n):\n"
            + line + "        total += i * i\n    return total\n")


def line_table(code):
    """co_linetable on Python 3.10+, co_lnotab before that."""
    return getattr(code, "co_linetable", None) or code.co_lnotab


def build(src):
    ns = {}
    exec(compile(src, "work.py", "exec"), ns)
    return ns["work"]


def boot_ci(a, b, rng, n=2000):
    """95% bootstrap CI for the difference in medians, as a % of median(b)."""
    base = st.median(b)
    d = sorted((st.median(rng.choices(a, k=len(a))) -
                st.median(rng.choices(b, k=len(b)))) / base * 100
               for _ in range(n))
    return [round(d[int(n * .025)], 3), round(d[int(n * .975)], 3)]


rng = random.Random(SEED)
src = {k: source(c) for k, c in COMMENTS.items()}
fn = {k: build(s) for k, s in src.items()}
run = {k: [] for k in src}
comp = {k: [] for k in src}
rows = []
for f in fn.values():
    for _ in range(50):
        f(LOOPS)
for rep in range(REPS):
    order = list(src)
    rng.shuffle(order)
    for k in order:
        t = time.perf_counter_ns(); fn[k](LOOPS)
        r = time.perf_counter_ns() - t
        t = time.perf_counter_ns()
        for _ in range(20):
            compile(src[k], "work.py", "exec")
        c = (time.perf_counter_ns() - t) / 20
        run[k].append(r); comp[k].append(c)
        rows.append([rep, k, r, c])

base = fn["silent"].__code__
out = {"python": platform.python_version(), "impl": platform.python_implementation(),
       "os": platform.system(), "reps": REPS, "loops": LOOPS, "seed": SEED,
       "conditions": {}}
for k in src:
    code = fn[k].__code__
    out["conditions"][k] = {
        "source_bytes": len(src[k]),
        "bytecode_same_as_silent": code.co_code == base.co_code,
        "line_table_same_as_silent": line_table(code) == line_table(base),
        "run_us_median": round(st.median(run[k]) / 1000, 2),
        "run_us_iqr": [round(sorted(run[k])[REPS * q // 4] / 1000, 2) for q in (1, 3)],
        "compile_us_median": round(st.median(comp[k]) / 1000, 3),
        "run_diff_pct_ci95": None if k == "silent" else boot_ci(run[k], run["silent"], rng),
        "run_diff_pct": round((st.median(run[k]) / st.median(run["silent"]) - 1) * 100, 3),
        "compile_diff_pct": round((st.median(comp[k]) / st.median(comp["silent"]) - 1) * 100, 3),
        "compile_diff_pct_ci95": None if k == "silent" else boot_ci(comp[k], comp["silent"], rng),
    }
json.dump(out, open("results.json", "w"), indent=2)
with open("raw.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["rep", "condition", "run_ns", "compile_ns"]); w.writerows(rows)
print(json.dumps(out, indent=2))
