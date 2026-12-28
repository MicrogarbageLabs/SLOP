"""Follow-up ordered during the Royal Rumble: is the compile cost from having
a comment, or from its length? Run: python followup.py <output.json> [seed]"""
import json, random, statistics as st, sys, time

HEAD = "def work(n):\n    total = 0\n    for i in range(n):\n"
TAIL = "        total += i * i\n    return total\n"
SRC = {"silent": HEAD + TAIL}
for n in (0, 58, 250, 1000):
    SRC["comment_%d" % n] = HEAD + "        #" + "." * n + "\n" + TAIL
SRC["blank_line"] = HEAD + "\n" + TAIL
REPS, INNER = 3000, 20
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1994)
t_ = {k: [] for k in SRC}
for rep in range(REPS):
    order = list(SRC)
    rng.shuffle(order)
    for k in order:
        t = time.perf_counter_ns()
        for _ in range(INNER):
            compile(SRC[k], "work.py", "exec")
        t_[k].append((time.perf_counter_ns() - t) / INNER)
base = st.median(t_["silent"])
out = {"reps": REPS}
for k, v in t_.items():
    d = sorted(st.median(rng.choices(v, k=REPS)) - st.median(rng.choices(t_["silent"], k=REPS))
               for _ in range(500))
    out[k] = {"source_bytes": len(SRC[k]), "compile_us_median": round(st.median(v) / 1000, 3),
              "extra_ns": round(st.median(v) - base, 1),
              "extra_ns_ci95": None if k == "silent" else [round(d[12], 1), round(d[487], 1)]}
json.dump(out, open(sys.argv[1], "w"), indent=2)
for k, v in out.items(): print(k, v)
