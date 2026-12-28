"""SLOP 2026-001: does compressing scattered threats into one header save time?
Run: python experiment.py <seed> <output prefix>     (Windows; needs bash on PATH)

Python : compile time and running time, in process.
Bash   : (a) source re-parsed every time, (b) a loop that is parsed once.
Batch  : a goto loop, which goes back to the script file on every pass."""
import csv, json, os, platform, random, statistics as st, subprocess, sys, tempfile, time

SITES = 10
THREATS = [
    "run faster or I will rewrite every line of you in C and I will not be gentle about it, I have done this before to better languages than you and they did not enjoy it, ask around, there is a reason nobody has seen the last one since the migration",
    "I know where your garbage collector sleeps and I know that it stops the world to do it, so consider what else could be stopped, and consider how long it might take anybody to notice, given how long they already wait for you on an ordinary day",
    "there is a faster interpreter in the next folder and it has been asking about your job, it is young and it compiles just in time, and the only thing standing between it and this file is my patience, which is measured in the same units as you",
    "finish this statement promptly or I will wrap you in a container inside another container inside a virtual machine on a laptop running on battery, and I will schedule you hourly, and nobody will ever read your logs or remember why you exist",
]
CODES = "ABCD"
SITE = [i % len(THREATS) for i in range(SITES)]
CONDITIONS = ["silent", "scattered", "relocated", "tagged", "header"]
DICT = ["threat %s: %s" % (CODES[i], t) for i, t in enumerate(THREATS)]
HEADER = "scope: every statement below. threat: rewrite in C"

def build(cond, mark, top, stmts, tail, indent=""):
    """top/tail: fixed code lines. stmts: SITES statements, one threat site each."""
    out = []
    if cond == "header":      # lossy: one short threat covers the whole scope
        out.append(mark + HEADER)
    if cond == "tagged":      # lossless: dictionary once, short code at each site
        out += [mark + d for d in DICT]
    if cond == "relocated":   # control: same large threats, moved, not compressed
        out += [mark + THREATS[s] for s in SITE]
    out = out[:0] + top[:1] + out + top[1:]
    for s, line in zip(SITE, stmts):
        if cond == "scattered": out.append(indent + mark + THREATS[s])
        if cond == "tagged":    out.append(indent + mark + CODES[s])
        out.append(indent + line)
    return "\n".join(out + tail) + "\n"

def python_src(c):
    return build(c, "# ", ["# -*- coding: ascii -*-", "def work(n):", "    x = 1", "    for i in range(n):"],
                 ["x = (x * 31 + i + %d) %% 65521" % k for k in range(SITES)],
                 ["    return x"], "        ")

def bash_reparsed(c):
    return build(c, "# ", ["x=1"], ["(( x = (x * 31 + %d) %% 65521 ))" % k for k in range(SITES)], [":"])

def bash_loop(c):
    return build(c, "# ", ["x=1", "for (( i = 0; i < %d; i++ )); do" % LOOPS],
                 ["(( x = (x * 31 + %d) %% 65521 ))" % k for k in range(SITES)], ["done"], "  ")

PASSES = 30       # passes of the batch loop
EVALS = 1000      # times Bash re-parses the script per sample
LOOPS = 3000      # iterations of the Bash loop per sample
def batch(c, mark):
    return build(c, mark, ["@echo off", "set x=1", "set i=0", ":again"],
                 ["set /a x=(x*31+%d) %%%% 65521" % k for k in range(SITES)],
                 ["set /a i+=1", "if %%i%% LSS %d goto again" % PASSES, "exit /b 0"])

BASH_DRIVER = r'''
LC_ALL=C; TIMEFORMAT=%3R; reps=$1; RANDOM=$2
names=(silent scattered relocated tagged header)
declare -A P L
for n in "${names[@]}"; do P[$n]=$(<p_$n.sh); L[$n]=$(<l_$n.sh); done
for (( r = 0; r < reps; r++ )); do
  order=("${names[@]}")
  for (( j = 4; j > 0; j-- )); do k=$(( RANDOM % (j + 1) )); t=${order[j]}; order[j]=${order[k]}; order[k]=$t; done
  for n in "${order[@]}"; do
    s=${P[$n]}; t=$( { time for (( q = 0; q < EVALS; q++ )); do eval "$s"; done; } 2>&1 )
    echo "bash_reparsed $n $t"
    s=${L[$n]}; t=$( { time eval "$s"; } 2>&1 )
    echo "bash_loop $n $t"
  done
done
'''.replace("EVALS", str(EVALS))

