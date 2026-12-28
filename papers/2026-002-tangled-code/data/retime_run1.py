"""python retime.py PILOT_INPUT CHANGE10_INPUT WORKDIR
Times the three pilot versions and both versions after change 10. Order is shuffled in every round and every repetition is
saved. PILOT_INPUT is made by pilot/lab.py (work/bench.txt); CHANGE10_INPUT by evolution/tools/prep.py (data/L10/public/bench.in)."""
import csv, glob, json, math, os, random, statistics as S, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); IN1, IN2, W = map(os.path.abspath, sys.argv[1:4]); ROUNDS, REPS = 10, 30
os.environ.update(TMP=W, TEMP=W, TMPDIR=W, PATH=r'C:\msys64\ucrt64\bin;' + os.environ['PATH'])
V = {'pilot organized': ('pilot/v_organized', IN1), 'pilot tuned': ('pilot/v_tuned', IN1), 'pilot tangled': ('pilot/v_tangled', IN1),
     'change10 tuned': ('evolution/snapshots/A/L10', IN2), 'change10 tangled': ('evolution/snapshots/B/L10', IN2)}
exe = lambda k: os.path.join(W, k.replace(' ', '_') + '.exe')
for k, (d, _) in V.items(): subprocess.check_call(['gcc', '-std=gnu11', '-O3', '-march=native', '-flto=auto', '-o', exe(k), H + '/retime_run1.c'] + sorted(glob.glob(H + '/' + d + '/*.c')))
r = random.Random(20261228); rows = []; med = {k: [] for k in V}; best = {k: [] for k in V}; out = {}
for n in range(ROUNDS):
    order = list(V); r.shuffle(order)
    for k in order:
        t = [float(x) for x in subprocess.check_output([exe(k), V[k][1], W + '/o', str(REPS)]).split()]
        o = open(W + '/o', 'rb').read(); assert out.setdefault(V[k][1], o) == o, 'outputs differ'
        rows += [(n, k, i, x) for i, x in enumerate(t)]; med[k].append(S.median(t)); best[k].append(min(t))
csv.writer(open(H + '/retime.csv', 'w', newline='')).writerows([('round', 'version', 'rep', 'ms')] + rows)
R = {'rounds': ROUNDS, 'reps': REPS, 'outputs_identical': True, 'versions': {k: dict(median_of_round_medians=round(S.median(med[k]), 2), best=round(min(best[k]), 2)) for k in V}, 'change': {}}
for a, b in (('pilot organized', 'pilot tuned'), ('pilot tuned', 'pilot tangled'), ('change10 tuned', 'change10 tangled')):
    for name, D in (('medians', med), ('bests', best)):
        g = [math.log(y / x) for x, y in zip(D[a], D[b])]; m = S.mean(g); h = 2.262 * S.stdev(g) / math.sqrt(len(g))   # t, 9 df
        R['change'].setdefault('%s vs %s' % (b, a), {})[name] = ['%+.1f%%' % (100 * (math.exp(z) - 1)) for z in (m, m - h, m + h)]
json.dump(R, open(H + '/retime.json', 'w'), indent=1); print(json.dumps(R, indent=1))
