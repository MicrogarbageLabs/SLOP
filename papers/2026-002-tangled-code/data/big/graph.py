"""Random rule web, its reference interpreter, and exact dependency sets.

A program has numbered channels. An event (channel, value) runs that channel's units in order.
Units may read units of channels one level below, and RESET units clear a unit one level above.
"""
import random
LEVELS = 6
VALUE = {'CLAMP', 'SMOOTH', 'SUM', 'MIX', 'SELECT', 'GATE', 'COUNT'}

def tq(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q

class Web:
    def __init__(self, seed, n):
        self.n = n; r = self.r = random.Random(seed)
        order = list(range(n)); r.shuffle(order)
        self.level = [0] * n; by = [[] for _ in range(LEVELS)]
        for i, c in enumerate(order):
            l = i * LEVELS // n; self.level[c] = l; by[l].append(c)
        self.units = [None] * n; self.rng = {}; self.val = [0] * n; self.flag = [0] * n; self.o2 = [0] * n
        self.ext = [[] for _ in range(n)]
        for l in range(LEVELS):
            for c in by[l]:
                k = 0 if l == 0 else 1 + (r.random() < .15)
                self.ext[c] = r.sample(by[l - 1], min(k, len(by[l - 1])))
                self.channel(c)
        self.cleared_by = {}
        for l in range(LEVELS - 1):
            free = by[l + 1][:]; r.shuffle(free)
            for c in by[l]:
                if free and r.random() < .2:
                    t = free.pop()
                    k = r.choice([i for i, u in enumerate(self.units[t]) if u['t'] in ('SMOOTH', 'SUM', 'GATE')] or [-1])
                    if k < 0: continue
                    self.cleared_by[t, k] = (c, len(self.units[c]))
                    self.units[c].append(dict(t='RESET', f=(c, self.flag[c]), target=(t, k)))
        self.by = by; self.prune()
        self.down = [set() for _ in range(n)]
        for c in range(n):
            for u in self.units[c]:
                for d, _ in self.operands(u):
                    if d != c: self.down[d].add(c)
                if u['t'] == 'RESET': self.down[c].add(u['target'][0])

    def prune(self):
        """Drop units that can never influence any printed number, then renumber the rest."""
        live = set(); todo = [(c, k) for c in range(self.n) for k in (self.val[c], self.o2[c])]
        while todo:
            x = todo.pop()
            if x in live: continue
            live.add(x); todo += self.operands(self.units[x[0]][x[1]])
            if x in self.cleared_by: todo.append(self.cleared_by[x])
        live |= {(c, 0) for c in range(self.n)}
        new = {(c, k): (c, i) for c in range(self.n) for i, k in enumerate(k for k in range(len(self.units[c])) if (c, k) in live)}
        self.dropped = sum(map(len, self.units)) - len(new)
        for c in range(self.n):
            self.units[c] = [u for k, u in enumerate(self.units[c]) if (c, k) in live]
            for u in self.units[c]:
                for f in ('src', 'a', 'b', 'f', 'mod', 'target'):
                    if u.get(f) is not None: u[f] = new[u[f]]
            self.val[c] = new[c, self.val[c]][1]; self.o2[c] = new[c, self.o2[c]][1]
            self.ext[c] = [e for e in self.ext[c] if any(o[0] == e for u in self.units[c] for o in self.operands(u))]
        self.cleared_by = {new[a]: new[b] for a, b in self.cleared_by.items() if a in new}
        self.rng = None

    def operands(self, u):
        return [u[k] for k in ('src', 'a', 'b', 'f', 'mod') if u.get(k) is not None]

    def channel(self, c):
        r = self.r; us = self.units[c] = []
        def add(t, _l, _h, **kw):
            us.append(dict(t=t, **kw)); self.rng[c, len(us) - 1] = (_l, _h); return (c, len(us) - 1)
        def latch(src, mod=None):
            lo, hi = self.rng[src]; w = max(hi - lo, 20)
            on = int(lo + w * r.uniform(.3, .65)); off = on - int(w * r.uniform(.05, .2)) - 1
            return add('LATCH', 0, 1, src=src, on=on, off=off, mod=mod, d=int(w * r.uniform(.08, .2)) + 1)
        def streak(src):
            lo, hi = self.rng[src]; return add('STREAK', 0, 1, src=src, thr=int(lo + (hi - lo) * r.uniform(.3, .6)), need=r.randint(2, 3))
        lo, hi = r.randint(-900, 0), r.randint(600, 3000)
        x = cur = add('CLAMP', lo, hi, lo=lo, hi=hi)
        if r.random() < .6: cur = add('SMOOTH', lo, hi, src=x, div=r.randint(2, 5))
        elif r.random() < .6: cur = add('SUM', 0, 3 * hi, src=x, lim=r.randint(4 * hi, 9 * hi))
        f = latch(cur); g = None
        z = r.random()
        if z < .35: g = streak(cur)
        elif z < .7: g = add('TIMER', 0, 1, f=f, dur=r.randint(1, 5))
        for e in self.ext[c]:
            ev, ef = (e, self.val[e]), (e, self.flag[e]); a, b = self.rng[cur], self.rng[ev]; z = r.random()
            if z < .4:
                q = r.choice([-2, -1, 1, 2, 3]); p = sorted((b[0] * q, b[1] * q))
                cur = add('MIX', a[0] + p[0], a[1] + p[1], a=cur, b=ev, q=q, lim=100000)
            elif z < .7: cur = add('SELECT', min(a[0], b[0]), max(a[1], b[1]), f=ef, a=cur, b=ev)
            else: cur = add('GATE', a[0], a[1], a=cur, f=ef, pol=int(r.random() < .7))
        mod = (g or f) if r.random() < .5 else None
        h = latch(cur, mod)
        n = add('COUNT', 0, 6, f=h, M=r.randint(4, 30))
        z = r.random()
        fin = h if z < .4 else add('TIMER', 0, 1, f=h, dur=r.randint(1, 5)) if z < .7 else streak(cur)
        z = r.random(); a = self.rng[cur]
        if z < .3: v = add('SMOOTH', a[0], a[1], src=cur, div=r.randint(2, 4))
        elif z < .5: v = add('SUM', a[0], a[1] * 2 + 50, src=cur, lim=r.randint(20000, 90000))
        elif z < .75: v = add('SELECT', min(a[0], lo), max(a[1], hi), f=fin, a=cur, b=x)
        else: v = add('MIX', a[0], a[1] + 60, a=cur, b=n, q=r.choice([-15, 10, 25]), lim=100000)
        self.val[c] = v[1]; self.flag[c] = fin[1]; self.o2[c] = r.choice([fin[1], n[1]])

    # ---- reference interpreter
    def run(self, events):
        s = {}; aux = {}; touched = set(); G = s.get
        for c, v in events:
            touched.add(c)
            for k, u in enumerate(self.units[c]):
                t = u['t']; me = (c, k)
                if t == 'CLAMP': s[me] = min(max(v, u['lo']), u['hi'])
                elif t == 'SMOOTH': o = G(me, 0); s[me] = o + tq(G(u['src'], 0) - o, u['div'])
                elif t == 'SUM': s[me] = min(max(G(me, 0) + G(u['src'], 0), -u['lim']), u['lim'])
                elif t == 'MIX': s[me] = min(max(G(u['a'], 0) + G(u['b'], 0) * u['q'], -u['lim']), u['lim'])
                elif t == 'SELECT': s[me] = G(u['a'], 0) if G(u['f'], 0) else G(u['b'], 0)
                elif t == 'GATE':
                    if G(u['f'], 0) == u['pol']: s[me] = G(u['a'], 0)
                elif t == 'LATCH':
                    x = G(u['src'], 0)
                    if G(me, 0): s[me] = int(x >= u['off'])
                    else: s[me] = int(x >= u['on'] + (u['d'] if u['mod'] and G(u['mod'], 0) else 0))
                elif t == 'STREAK':
                    aux[me] = min(aux.get(me, 0) + 1, u['need']) if G(u['src'], 0) >= u['thr'] else 0
                    s[me] = int(aux[me] == u['need'])
                elif t == 'TIMER':
                    aux[me] = u['dur'] if G(u['f'], 0) else max(aux.get(me, 0) - 1, 0); s[me] = int(aux[me] > 0)
                else:
                    f = G(u['f'], 0); rise = f and not aux.get(me, 0); aux[me] = f
                    if t == 'COUNT': s[me] = (G(me, 0) + (1 if rise else 0)) % u['M']
                    elif rise: s[u['target']] = 0
        return [(c, G((c, self.val[c]), 0), G((c, self.o2[c]), 0)) for c in sorted(touched)]

    def upstream(self, c):
        """Channels whose events can reach the two printed numbers of c (unit-level closure)."""
        seen = set(); todo = [(c, self.val[c]), (c, self.o2[c])]
        while todo:
            x = todo.pop()
            if x in seen: continue
            seen.add(x); todo += self.operands(self.units[x[0]][x[1]])
            if x in self.cleared_by: todo.append(self.cleared_by[x])
        return {d for d, _ in seen} - {c}

    def events(self, r, chans, count):
        out = []
        for _ in range(count):
            c = r.choice(chans); u = self.units[c][0]; w = u['hi'] - u['lo']
            out.append((c, int(u['lo'] + w * (r.uniform(-.1, .5) if r.random() < .4 else r.uniform(.5, 1.1)))))
        return out

def text(cases):
    return ''.join(''.join('%d %d\n' % e for e in ev) + '.\n' for ev in cases)
def answer(web, cases):
    return ''.join(''.join('%d %d %d\n' % x for x in web.run(ev)) + '.\n' for ev in cases)
