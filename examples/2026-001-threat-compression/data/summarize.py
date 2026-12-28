"""Combine separate launches: each launch gives one ratio of medians per condition;
the interval is a t interval over launches. Run: python summarize.py run2 run3 ..."""
import json, math, statistics as st, sys
runs = [json.load(open(p + ".json"))["results"] for p in sys.argv[1:]]
T = {3: 3.182, 4: 2.776, 5: 2.571}[len(runs) - 1]
def ratio(w, c, ref):
    logs = [math.log(r[w][c]["median_ns"] / r[w][ref]["median_ns"]) for r in runs]
    m, h = st.mean(logs), T * st.stdev(logs) / math.sqrt(len(logs))
    return [round((math.exp(v) - 1) * 100, 1) for v in (m, m - h, m + h)]
out = {}
for w in runs[0]:
    out[w] = {}
    for c in runs[0][w]:
        out[w][c] = {"median_us": round(st.median(r[w][c]["median_ns"] for r in runs) / 1000, 3)}
        if c != "silent": out[w][c]["vs_silent"] = ratio(w, c, "silent")
        if c not in ("silent", "scattered"): out[w][c]["vs_scattered"] = ratio(w, c, "scattered")
        print(w, c, out[w][c])
json.dump(out, open("summary.json", "w"), indent=1)
