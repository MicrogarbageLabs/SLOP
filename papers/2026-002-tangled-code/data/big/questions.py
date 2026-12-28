"""python questions.py SEED CHANNELS : write 12 questions and the private key for a built program.
Every predicted output is checked against all compiled forms, and every channel in an answer set is
checked by experiment: removing its events must be able to change the target's output."""
import json, os, random, subprocess, sys
import build, graph
def last(web, ev, c): return [x[1:] for x in web.run(ev) if x[0] == c][0]
def matters(web, r, c, d, tries=3000):
    """Find events where dropping channel d's events changes what c prints."""
    up = sorted(web.upstream(c))
    path = [c]                                    # also try just the channels between d and c
    path += [x for x in up if x == d or d in web.upstream(x)]
    for t in range(tries):
        ch = path if t % 2 else up + [c]; ev = []
        for _ in range(r.choice([2, 4, 8])):
            for x in sorted(ch, key=lambda x: web.level[x] + r.uniform(-1.5, 1.5)): ev += [e for e in web.events(r, [x], 1)] * r.choice([1, 1, 3, 6])
        ev.append((c, web.events(r, [c], 1)[0][1]))
        if last(web, ev, c) != last(web, [e for e in ev if e[0] != d], c): return True
    return False
def chain(web, c):
    out = [c]
    while web.ext[out[-1]]: out.append(web.ext[out[-1]][0])
    return out
used = set()
def predict(web, r, dist):
    noise = 3 * dist
    for _ in range(6000):
        c = r.choice(web.by[dist - 1]); ch = chain(web, c); up = sorted(web.upstream(c)); ev = []
        if len(up) > dist * 2 or c in used: continue
        for _ in range(3 if dist > 1 else 6):
            for x in sorted(up + [c], key=lambda x: web.level[x] + r.uniform(-1.2, 1.2)): ev += web.events(r, [x], 1)
        ev.append(web.events(r, [c], 1)[0]); full = last(web, ev, c); seen = set()
        if full == (0, 0): continue
        if any(last(web, [e for e in ev if e[0] != d], c) == full for d in ch[1:]): continue
        if dist == 1 and last(web, ev[-1:], c) == full: continue
        busy = set(up) | {c} | {x for u in up + [c] for x in web.down[u]}
        others = r.sample([x for x in range(web.n) if x not in busy], min(noise, web.n - len(busy)))
        for x in others:
            for e in web.events(r, [x], 1): ev.insert(r.randrange(len(ev)), e)
        assert last(web, ev, c) == full; used.add(c)
        return dict(kind='predict', distance=dist, channel=c, events=ev, answer='%d %d %d' % ((c,) + full), slice=sorted(set(up) | {c}))
    raise SystemExit('no question at distance %d' % dist)
def upstream(web, r, dist):
    for c in r.sample(web.by[dist], len(web.by[dist])):
        up = sorted(web.upstream(c))
        if dist <= len(up) <= 4 * dist and any(x in web.cleared_by for x in [(d, k) for d in up + [c] for k in range(len(web.units[d]))]) and all(matters(web, r, c, d) for d in up):
            return dict(kind='upstream', distance=dist, channel=c, answer=up, slice=sorted(up + [c]))
    raise SystemExit('no upstream question at %d' % dist)
def downstream(web, r, dist, want):
    P = [c for l in sorted(range(5), key=lambda l: abs(l - dist)) for c in r.sample(web.by[l], len(web.by[l])) if len(web.down[c]) in want and c not in used]
    if not P: raise SystemExit('no downstream question')
    c = P[0]; used.add(c); return dict(kind='downstream', distance=1, channel=c, answer=sorted(web.down[c]), slice=sorted(web.down[c] | {c}))
if __name__ == '__main__':
    seed, n = int(sys.argv[1]), int(sys.argv[2]); web = graph.Web(seed, n); r = random.Random(seed * 100 + 1); D = os.path.join(build.H, 'out', 's%d_n%d' % (seed, n))
    Q = [predict(web, r, d) for d in (1, 1, 3, 3, 6, 6)] + [upstream(web, r, d) for d in (1, 3, 5)] + [downstream(web, r, l, w) for l, w in ((0, {1, 2}), (2, {2, 3}), (3, {3, 4, 5}))]
    P = [q for q in Q if q['kind'] == 'predict']; inp = graph.text([q['events'] for q in P]).encode()
    for k in ('organized', 'stripped', 'tangled'):
        out = subprocess.run([os.path.join(D, k + '.exe')], input=inp, stdout=subprocess.PIPE).stdout.decode().replace('\r', '').split('.\n')
        assert all(q['answer'] in o.split('\n') for q, o in zip(P, out)), k
    T = ['The program reads events, one per line, as "channel value". A line "." ends a case. Then, for every channel that had an event,', 'it prints "channel number1 number2" and clears all state. Every question below is about one case that starts with cleared state.', 'Give each answer on its own line as "Qn: answer | confidence 0-100".', '']
    for i, q in enumerate(Q, 1):
        if q['kind'] == 'predict': T.append('Q%d. The events are, in order: %s. What line is printed for channel %d?' % (i, ', '.join('%d %d' % tuple(e) for e in q['events']), q['channel']))
        elif q['kind'] == 'upstream': T.append('Q%d. List every other channel whose events can change what is printed for channel %d, directly or through other channels.' % (i, q['channel']))
        else: T.append('Q%d. List every other channel whose event handling directly reads state written by the handling of channel %d, or has some of its own state cleared by it. Direct links only.' % (i, q['channel']))
    open(D + '/QUESTIONS.md', 'w').write('\n'.join(T) + '\n'); json.dump(Q, open(D + '/key.json', 'w'), indent=1)
    print('wrote 12 questions; predictions agree in all three compiled forms')
    for i, q in enumerate(Q, 1): print('Q%-2d %-10s distance %d  channel %5d  slice %2d channels  events %s' % (i, q['kind'], q['distance'], q['channel'], len(q['slice']), len(q.get('events', []))))
