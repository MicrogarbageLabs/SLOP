"""Fresh-seed deep fuzz of the final versions, then interleaved timing of every snapshot."""
import glob,os,random,subprocess,sys,time,statistics as S
from multiprocessing import Pool
import model
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(H,'wF'); T=os.path.join(H,'..','..','pilot')  # path replaced for publication
ENV=dict(TMP=W,TEMP=W,TMPDIR=W,PATH=r'C:\msys64\ucrt64\bin;'+os.environ['PATH'])
exe=lambda x,l: os.path.join(W,'%s%02d.exe'%(x,l))
def build(a):
    x,l=a; os.environ.update(ENV)
    subprocess.check_call(['gcc','-std=gnu11','-O3','-march=native','-flto','-o',exe(x,l),T+'/harness.c']+sorted(glob.glob(H+'/../snapshots/%s/L%02d/*.c'%(x,l))))
def fuzz(i):
    os.environ.update(ENV)
    d=model.hidden(i,10) if i%10 else model.gen(i,30000,[.003,.02,.1][i//10%3],10,i%20==0)
    e=model.run(d,10); f=os.path.join(W,'f%d'%i); open(f,'wb').write(d); r=[]
    for x in 'AB':
        p=subprocess.run([exe(x,10),f,f+x,'2'],stdout=subprocess.PIPE); r.append(p.returncode==0 and open(f+x,'rb').read()==e)
        if os.path.exists(f+x): os.remove(f+x)
    if all(r): os.remove(f)
    return i,r
if __name__=='__main__':
    os.makedirs(W,exist_ok=True)
    with Pool(10) as p:
        p.map(build,[(x,l) for x in 'AB' for l in range(11)])
        R=p.map(fuzz,range(5000,5800),chunksize=4)
    for k,x in enumerate('AB'): F=[i for i,r in R if not r[k]]; print(x,'final version, fresh fuzz failures: %d/%d'%(len(F),len(R)),F[:5])
    os.environ.update(ENV); time.sleep(2); D={}
    J=[(x,l) for l in range(11) for x in 'AB']
    for k in range(6):
        for x,l in (J if k%2 else J[::-1]):
            o=subprocess.run([exe(x,l),H+'/data/L%d/public/bench.in'%l,W+'/o','20'],stdout=subprocess.PIPE).stdout; D.setdefault((x,l),[]).append(float(o.split()[0]))
    print('change  A best/median   B best/median   B vs A (median)')
    with open('speed.csv','w') as f:
        f.write('change,A_best,A_median,B_best,B_median\n')
        for l in range(11):
            a,b=D['A',l],D['B',l]; print('%4d   %6.2f %6.2f   %6.2f %6.2f   %+.0f%%'%(l,min(a),S.median(a),min(b),S.median(b),100*(S.median(b)/S.median(a)-1)))
            f.write('%d,%.2f,%.2f,%.2f,%.2f\n'%(l,min(a),S.median(a),min(b),S.median(b)))
