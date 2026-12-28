"""Does the fuzz notice damage? Change one number at a time in the tangled code of a small program."""
import os, random, re, shutil, sys
import subprocess, build, graph
seed, n = 1, 30; D = os.path.join(build.H, 'out', 's1_n30'); build.init(seed, n)
C = [build.case(i) for i in range(1000)]; inp = graph.text([e for e, _ in C]).encode()
exp = ''.join(''.join('%d %d %d\n' % x for x in a) + '.\n' for _, a in C).encode(); r = random.Random(3)
src = open(D + '/tangled/t00.c').read(); spots = [m for m in re.finditer(r'(?<![\w>])\d+(?!\w)', src)]; miss = []
def one(t):
    m = picks[t]; d = os.path.join(D, 'mut%d' % t); shutil.copytree(D + '/tangled', d)
    open(d + '/t00.c', 'w').write(src[:m.start()] + str(int(m[0]) + 1) + src[m.end():]); build.compile_(d, d + '.exe', ['-O1'])
    try: ok = subprocess.run([d + '.exe'], input=inp, stdout=subprocess.PIPE, timeout=20).stdout.replace(b'\r', b'') == exp
    except subprocess.TimeoutExpired: ok = False
    shutil.rmtree(d); os.remove(d + '.exe'); return src[max(0, m.start() - 40):m.start()] + '<<' + m[0] + '>>' + src[m.end():m.end() + 20] if ok else None
for x in os.listdir(D):
    if x.startswith('mut'): shutil.rmtree(D + '/' + x, ignore_errors=True)
picks = [r.choice(spots) for _ in range(60)]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as x: miss = [q.replace('\n', ' ') for q in x.map(one, range(60)) if q]
print('caught %d/60' % (60 - len(miss))); print('\n'.join(miss))
