"""Tangled C from a Web, using tricks seen in the AI-written tangle, applied mechanically:
- all state in one int array: a value in the top 20 bits, unrelated small fields in the low 12
- some latches stored as a threshold offset instead of a flag
- held values written to a dummy slot instead of skipped
- three unrelated channels fused per function, interleaved, selected by masks
- about 10% of channels duplicated, one copy per input sign
- some constants moved to a shared table
State indices are literal, so a search for a[123] works. That is deliberate: see BIG_TEST.md."""
import random
VAL = {'CLAMP', 'SMOOTH', 'SUM', 'MIX', 'SELECT', 'GATE'}
FUSE = 3; CHUNK = 90000

class Tan:
    def __init__(self, w, seed=7):
        self.w = w; r = self.r = random.Random(seed); self.f = {}; self.K = {}
        used = {o for c in range(w.n) for u in w.units[c] for o in w.operands(u) if o[0] != c}
        for c in range(w.n): used |= {(c, w.val[c]), (c, w.o2[c])}
        words = []; fields = []; self.style = {}
        for c in range(w.n):
            for k, u in enumerate(w.units[c]):
                t = u['t']; me = (c, k)
                if t in ('SMOOTH', 'SUM', 'GATE') or (t in VAL and me in used): words.append(me)
                elif t == 'LATCH':
                    self.style[me] = r.random() < .4
                    if self.style[me]: words.append(me)
                    else: fields.append((me, 0, 1))
                elif t == 'STREAK': fields.append((me, 0, 2))
                elif t == 'TIMER': fields.append((me, 0, 3))
                elif t == 'COUNT': fields += [(me, 0, 5), (me, 1, 1)]
                elif t == 'RESET': fields.append((me, 1, 1))
        # shuffle locally so that neighbours are unrelated but the layout stays roughly in order
        words = [x for _, _, x in sorted((i + r.uniform(0, 400), i, x) for i, x in enumerate(words))]
        self.at = {x: i for i, x in enumerate(words)}; room = [0] * len(words); self.fd = {}
        for i, (me, p, bits) in enumerate(fields):
            mid = i * len(words) // len(fields)
            for _ in range(60):
                j = min(max(mid + r.randint(-200, 200), 0), len(words) - 1)
                if room[j] + bits <= 12: break
            else:
                j = next((j for j in range(len(room)) if room[j] + bits <= 12), None)
                if j is None: room.append(0); j = len(room) - 1
            self.fd[me, p] = (j, room[j], bits); room[j] += bits
        self.dz = len(room); self.size = self.dz + 1
        inst = []
        for c in range(w.n):
            if r.random() < .1: inst += [(c, 0), (c, 1)]
            else: inst.append((c, None))
        r.shuffle(inst); self.D = [0] * (2 * w.n); self.groups = []
        for i in range(0, len(inst), FUSE):
            g = inst[i:i + FUSE]; self.groups.append(g)
            for s, (c, sg) in enumerate(g):
                for z in (0, 1):
                    if sg in (None, z): self.D[2 * c + z] = (i // FUSE) * 4 + s
        self.code()
    def k(self, v):
        if abs(v) > 9 and self.r.random() < .25: return 'K[%d]' % self.K.setdefault(v, len(self.K))
        return str(v) if v >= 0 else '(%d)' % v
    def rf(self, key):
        j, s, b = self.fd[key]; return '(a[%d]%s&%d)' % (j, '>>%d' % s if s else '', (1 << b) - 1)
    def ext(self, o):
        u = self.w.units[o[0]][o[1]]; t = u['t']
        if t in VAL: return '(a[%d]>>12)' % self.at[o]
        if t == 'LATCH': return '((unsigned)a[%d]>>31)' % self.at[o] if self.style[o] else self.rf((o, 0))
        if t == 'STREAK': return '(%s==%d)' % (self.rf((o, 0)), u['need'])
        if t == 'TIMER': return '(%s!=0)' % self.rf((o, 0))
        return self.rf((o, 0))
    def block(self, c, m, new):
        """Statement blocks for one channel instance; new() makes a fresh local name."""
        w = self.w; loc = {}; out = []; k = self.k
        for j, u in enumerate(w.units[c]):
            t = u['t']; me = (c, j); R = lambda x: loc[u[x]] if u[x][0] == c else self.ext(u[x]); s = ''
            def word(i, e): return 'a[%d]+=(%s*4096-(a[%d]&-4096))&%s;' % (i, e, i, m)
            def field(p, e):
                i, sh, b = self.fd[me, p]; return 'a[%d]^=(%s^a[%d]&%d)&%s;' % (i, '%s<<%d' % (e, sh) if sh else e, i, ((1 << b) - 1) << sh, m)
            n = new()
            if t == 'CLAMP': lo, hi = k(u['lo']), k(u['hi']); s = 'i %s=v<%s?%s:v>%s?%s:v;' % (n, lo, lo, hi, hi)
            elif t == 'SMOOTH': i = self.at[me]; s = 'i %s=a[%d]>>12;%s+=(%s-%s)/%d;' % (n, i, n, R('src'), n, u['div']) + word(i, n)
            elif t == 'SUM': i = self.at[me]; l = k(u['lim']); s = 'i %s=(a[%d]>>12)+%s;%s=%s>%s?%s:%s<-%s?-%s:%s;' % (n, i, R('src'), n, n, l, l, n, l, l, n) + word(i, n)
            elif t == 'MIX': l = k(u['lim']); s = 'i %s=%s+%s*%s;%s=%s>%s?%s:%s<-%s?-%s:%s;' % (n, R('a'), R('b'), '(%d)' % u['q'] if u['q'] < 0 else u['q'], n, n, l, l, n, l, l, n)
            elif t == 'SELECT': x = R('b'); s = 'i %s=%s+(%s-%s&-(i)%s);' % (n, x, R('a'), x, R('f'))
            elif t == 'GATE':
                i = self.at[me]; f = R('f'); p = new()
                s = 'i*%s=a+%d+(%d&~(-(i)%s&%s));*%s+=%s*4096-(*%s&-4096);i %s=a[%d]>>12;' % (p, i, self.dz - i, f if u['pol'] else '!' + f, m, p, R('a'), p, n, i)
            elif t == 'LATCH':
                x = R('src'); on, d = u['on'], u['d']
                if self.style[me]:
                    i = self.at[me]; q = new(); s = 'i %s=a[%d]>>12;' % (q, i)
                    s += 'i %s=%s>=%s+%s%s;' % (n, x, k(on), q, '+(%s&-(i)%s&~(%s>>31))' % (k(d), R('mod'), q) if u['mod'] else '') + word(i, '(%d&-%s)' % (u['off'] - on, n))
                else:
                    q = new(); s = 'i %s=%s;i %s=%s>=(%s?%s:%s%s);' % (q, self.rf((me, 0)), n, x, q, k(u['off']), k(on), '+%s*(i)%s' % (k(d), R('mod')) if u['mod'] else '') + field(0, n)
            elif t == 'STREAK': q = new(); s = 'i %s=%s;%s=%s<%s?0:%s+(%s<%d);' % (q, self.rf((me, 0)), q, R('src'), k(u['thr']), q, q, u['need']) + field(0, q) + 'i %s=%s==%d;' % (n, q, u['need'])
            elif t == 'TIMER': q = new(); s = 'i %s=%s;%s=%s?%d:%s-(%s>0);' % (q, self.rf((me, 0)), q, R('f'), u['dur'], q, q) + field(0, q) + 'i %s=%s>0;' % (n, q)
            elif t == 'COUNT': f = R('f'); s = 'i %s=%s+(%s&~%s);%s=%s==%d?0:%s;' % (n, self.rf((me, 0)), f, self.rf((me, 1)), n, n, u['M'], n) + field(0, n) + field(1, f)
            else: f = R('f'); s = 'a[%d]&=4095|-(i)(%s|!%s)|~%s;' % (self.at[u['target']], self.rf((me, 1)), f, m) + field(1, f)
            if t in ('CLAMP', 'MIX', 'SELECT') and me in self.at: s += word(self.at[me], n)
            loc[me] = n; out.append(s)
        return out
    def code(self):
        w = self.w; r = self.r; parts = [[]]; size = 0
        for g, chans in enumerate(self.groups):
            cnt = [0]
            def new():
                x = cnt[0]; cnt[0] += 1; L = 'bcdefghjklnopqrtuxyz'
                return L[x % 20] + (str(x // 20) if x >= 20 else '')
            S = [[c, self.block(c, 'm%d' % s, new)] for s, (c, _) in enumerate(chans)]
            L = [('void f%d(i s,i v){' % g + ''.join('i m%d=-(s==%d);' % (s, s) for s in range(len(chans))), None)]
            while S:
                x = r.choice(S); L.append((x[1].pop(0), x[0]))
                if not x[1]: S.remove(x)
            L.append(('}', None))
            # pack statements into long lines; each line remembers every channel on it
            line, tags = '', set()
            for s, c in L:
                if line and len(line) + len(s) > 170: parts[-1].append((line, tuple(sorted(tags)), False)); size += len(line) + 1; line, tags = '', set()
                line += s
                if c is not None: tags.add(c)
            parts[-1].append((line, tuple(sorted(tags)), False)); size += len(line) + 1
            if size > CHUNK: parts.append([]); size = 0
        for i, p in enumerate(parts):
            if p: self.f['t%02d.c' % i] = [('#include "t.h"', None, False)] + p
        def tab(d, X):
            return [(d + '={', None, False)] + [(','.join(map(str, X[i:i + 16])) + ',', None, False) for i in range(0, len(X), 16)] + [('};', None, False)]
        U = []
        for c in range(w.n):
            o = (c, w.o2[c]); u = w.units[c][o[1]]; t = u['t']
            if t == 'LATCH' and self.style[o]: j, s, b, kind = self.at[o], 0, 0, 127
            else: j, s, b = self.fd[o, 0]; kind = {'STREAK': u.get('need'), 'TIMER': 1}.get(t, 0)
            U.append(j << 14 | s << 10 | b << 7 | kind)
        self.f['t.h'] = [(l, None, False) for l in ['typedef int i;', 'extern i a[%d];' % self.size, 'extern const i K[],W[];extern const unsigned U[];', 'extern const unsigned short D[];' if len(self.groups) < 16384 else 'extern const unsigned D[];', 'extern void(*const F[])(i,i);']]
        T = [('#include "t.h"', None, False), ('i a[%d];' % self.size, None, False)] + tab('const i K[]', sorted(self.K, key=self.K.get) or [0])
        T += tab('const i W[]', [self.at[c, w.val[c]] if (c, w.val[c]) in self.at else 0 for c in range(w.n)]) + tab('const unsigned U[]', U)
        T += tab('const unsigned short D[]' if len(self.groups) < 16384 else 'const unsigned D[]', self.D)
        for g in range(0, len(self.groups), 12): T.append(('void ' + ','.join('f%d(i,i)' % x for x in range(g, min(g + 12, len(self.groups)))) + ';', None, False))
        T += tab('void(*const F[])(i,i)', ['f%d' % g for g in range(len(self.groups))]); self.f['k.c'] = T
        self.f['m.c'] = [(l, None, False) for l in '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "t.h"
static char h[%d];
int main(void){char l[64];while(fgets(l,64,stdin)){if(*l=='.'){for(i c=0;c<%d;c++)if(h[c]){unsigned u=U[c],k=u&127;i z=a[u>>14];
z=k==127?(unsigned)z>>31:z>>(u>>10&15)&(1<<(u>>7&7))-1;z=k==127||!k?z:k==1?z>0:z==(i)k;printf("%%d %%d %%d\\n",c,a[W[c]]>>12,z);}
puts(".");memset(h,0,sizeof h);memset(a,0,sizeof a);continue;}
char*e;i c=strtol(l,&e,10),v=strtol(e,0,10);h[c]=1;unsigned d=D[c*2+(v<0)];F[d>>2](d&3,v);}return 0;}'''.replace('%d];', '%d];' % w.n, 1).replace('c<%d', 'c<%d' % w.n).replace('%%', '%').split('\n')]
        assert all((c, w.val[c]) in self.at for c in range(w.n))
