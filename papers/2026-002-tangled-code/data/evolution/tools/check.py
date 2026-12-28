"""python check.py          : build src/*.c, run the public cases, benchmark
   python check.py quick    : same without the benchmark"""
import glob,msvcrt,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); W=os.path.join(H,'tmp'); os.makedirs(W,exist_ok=True)
os.environ.update(TMP=W,TEMP=W,TMPDIR=W,PATH=r'C:\msys64\ucrt64\bin;'+os.environ['PATH'])
E=os.path.join(W,'t.exe')
if subprocess.call(['gcc','-std=gnu11','-O3','-march=native','-flto=auto','-o',E,'harness.c']+sorted(glob.glob('src/*.c'))): sys.exit('BUILD FAILED')
def one(f):
    o=os.path.join(W,os.path.basename(f)+'.out'); p=subprocess.run([E,f,o,'2'],stdout=subprocess.PIPE)
    return f,p.returncode==0 and open(o,'rb').read()==open(f[:-3]+'.exp','rb').read(),p.returncode
F=[f for f in sorted(glob.glob('public/*.in')) if 'bench' not in f]
with ThreadPoolExecutor(6) as x: R=list(x.map(one,F))
for f,ok,c in R:
    if not ok: print('FAIL',f,'exit',c,'(expected: %s.exp, got: tmp/%s.out)'%(f[:-3],os.path.basename(f)))
print('public tests: %d/%d pass'%(sum(r[1] for r in R),len(R)))
if sys.argv[1:]!=['quick']:
    L=open('../bench.lock','w')
    while 1:
        try: msvcrt.locking(L.fileno(),msvcrt.LK_NBLCK,1); break
        except OSError: time.sleep(.3)
    p=subprocess.run([E,'public/bench.in',W+'/bench.out','40'],stdout=subprocess.PIPE)
    print('bench:',p.stdout.decode().strip(),'| output','correct' if p.returncode==0 and open(W+'/bench.out','rb').read()==open('public/bench.exp','rb').read() else 'WRONG')
