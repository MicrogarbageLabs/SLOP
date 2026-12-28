"""python sweep.py WORKDIR : how does the speed difference depend on how messy the input is?
Needs the four builds that retime.py leaves in WORKDIR. 'wide' spreads records over all sensors; the original generator
does that only below 0.1 messiness and uses four sensors above it. Two seeds, rounds alternate between them."""
import csv, json, math, os, random, re, statistics as S, subprocess, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); N, ROUNDS, REPS = 200000, 16, 8
CASES = [(0.0, 1), (.01, 1), (.02, 1), (.03, 1), (.05, 1), (.09, 1), (.2, 1), (.2, 0)]
def make(a):
    prog, i, seed = a; mess, wide = CASES[i]; f = W + '/sw_%s_%d_%d' % (prog, i, seed)
    src = open(H + ('/pilot/lab.py' if prog == 'pilot' else '/evolution/tools/model.py')).read()
    src = src[src.index('def line('):src.index('def main(' if prog == 'pilot' else 'def hidden(')]
    if wide: assert 'if mess<.1' in src; src = src.replace('if mess<.1', 'if True')
    ns = {'random': random}; exec(src, ns)
    d = ns['gen'](seed, N, mess) if prog == 'pilot' else ns['gen'](seed, N, mess, 10)
    open(f, 'wb').write(d); return f
if __name__ == '__main__':
    J = [(p, i, s) for p in ('pilot', 'change10') for i in range(len(CASES)) for s in (501, 502)]
    with Pool(6) as p: p.map(make, J, chunksize=1)
    r = random.Random(5); rows = []; D = {}; tail = {}
    for n in range(ROUNDS):
        for p, i in r.sample([(p, i) for p in ('pilot', 'change10') for i in range(len(CASES))], 2 * len(CASES)):
            f = W + '/sw_%s_%d_%d' % (p, i, 501 + n % 2); o = {}
            for v in r.sample(['tuned', 'tangled'], 2):
                t = [float(x) for x in subprocess.check_output([W + '/%s_%s.exe' % (p, v), f, W + '/so', str(REPS)]).split()]
                o[v] = open(W + '/so', 'rb').read(); D.setdefault((p, i, v), []).append(S.median(t)); rows += [(p,) + CASES[i] + (n, v, k, x) for k, x in enumerate(t)]
            assert o['tuned'] == o['tangled']; tail[p, i] = o['tuned'].decode().strip().split('\n')[-1]
    csv.writer(open(H + '/sweep.csv', 'w', newline='')).writerows([('program', 'messiness', 'all_sensors', 'round', 'version', 'rep', 'ms')] + rows); out = []
    for p in ('pilot', 'change10'):
        for i, (m, w) in enumerate(CASES):
            g = [math.log(y / x) for x, y in zip(D[p, i, 'tuned'], D[p, i, 'tangled'])]; c = S.mean(g); h = 2.131 * S.stdev(g) / math.sqrt(len(g))   # t, 15 df
            q = dict(program=p, messiness=m, all_sensors=bool(w), tuned_ms=round(S.median(D[p, i, 'tuned']), 2), tangled_ms=round(S.median(D[p, i, 'tangled']), 2), change=['%+.1f%%' % (100 * (math.exp(z) - 1)) for z in (c, c - h, c + h)], summary=tail[p, i][:150]); out.append(q)
            print(p, m, 'wide' if w else '4 sensors', q['tuned_ms'], q['tangled_ms'], q['change'], '|', q['summary'])
    json.dump(out, open(H + '/sweep.json', 'w'), indent=1)
