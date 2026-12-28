"""python pack.py SEED CHANNELS FORM READER : make a reader folder holding only the viewer, the zipped source and
the questions. The line-to-channel map stays private, for measuring which slice was read."""
import json, os, shutil, sys, zipfile
import build, graph
def main(seed, n, form, reader, dest=None):
    D = os.path.join(build.H, 'out', 's%d_n%d' % (seed, n)); R = dest or os.path.join(build.H, 'readers', reader); shutil.rmtree(R, ignore_errors=True); os.makedirs(R)
    F = build.forms(graph.Web(seed, n))[form]
    with zipfile.ZipFile(R + '/source.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for f, L in sorted(F.items()): z.writestr(f, '\n'.join(l for l, _, _ in L) + '\n')
    shutil.copy(build.H + '/view.py', R); shutil.copy(D + '/QUESTIONS.md', R)
    os.makedirs(D + '/private', exist_ok=True)
    json.dump({f: [c if isinstance(c, (list, tuple)) else [] if c is None else [c] for _, c, _ in L] for f, L in F.items()}, open(D + '/private/%s.lines.json' % form, 'w'))
    return R
if __name__ == '__main__': print(main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]))
