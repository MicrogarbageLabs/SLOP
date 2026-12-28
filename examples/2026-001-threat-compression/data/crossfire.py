"""Referee's reruns of the claims disputed in the Review Crossfire.
Run: python crossfire.py <seed> <output prefix>, then: python crossfire.py summary <prefix> ..."""
import csv, json, math, os, random, statistics as st, subprocess, sys, tempfile, time
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "experiment.py")).read()
exec(src[:src.index("BASH_DRIVER")])            # build(), THREATS, SITE and the script makers
LONG = [THREATS[s] for s in SITE]

DRIVER = r'''
LC_ALL=C; TIMEFORMAT=%3R; RANDOM=$1; declare -A S
names=(silent scattered header bottom)
for n in "${names[@]}"; do S[$n]=$(<$n.sh); done
f() { eval "$s"; }
cells=(); for n in "${names[@]}"; do cells+=("eval $n" "source $n"); done
for (( r = 0; r < 15; r++ )); do
  for (( j = 7; j > 0; j-- )); do k=$(( RANDOM % (j + 1) )); t=${cells[j]}; cells[j]=${cells[k]}; cells[k]=$t; done
  for c in "${cells[@]}"; do
    n=${c#* }; s=${S[$n]}
    if [[ $c == eval* ]]; then t=$( { time for (( q = 0; q < 300; q++ )); do f; done; } 2>&1 )
    else t=$( { time for (( q = 0; q < 300; q++ )); do . ./$n.sh; done; } 2>&1 ); fi
    echo "bash_$c $t"
  done
done
'''

def bat(passes, top=(), loop=None, bottom=()):
    out = ["@echo off", "set x=1", "set i=0"] + ["rem " + t for t in top] + [":again"]
    for k in range(SITES):
        if loop: out.append("rem " + loop)
        out.append("set /a x=(x*31+%d) %%%% 65521" % k)
    out += ["set /a i+=1", "if %%i%% LSS %d goto again" % passes, "exit /b 0"] + ["rem " + t for t in bottom]
    return "\r\n".join(out) + "\r\n"

def launch(seed, prefix):
    rng, rows, now = random.Random(seed), [], time.perf_counter_ns
    py = {c: python_src(c) for c in ("silent", "scattered", "header")}
    py["bottom"] = py["silent"] + "".join("    # " + t + "\n" for t in LONG)
    for _ in range(300):
        for c in rng.sample(list(py), 4):
            t = now()
            for _ in range(5): compile(py[c], "work.py", "exec")
            rows.append(("python_compile", c, (now() - t) / 5))
    B = {}
    for c, kw in {"silent": {}, "loop_1": {"loop": "B"}, "loop_240": {"loop": THREATS[3]},
                  "loop_8000": {"loop": (THREATS[3] + " ") * 33}}.items(): B["batch_length", c] = bat(30, **kw)
    many = LONG * 100
    for c, kw in {"silent": {}, "top_10": {"top": LONG}, "top_1000": {"top": many},
                  "bottom_1000": {"bottom": many}, "header": {"top": [HEADER]}}.items():
        for p in (1, 61): B["batch_%dpass" % p, c] = bat(p, **kw)
    with tempfile.TemporaryDirectory() as tmp:
        def write(n, s):
            with open(os.path.join(tmp, n), "w", newline="") as f: f.write(s)
        for c in ("silent", "scattered", "header"):
            write(c + ".sh", bash_reparsed(c)[:-2] + "return 0\n")
        write("bottom.sh", bash_reparsed("silent")[:-2] + "return 0\n" + "".join("# " + t + "\n" for t in LONG))
        write("driver.sh", DRIVER)
        out = subprocess.run(["bash", "driver.sh", str(seed)], cwd=tmp, check=True, stdout=subprocess.PIPE,
                             universal_newlines=True).stdout
        for line in out.strip().split("\n"):
            w, c, v = line.split(); rows.append((w, c, float(v) * 1e9 / 300))
        for (w, c), s in B.items(): write("%s_%s.bat" % (w, c), s)
        for _ in range(7):
            for w, c in rng.sample(list(B), len(B)):
                t = now()
                subprocess.run(["cmd", "/d", "/c", ".\\%s_%s.bat" % (w, c)], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
                rows.append((w, c, now() - t))
    with open(prefix + ".csv", "w", newline="") as f:
        k = csv.writer(f); k.writerow(["workload", "condition", "ns"]); k.writerows((w, c, round(v)) for w, c, v in rows)

def summary(prefixes):
    runs = []
    for p in prefixes:
        d = {}
        for r in csv.DictReader(open(p + ".csv")): d.setdefault((r["workload"], r["condition"]), []).append(float(r["ns"]))
        m = {k: st.median(v) for k, v in d.items()}
        for c in ("silent", "top_10", "top_1000", "bottom_1000", "header"):
            m["batch_slope", c] = (m["batch_61pass", c] - m["batch_1pass", c]) / 60
        runs.append(m)
    T = {5: 2.776, 1: 0}[len(runs)]
    def pct(w, a, b):
        x = [math.log(r[w, a] / r[w, b]) for r in runs]
        h = T * st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0
        return [round((math.exp(v) - 1) * 100, 1) for v in (st.mean(x), st.mean(x) - h, st.mean(x) + h)]
    res = {"median_us": {"%s %s" % k: round(st.median(r[k] for r in runs) / 1000, 1) for k in runs[0]}, "pct": {}}
    for w, a, b in [(w, a, "scattered") for w in ("bash_eval", "bash_source", "python_compile") for a in ("silent", "header", "bottom")] + \
            [("batch_length", a, "loop_1") for a in ("loop_240", "loop_8000")] + \
            [("batch_slope", a, "silent") for a in ("header", "top_10", "top_1000", "bottom_1000")]:
        res["pct"]["%s: %s vs %s" % (w, a, b)] = pct(w, a, b)
    for s in res.values():
        for k, v in s.items(): print(k, v)
    json.dump(res, open("crossfire_summary.json", "w"), indent=1)

if sys.argv[1] == "summary": summary(sys.argv[2:])
else: launch(int(sys.argv[1]), sys.argv[2])
