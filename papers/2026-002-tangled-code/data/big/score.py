"""python score.py SEED CHANNELS FORM READER_DIR : grade READER_DIR/answers.txt and measure what was read."""
import json, os, re, sys
import build
def main(seed, n, form, R):
    D = os.path.join(build.H, 'out', 's%d_n%d' % (seed, n)); key = json.load(open(D + '/key.json')); M = json.load(open(D + '/private/%s.lines.json' % form)); A = {}
    for l in open(R + '/answers.txt'):
        m = re.match(r'\W*Q(\d+)\W*[:.]\W*(.*?)\s*\|\D*(\d+)', l)
        if m: A[int(m[1])] = ([int(x) for x in re.findall(r'-?\d+', m[2])], int(m[3]))
    log = [json.loads(l) for l in open(R + '/view.log')] if os.path.exists(R + '/view.log') else []; read = set()
    for e in log:
        for f, i, j in e['seen']:
            for k in range(i, j + 1): read.update(M[f][k - 1])
    out = []
    for i, q in enumerate(key, 1):
        got, conf = A.get(i, (None, 0)); want = [int(x) for x in q['answer'].split()] if q['kind'] == 'predict' else q['answer']
        ok = got is not None and (got == want if q['kind'] == 'predict' else set(got) == set(want)); f1 = 0
        if got and q['kind'] != 'predict': h = len(set(got) & set(want)); f1 = 2 * h / (len(set(got)) + len(set(want)))
        out.append(dict(q=i, kind=q['kind'], distance=q['distance'], ok=ok, f1=1.0 if ok else round(f1, 2), confidence=conf, slice_read=round(len(read & set(q['slice'])) / len(q['slice']), 2)))
    return dict(correct=sum(o['ok'] for o in out), tokens=sum(e['tokens'] for e in log), refused=sum(e['refused'] for e in log), confident_wrong=sum(not o['ok'] and o['confidence'] >= 90 for o in out), detail=out)
if __name__ == '__main__': print(json.dumps(main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]), indent=1))
