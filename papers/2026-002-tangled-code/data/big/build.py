"""python build.py SEED CHANNELS [CASES] : emit all forms, compile, fuzz against the reference."""
import hashlib, json, os, random, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import graph, emit_org, emit_tan
H = os.path.dirname(os.path.abspath(__file__)); BIN = r'C:\msys64\ucrt64\bin'
def forms(w):
    o = emit_org.Org(w).f; return {'organized': o, 'stripped': emit_org.strip(o), 'tangled': emit_tan.Tan(w).f}
def digest(files): return hashlib.sha1(repr(sorted((f, [l for l, _, _ in L]) for f, L in files.items())).encode()).hexdigest()
def write(d, files):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for f, L in files.items(): open(os.path.join(d, f), 'w', newline='\n').write('\n'.join(l for l, _, _ in L) + '\n')
def compile_(d, exe, opt):
    env = dict(os.environ); od = d + '.o'; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    env.update(TMP=od, TEMP=od, PATH=BIN + ';' + env['PATH']); src = [f for f in sorted(os.listdir(d)) if f.endswith('.c')]; gcc = BIN + r'\gcc.exe'
    def one(f): return subprocess.run([gcc, '-std=gnu11', '-c', *opt, '-I', d, os.path.join(d, f), '-o', os.path.join(od, f[:-2] + '.o')], env=env, stderr=subprocess.PIPE)
    with ThreadPoolExecutor(12) as x: R = list(x.map(one, src))
    for f, r in zip(src, R):
        if r.returncode: sys.exit('compile %s: %s' % (f, r.stderr.decode()[:1500]))
    warn = sum(r.stderr.count(b'warning:') for r in R)
    rsp = os.path.join(od, 'o.rsp'); open(rsp, 'w').write('\n'.join('"%s"' % os.path.join(od, f[:-2] + '.o').replace('\\', '/') for f in src))
    subprocess.check_call([gcc, '@' + rsp, '-o', exe], env=env); shutil.rmtree(od); return warn
W = None
def init(seed, n):
    global W; W = graph.Web(seed, n)
def edge(r, c, deep):
    """A value for channel c aimed at one of its limits, corrected for smoothing where possible."""
    us = W.units[c]; x = []
    for u in us: x += [u[k] for k in ('lo', 'hi', 'on', 'off', 'thr') if k in u]
    return r.choice(x) + r.choice([-1, 0, 0, 1])
def case(i):
    """Case i covers channels 3i, 3i+1, 3i+2 (wrapping), so n/3 cases touch every channel."""
    r = random.Random(i * 7919 + 5); ev = []
    for j in range(3):
        c = (3 * i + j) % W.n; up = sorted(W.upstream(c)); ch = up + [c] * 3 + sorted(W.down[c]); z = r.random(); part = []
        if z < .35: part = W.events(r, ch, r.choice([5, 30, 120, 250]))
        elif z < .75:
            for _ in range(r.choice([30, 120, 250])):
                d = r.choice(ch); part.append((d, edge(r, d, 0)) if r.random() < .6 else W.events(r, [d], 1)[0])
        else:       # long swings: reach wrap counts, sum limits and exact smoothed values
            for _ in range(r.choice([20, 40])):
                d = r.choice([c, c, c] + up); u = W.units[d][0]; v = r.choice([u['lo'], u['hi'], u['hi'], edge(r, d, 0)]); part += [(d, v)] * r.randint(1, 14)
                if up: q = r.choice(up); part += [(q, r.choice([W.units[q][0]['lo'], W.units[q][0]['hi']]))] * r.randint(1, 4)
        ev += part
    if i % 4 == 0: r.shuffle(ev)
    if i % 10 == 0: ev = [(c, r.choice([-99999, 99999, 0, -1, v])) for c, v in ev]
    return ev, W.run(ev)
if __name__ == '__main__':
    seed, n = int(sys.argv[1]), int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else max(1000, -(-n // 3))
    t0 = time.time(); w = graph.Web(seed, n); D = os.path.join(H, 'out', 's%d_n%d' % (seed, n)); os.makedirs(D, exist_ok=True); F = forms(w)
    todo = []
    for k, f in F.items():
        h = os.path.join(D, k + '.sha'); x = digest(f)
        if not (os.path.exists(h) and open(h).read() == x and os.path.exists(os.path.join(D, k + '.exe'))): write(os.path.join(D, k), f); todo.append((k, h, x))
    print('emitted in %.0f s' % (time.time() - t0))
    for k, f in F.items():
        b = sum(len(l) + 1 for L in f.values() for l, _, _ in L); print('%-10s %5d files %9d bytes  ~%d K tokens (2.5 bytes each)' % (k, len(f), b, b / 2500))
    trap = ['-fsanitize=undefined', '-fsanitize-undefined-trap-on-error'] if n <= 1500 else []
    for k, h, x in todo:
        print(k, 'compiled, warnings:', compile_(os.path.join(D, k), os.path.join(D, k + '.exe'), [('-O1' if n <= 1500 else '-O0'), '-Wall', '-Wno-parentheses', *trap])); open(h, 'w').write(x)
    with Pool(12, init, (seed, n)) as p: C = p.map(case, range(N), chunksize=10)
    inp = graph.text([e for e, _ in C]).encode(); exp = ''.join(''.join('%d %d %d\n' % x for x in a) + '.\n' for _, a in C).encode()
    hit = {c for _, a in C for c, _, _ in a}; nz = {c for _, a in C for c, x, _ in a if x}; fl = {c for _, a in C for c, _, y in a if y}
    print('%d cases, %d events; channels exercised %d/%d, primary ever nonzero %d, secondary ever nonzero %d' % (N, sum(len(e) for e, _ in C), len(hit), n, len(nz), len(fl)))
    for k in F:
        p = subprocess.run([os.path.join(D, k + '.exe')], input=inp, stdout=subprocess.PIPE); got = p.stdout.replace(b'\r', b'')
        if got == exp: print(k, 'MATCHES the reference on all', N)
        else:
            A, B = got.split(b'.\n'), exp.split(b'.\n'); bad = [i for i in range(len(B)) if i >= len(A) or A[i] != B[i]]; print(k, 'exit', p.returncode, 'MISMATCH in %d cases, first %d' % (len(bad), bad[0]))
    print('total %.0f s' % (time.time() - t0))
