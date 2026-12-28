"""python factors.py WORKDIR : one kind of unusual line at a time, added to otherwise clean input.
Needs the builds that retime.py leaves in WORKDIR. Two seeds, rounds alternate between them, order shuffled."""
import csv, json, math, os, random, statistics as S, subprocess, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); N, ROUNDS, REPS = 200000, 16, 8
CASES = [('clean', 0)] + [(k, p) for k in ('late', 'malformed', 'checksum', 'range', 'negative', 'reset') for p in (.1, .3)]
def make(a):
    prog, i, seed = a; kind, share = CASES[i]; r = random.Random(seed); clk = {}; L = []; top = 256 if prog == 'pilot' else 1024
    for _ in range(N):
        s = r.randrange(top); k = r.choice('TPH'); odd = r.random() < share
        v = {'T': r.randrange(700, 1050), 'P': r.randrange(9000, 11000), 'H': r.randrange(0, 1001)}[k]
        old = clk.get(s, 500000000); t = old + r.randrange(1, 50)
        if odd and kind == 'late': t = old - r.randrange(1, 1000)          # a line for a new sensor is accepted
        elif odd and kind == 'reset': t = max(0, old - r.randrange(1000001, 1001000)); clk[s] = t
        elif not (odd and kind in ('malformed', 'checksum', 'range')): clk[s] = t
        if odd and kind == 'range': k = 'H'; v = r.randrange(1001, 2000)
        if odd and kind == 'negative': k = 'T'; v = -r.randrange(1, 400)   # valid, just unusual
        b = '%d,%d,%s,%d' % (t, s, k, v); x = 0
        if odd and kind == 'malformed': b = r.choice([b.replace(k, 'X'), b + ' ', b.replace(',', ',,', 1), b + ',1'])
        for c in b.encode(): x ^= c
        if odd and kind == 'checksum': x ^= r.randrange(1, 256)
        L.append('%s,%02x' % (b, x))
    open(W + '/fa_%s_%d_%d' % a, 'w', newline='').write('\n'.join(L) + '\n')
if __name__ == '__main__':
    P = ('pilot', 'change10'); A = [(p, i) for p in P for i in range(len(CASES))]
    with Pool(6) as pool: pool.map(make, [a + (s,) for a in A for s in (701, 702)], chunksize=1)
    r = random.Random(9); rows = []; D = {}; tail = {}; out = []
    for n in range(ROUNDS):
        for p, i in r.sample(A, len(A)):
            o = {}
            for v in r.sample(['tuned', 'tangled'], 2):
                t = [float(x) for x in subprocess.check_output([W + '/%s_%s.exe' % (p, v), W + '/fa_%s_%d_%d' % (p, i, 701 + n % 2), W + '/fo', str(REPS)]).split()]
                o[v] = open(W + '/fo', 'rb').read(); D.setdefault((p, i, v), []).append(S.median(t)); rows += [(p,) + CASES[i] + (n, v, k, x) for k, x in enumerate(t)]
            assert o['tuned'] == o['tangled']; tail[p, i] = o['tuned'].decode().strip().split('\n')[-1]
    csv.writer(open(H + '/factors.csv', 'w', newline='')).writerows([('program', 'kind', 'share', 'round', 'version', 'rep', 'ms')] + rows)
    for p, i in A:
        g = [math.log(y / x) for x, y in zip(D[p, i, 'tuned'], D[p, i, 'tangled'])]; c = S.mean(g); h = 2.131 * S.stdev(g) / 4   # t, 15 df
        q = dict(program=p, kind=CASES[i][0], share=CASES[i][1], tuned_ms=round(S.median(D[p, i, 'tuned']), 2), tangled_ms=round(S.median(D[p, i, 'tangled']), 2), change=['%+.1f%%' % (100 * (math.exp(z) - 1)) for z in (c, c - h, c + h)], summary=tail[p, i]); out.append(q)
        print(p, q['kind'], q['share'], q['tuned_ms'], q['tangled_ms'], q['change'], '|', q['summary'])
    json.dump(out, open(H + '/factors.json', 'w'), indent=1)
