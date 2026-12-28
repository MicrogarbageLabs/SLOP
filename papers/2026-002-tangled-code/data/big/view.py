"""Source viewer with a reading budget.
  python view.py files [TEXT]              list files (name, lines), optionally only names containing TEXT
  python view.py show FILE FIRST LAST      print a line range
  python view.py search REGEX [TEXT]       print matching lines, at most 60, optionally only in files whose name contains TEXT
  python view.py budget                    tokens used and left
Everything printed counts against the budget (2.5 characters = 1 token). Matching lines are cut around the match."""
import json, os, re, sys, zipfile
BUDGET = 150000; H = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(H, 'view.log')
def used():
    return sum(json.loads(l)['tokens'] for l in open(LOG)) if os.path.exists(LOG) else 0
def main(a):
    if not a or a[0] not in ('files', 'show', 'search', 'budget'): print(__doc__); return
    u = used()
    if a[0] == 'budget': print('used %d of %d tokens' % (u, BUDGET)); return
    z = zipfile.ZipFile(os.path.join(H, 'source.zip')); names = z.namelist(); read = lambda f: z.read(f).decode().split('\n')[:-1]; out = []; seen = []
    if a[0] == 'files':
        t = a[1] if len(a) > 1 else ''; m = [f for f in names if t in f]; out = ['%s %d' % (f, len(read(f))) for f in m[:300]]
        if len(m) > 300: out.append('... %d more; narrow with TEXT' % (len(m) - 300))
    elif a[0] == 'show':
        if a[1] not in names: print('no such file'); return
        L = read(a[1]); i, j = max(1, int(a[2])), min(len(L), int(a[3])); out = ['%d\t%s' % (k, L[k - 1]) for k in range(i, j + 1)]; seen = [[a[1], i, j]]
    else:
        p = re.compile(a[1]); t = a[2] if len(a) > 2 else ''; hits = 0
        for f in names:
            if t not in f: continue
            for k, l in enumerate(read(f), 1):
                m = p.search(l)
                if m:
                    hits += 1
                    if hits <= 60: s = max(0, m.start() - 60); out.append('%s:%d:%s%s' % (f, k, '...' if s else '', l[s:m.end() + 90])); seen.append([f, k, k])
        out.append('%d matching lines%s' % (hits, ', first 60 shown' if hits > 60 else ''))
    s = '\n'.join(out); n = -(-len(s) * 2 // 5)
    if u + n > BUDGET: print('REFUSED: this needs %d tokens and only %d are left' % (n, BUDGET - u)); s = None; n = 0
    open(LOG, 'a').write(json.dumps(dict(cmd=a, tokens=n, seen=seen if s is not None else [], refused=s is None)) + '\n')
    if s is not None: print(s); print('[%d tokens, %d left]' % (n, BUDGET - u - n))
main(sys.argv[1:])