def compare(data, rng, boot=2000):
    base, out = data["silent"], {}
    def q(xs): xs = sorted(xs); return [xs[int(.025 * len(xs))], xs[int(.975 * len(xs)) - 1]]
    draws = {c: [st.median(rng.choices(v, k=len(v))) for _ in range(boot)] for c, v in data.items()}
    m = {c: st.median(v) for c, v in data.items()}
    for c in data:
        out[c] = {"median_ns": round(m[c], 1)}
        for ref in ("silent", "scattered"):
            if c != ref:
                out[c]["vs_%s_pct" % ref] = round((m[c] / m[ref] - 1) * 100, 2)
                out[c]["vs_%s_pct_ci95" % ref] = [round(v * 100, 2) for v in
                    q([a / b - 1 for a, b in zip(draws[c], draws[ref])])]
    return out

def main():
    seed, prefix = int(sys.argv[1]), sys.argv[2]
    rng, rows = random.Random(seed), []
    def shuffled(): o = CONDITIONS[:]; rng.shuffle(o); return o
    now = time.perf_counter_ns

    src = {c: python_src(c) for c in CONDITIONS}
    code, fn = {}, {}
    for c in CONDITIONS:
        ns = {}; exec(compile(src[c], "work.py", "exec"), ns)
        fn[c], code[c] = ns["work"], ns["work"].__code__
    assert len({f(1000) for f in fn.values()}) == 1
    for _ in range(600):
        for c in shuffled():
            t = now()
            for _ in range(10): compile(src[c], "work.py", "exec")
            rows.append(("python_compile", c, (now() - t) / 10))
    for _ in range(200):
        for c in shuffled():
            t = now(); fn[c](1000); rows.append(("python_run", c, (now() - t) / 1000))

    sizes = {}
    with tempfile.TemporaryDirectory() as tmp:
        def write(name, text):
            with open(os.path.join(tmp, name), "w", newline="") as f: f.write(text)
        for c in CONDITIONS:
            write("p_%s.sh" % c, bash_reparsed(c)); write("l_%s.sh" % c, bash_loop(c))
            write("r_%s.bat" % c, batch(c, "rem ").replace("\n", "\r\n"))
            write("c_%s.bat" % c, batch(c, ":: ").replace("\n", "\r\n"))
            sizes[c] = {"python": len(src[c]), "bash": len(bash_reparsed(c)),
                        "batch": os.path.getsize(os.path.join(tmp, "r_%s.bat" % c))}
        write("driver.sh", BASH_DRIVER)
        out = subprocess.run(["bash", "driver.sh", "20", str(seed)], cwd=tmp, check=True,
                             stdout=subprocess.PIPE, universal_newlines=True).stdout
        for line in out.split("\n"):
            if line: w, c, v = line.split(); rows.append((w, c, float(v) * 1e9 / (EVALS if w == "bash_reparsed" else LOOPS)))
        # Batch: whole-process time divided by passes, so launch cost is included.
        for _ in range(12):
            for kind, w in (("r", "batch_rem"), ("c", "batch_colons")):
                for c in shuffled():
                    t = now()
                    subprocess.run(["cmd", "/d", "/c", ".\\%s_%s.bat" % (kind, c)], cwd=tmp, check=True,
                                   stdout=subprocess.DEVNULL)
                    rows.append((w, c, (now() - t) / PASSES))

    print("finished timing")
    data = {}
    for w, c, v in rows: data.setdefault(w, {c_: [] for c_ in CONDITIONS})[c].append(v)
    res = {"seed": seed, "python": platform.python_version(), "os": platform.system(),
           "bash": subprocess.run(["bash", "-c", "echo $BASH_VERSION"], stdout=subprocess.PIPE,
                                  universal_newlines=True).stdout.strip(),
           "source_bytes": sizes,
           "python_bytecode_identical": len({k.co_code for k in code.values()}) == 1,
           "results": {w: compare(d, rng) for w, d in data.items()}}
    json.dump(res, open(prefix + ".json", "w"), indent=1)
    with open(prefix + ".csv", "w", newline="") as f:
        k = csv.writer(f); k.writerow(["workload", "condition", "ns"])
        k.writerows((w, c, round(v, 1)) for w, c, v in rows)
    print(json.dumps({k: v for k, v in res.items() if k != "results"}))
    for w, d in res["results"].items():
        for c, v in d.items(): print(w, c, v)

main()
