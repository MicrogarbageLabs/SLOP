"""python lab.py <version dir>  : build, check against the oracle, benchmark"""
import glob,msvcrt,os,random,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from oracle import run
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(H,'work'); os.chdir(H)
def line(r,clk,mess):
    s=r.randrange(256) if mess<.1 else r.randrange(4); k=r.choice('TPH')
    p=r.random(); t=clk.get(s,1000)
    t+= r.randrange(1,50) if p>mess else r.choice([0,-1,-1000000,-1000001,-5000000,1,3000000])
    t=max(0,min(t,999999999)); clk[s]=t
    v={'T':r.randrange(700,1050),'P':r.randrange(9000,11000),'H':r.randrange(0,1001)}[k]
    if r.random()<mess: v=r.choice([-1,0,1000,1001,-400,-401,1500,1501,900,899,850,849,999999,-999999])
    b='%d,%d,%s,%d'%(t,s,k,v)
    if r.random()<mess: b=r.choice(['%09d,%03d,%s,%06d'%(t,s,k,abs(v)),b+'0'*r.randrange(6),'%d,%d,%s,%d'%(t,s+250,k,v),'0'+b,b.replace(',',',,',1),b.replace(k,'X'),b+' ',b[1:],'%d,%d,%s,-'%(t,s,k),b+',1',''])
    x=0
    for c in b.encode(): x^=c
    h='%02x'%x
    if r.random()<mess: h=r.choice([h.upper(),h+'0',h[:1],'zz','00',h+'\r',h])
    q=b+','+h
    if r.random()<mess/4: q=r.choice(['',',',',,,,','\r',q[:r.randrange(len(q)+1)],'x'*r.randrange(80)])
    return q
def gen(seed,n,mess,nl=True):
    r=random.Random(seed); c={}; return ('\n'.join(line(r,c,mess) for _ in range(n))+('\n' if nl else '')).encode()
def main(v):
    env=dict(os.environ,TMP=W,TEMP=W,TMPDIR=W,PATH=r'C:\msys64\ucrt64\bin;'+os.environ['PATH'])
    os.environ.update(env)
    exe=os.path.join(W,v+'.exe')
    subprocess.check_call(['gcc','-std=gnu11','-O3','-march=native','-flto=auto','-o',exe,'harness.c']+sorted(glob.glob(v+'/*.c')),env=env)
    cases=[b'',b'\n',b'\n\n',b'1',b'1,1,T,1,']+[gen(i,1+i*7,[.02,.2,.5][i%3],i%2==0) for i in range(300)]
    o_=os.path.join(W,v+'.out')
    def one(a):
        n,d=a; f=os.path.join(W,'%s.%d'%(v,n))
        open(f+'.in','wb').write(d); p=subprocess.run([exe,f+'.in',f+'.o','2'],stdout=subprocess.PIPE)
        ok=p.returncode==0 and open(f+'.o','rb').read()==run(d)
        if os.path.exists(f+'.o'): os.remove(f+'.o')
        if ok: os.remove(f+'.in')
        return n,ok,p.returncode
    with ThreadPoolExecutor(6) as ex: R=list(ex.map(one,enumerate(cases)))
    F=[r for r in R if not r[1]]
    for r in F[:3]: print('FAIL case',r[0],'exit',r[2],'input: work/%s.%d.in'%(v,r[0]))
    for r in F[3:]: os.remove(os.path.join(W,'%s.%d.in'%(v,r[0])))
    print('tests: %d/%d pass'%(len(cases)-len(F),len(cases)))
    b=os.path.join(W,'bench.txt')
    if not os.path.exists(b): open(b,'wb').write(gen(99,1000000,.01))
    e=os.path.join(W,'bench.expect')
    if not os.path.exists(e): open(e,'wb').write(run(open(b,'rb').read()))
    L=open(os.path.join(W,'bench.lock'),'w')
    while 1:  # one benchmark at a time
        try: msvcrt.locking(L.fileno(),msvcrt.LK_NBLCK,1); break
        except OSError: time.sleep(.3)
    p=subprocess.run([exe,b,o_,'40'],stdout=subprocess.PIPE,env=env)
    print('bench:',p.stdout.decode().strip(),'| output', 'correct' if open(o_,'rb').read()==open(e,'rb').read() else 'WRONG')
if __name__=='__main__': main(sys.argv[1])
