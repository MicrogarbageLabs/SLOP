"""Summarises results/*.csv into summary.json and prints the tables."""
import csv, glob, json, os
from collections import Counter, defaultdict
import fuzz

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = ["perfect", "wrong exit code", "wrong text", "nothing, exit 0", "nothing, error exit",
           "printed, then crashed", "crash", "hang", "rejected"]


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    m, h = p + z * z / (2 * n), z * (p * (1 - p) / n + z * z / (4 * n * n)) ** .5
    return round(100 * (m - h) / d, 2), round(100 * (m + h) / d, 2)


REAL = dict(l.split() for l in open(os.path.join(HERE, "syscalls.txt")))


def name(c):
    """Translate leftover numbers; numbers Linux never assigned are pooled."""
    if not c.startswith("#"):
        return c
    return REAL.get(c[1:], "(no such call)")


summary, refused, prints = {}, defaultdict(Counter), {}
for path in sorted(glob.glob(os.path.join(HERE, "results", "*.csv"))):
    exp, prog = os.path.basename(path)[:-4].split("_")
    groups = defaultdict(list)
    for r in csv.DictReader(open(path)):
        groups[int(r["bits_flipped"])].append(r)
        for c in {name(c.split(":")[0]) for c in r["refused_calls"].split()}:
            refused[prog][c] += 1                    # mutants, not calls
        if r["outcome"] == "wrong text":
            prints.setdefault(prog, Counter())[r["stdout"]] += 1
    for k, rows in sorted(groups.items()):
        c, n = Counter(r["outcome"] for r in rows), len(rows)
        key = "%s/%s" % (exp, prog) + ("/%d" % k if exp == "dose" else "")
        summary[key] = {"n": n, "counts": {x: c[x] for x in CLASSES if c[x]},
                        "perfect_pct": round(100 * c["perfect"] / n, 2),
                        "perfect_ci95": None if exp == "every" else wilson(c["perfect"], n),
                        "refused_mutants": sum(bool(r["refused_calls"]) for r in rows)}


def location(prog):
    """Where flips landed in Experiment 1, and how many of them broke something."""
    ran, _ = fuzz.trace(prog)
    d = fuzz.data
    phnum = fuzz.jail.struct.unpack_from("<H", d, 56)[0]
    headers = 64 + 56 * phnum
    code = [(o, o + n) for t, fl, o, _, _, n, _, _ in
            (fuzz.jail.struct.unpack_from("<IIQQQQQQ", d, 64 + 56 * i) for i in range(phnum))
            if t == 1 and fl & 1]
    out = {k: [0, 0] for k in ("headers", "code that ran", "code segment, never ran", "everything else")}
    name = os.path.join(HERE, "results", ("every" if prog == "asm" else "single") + "_%s.csv" % prog)
    for r in csv.DictReader(open(name)):
        o = int(r["bit"]) >> 3
        k = "headers" if o < headers else "code that ran" if o in ran else \
            "code segment, never ran" if prog != "asm" and any(a <= o < b for a, b in code) else "everything else"
        out[k][0] += r["outcome"] != "perfect"
        out[k][1] += 1
    return {k: {"broke": b, "flips": n} for k, (b, n) in out.items()}


if __name__ == "__main__":
    summary["location_of_breaking_flips"] = {p: location(p) for p in ("asm", "c", "rust", "cpp")}
summary["refused_calls_by_program"] = {p: dict(c.most_common()) for p, c in refused.items()}
if __name__ == "__main__":
    json.dump(summary, open(os.path.join(HERE, "summary.json"), "w", newline="\n"), indent=1)
    for k, v in summary.items():
        print(k, v if "/" not in k else (v["n"], v["perfect_pct"], v["perfect_ci95"], v["counts"], v["refused_mutants"]))
    for p, c in prints.items():
        print("==", p)
        for t, n in c.most_common(45):
            print(n, t)
