"""How many tokens of source mention the channels each question set needs (the least a perfect reader must see)?"""
import json, build, graph
for name, s, n in (('S', 13, 45), ('M', 2, 450), ('L', 3, 8800)):
    key = json.load(open('out/s%d_n%d/key.json' % (s, n))); need = set(); every = set()
    for q in key: need |= set(q['slice']); every |= set(q['slice']) | {e[0] for e in q.get('events', [])}
    for k, f in build.forms(graph.Web(s, n)).items():
        z = [0, 0, 0]
        for L in f.values():
            for l, c, _ in L:
                c = set(c) if isinstance(c, (tuple, list)) else {c}; z[0] += len(l) + 1; z[1] += (len(l) + 1) * bool(c & need); z[2] += (len(l) + 1) * bool(c & every)
        print('%s %-10s total %8d tokens; answer slice %3d channels = %6d tokens; including all distractor channels (%d) = %6d' % (name, k, z[0] / 2.5, len(need), z[1] / 2.5, len(every), z[2] / 2.5))
