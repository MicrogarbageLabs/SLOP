"""step.py stage X L : give lineage X the public data for level L, print the change text
   step.py grade X L : hidden tests; on success snapshot src"""
import glob,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from changes import C
H=os.path.dirname(os.path.abspath(__file__)); EV=os.path.join(H,'..')  # path replaced for publication
cmd,X,L=sys.argv[1],sys.argv[2],int(sys.argv[3]); D=os.path.join(EV,X); P=os.path.join(H,'data','L%d'%L)
if cmd=='stage':
    for q in ('public','tmp','counterexample'): shutil.rmtree(os.path.join(D,q),ignore_errors=True)
    shutil.copytree(P+'/public',D+'/public'); shutil.copy(H+'/check.py',D); shutil.copy(EV+'/../harness.c',D)
    open(D+'/CHANGE.md','w').write(C.get(L,'')+'\n'); print('staged',X,L)
else:
    W=os.path.join(H,'w'+X); os.makedirs(W,exist_ok=True)
    os.environ.update(TMP=W,TEMP=W,TMPDIR=W,PATH=r'C:\msys64\ucrt64\bin;'+os.environ['PATH']); E=os.path.join(W,'t.exe')
    subprocess.check_call(['gcc','-std=gnu11','-O3','-march=native','-flto=auto','-o',E,EV+'/../harness.c']+sorted(glob.glob(D+'/src/*.c')))
    def one(f):
        o=os.path.join(W,os.path.basename(f)+'.out'); p=subprocess.run([E,f,o,'2'],stdout=subprocess.PIPE)
        return f,p.returncode==0 and open(o,'rb').read()==open(f[:-3]+'.exp','rb').read()
    with ThreadPoolExecutor(8) as x: R=list(x.map(one,glob.glob(P+'/hidden/*.in')+[P+'/public/bench.in']))
    B=[f for f,ok in R if not ok]; sz=sum(os.path.getsize(f) for f in glob.glob(D+'/src/*'))
    print('%s L%d hidden: %d/%d pass, source %d bytes'%(X,L,len(R)-len(B),len(R),sz))
    if B:
        f=min(B,key=os.path.getsize); q=D+'/counterexample'; os.makedirs(q,exist_ok=True)
        shutil.copy(f,q+'/case.in'); shutil.copy(f[:-3]+'.exp',q+'/case.exp'); shutil.copy(W+'/'+os.path.basename(f)+'.out',q+'/case.got'); print('counterexample saved:',os.path.basename(f))
    else:
        q=os.path.join(EV,'snapshots',X,'L%02d'%L); shutil.rmtree(q,ignore_errors=True); shutil.copytree(D+'/src',q); print('snapshot saved')
