"""Hidden fuzz (byte-mutated lines with recomputed checks) + interleaved timing of all versions."""
import glob,os,random,subprocess,statistics as S
from concurrent.futures import ThreadPoolExecutor
from oracle import run
import lab
W=lab.W; V=['v_organized','v_tuned','v_tangled']
env=dict(os.environ,TMP=W,TEMP=W,TMPDIR=W,PATH=r'C:\msys64\ucrt64\bin;'+os.environ['PATH']); os.environ.update(env)
os.chdir(lab.H)
exe={v:os.path.join(W,v+'.exe') for v in V}
for v in V: subprocess.check_call(['gcc','-std=gnu11','-O3','-march=native','-flto=auto','-o',exe[v],'harness.c']+sorted(glob.glob(v+'/*.c')),env=env)
def mutate(seed):
    r=random.Random(seed); L=lab.gen(seed+5000,r.randrange(1,1200),r.choice([.02,.2]),r.random()<.5).split(b'\n')
    for i in range(len(L)):
        if L[i].count(b',')==4 and r.random()<.3:
            b=bytearray(L[i].rsplit(b',',1)[0]); j=r.randrange(len(b)); c=r.randrange(256)
            m=r.randrange(3)
            if m==0: b[j]=c
            elif m==1: b.insert(j,c)
            else: del b[j]
            if 10 in b: continue
            x=0
            for q in b: x^=q
            L[i]=bytes(b)+b',%02x'%x
    return b'\n'.join(L)
def one(n):
    d=mutate(n); e=run(d); f=os.path.join(W,'fz%d'%n); open(f,'wb').write(d); bad=[]
    for v in V:
        p=subprocess.run([exe[v],f,f+v,'1'],stdout=subprocess.PIPE)
        if p.returncode or open(f+v,'rb').read()!=e: bad.append(v)
        if os.path.exists(f+v): os.remove(f+v)
    if not bad: os.remove(f)
    return n,bad
with ThreadPoolExecutor(8) as ex: R=list(ex.map(one,range(400)))
for v in V:
    F=[n for n,b in R if v in b]; print('%-12s fuzz failures %d/400 %s'%(v,len(F),['fz%d'%n for n in F[:4]]))
T={v:[] for v in V}
for k in range(12):
    for v in V[k%3:]+V[:k%3]:
        o=subprocess.run([exe[v],W+'/bench.txt',W+'/t.o','25'],stdout=subprocess.PIPE).stdout; T[v].append(float(o.split()[0]))
        assert open(W+'/t.o','rb').read()==open(W+'/bench.expect','rb').read()
for v in V: print('%-12s best %.2f ms  median-of-12 %.2f  worst %.2f'%(v,min(T[v]),S.median(T[v]),max(T[v])))
