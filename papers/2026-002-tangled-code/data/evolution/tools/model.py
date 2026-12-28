import re,random
def tq(a,b): q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
def run(d,L):
    types='TPH'+('V' if L>=2 else '')+('M' if L>=9 else '')
    R=re.compile(('([0-9]{1,9}),([0-9]{1,%d}),([%s]),(-?[0-9]{1,6}),([0-9a-f]{2})'%(4 if L>=4 else 3,types)).encode())
    top=1023 if L>=4 else 255; K=16 if L>=7 else 1
    lines=d.split(b'\n')
    if lines[-1]==b'': lines.pop()
    c=dict.fromkeys(['ok','bad','crc','range','stale','dup','resets','muted'],0)
    last={}; st={}; ta={}; run3={}; tc={}; pa={}; pc={}; mute={}
    for l in lines:
        if L>=6 and l[-1:]==b'\r': l=l[:-1]
        m=R.fullmatch(l)
        if not m or int(m[2])>top: c['bad']+=1; continue
        x=0
        for b in l[:-3]: x^=b
        if x!=int(m[5],16): c['crc']+=1; continue
        t,s,k,v=int(m[1]),int(m[2]),m[3].decode(),int(m[4])
        lim={'T':(-10**9,10**9),'P':(0,10**9),'H':(0,1000),'V':(0,5000),'M':(0,1)}[k]
        if not lim[0]<=v<=lim[1]: c['range']+=1; continue
        if s in last and t<=last[s]:
            if t==last[s] and L>=3: c['dup']+=1; continue
            if last[s]-t<=1000000: c['stale']+=1; continue
            c['resets']+=1; ta[s]=pa[s]=False; run3[s]=0; mute[s]=False
            for q in 'TPHV':
                if (s,q) in st: st[s,q]['e']=None
        c['ok']+=1; last[s]=t
        if k=='M': mute[s]=v==1; continue
        if mute.get(s): c['muted']+=1; continue
        if k=='T': v=max(-400,min(1500,v))
        r=st.setdefault((s,k),dict(n=0,a=v,b=v,e=None,s=0))
        r['n']+=1; r['s']+=v; r['a']=min(r['a'],v); r['b']=max(r['b'],v); r['l']=v
        r['e']=v*K if r['e'] is None else r['e']+tq(v*K-r['e'],8)
        e=r['e']
        if k=='T':
            run3[s]=run3.get(s,0)+1 if e>=900*K else 0
            if not ta.get(s):
                if run3[s]>=(3 if L>=1 else 1): ta[s]=True; tc[s]=tc.get(s,0)+1
            elif e<850*K: ta[s]=False
        if k=='P' and L>=8:
            if not pa.get(s):
                if e<=9900*K: pa[s]=True; pc[s]=pc.get(s,0)+1
            elif e>10000*K: pa[s]=False
    o=[]
    for s in range(top+1):
        for k in 'TPHV':
            r=st.get((s,k))
            if not r: continue
            q='s%d %s n=%d min=%d max=%d'%(s,k,r['n'],r['a'],r['b'])
            if L>=10: q+=' mean=%d'%tq(r['s'],r['n'])
            q+=' ema=%s'%('-' if r['e'] is None else tq(r['e'],K))
            if L>=5: q+=' last=%d'%r['l']
            if k=='T': q+=' alarms=%d'%tc.get(s,0)
            if k=='P' and L>=8: q+=' alarms=%d'%pc.get(s,0)
            o.append(q)
    f=['ok','bad','crc','range','stale']+(['dup'] if L>=3 else [])+['resets']+(['muted'] if L>=9 else [])
    o.append('lines=%d '%len(lines)+' '.join('%s=%d'%(i,c[i]) for i in f))
    return ('\n'.join(o)+'\n').encode()
def line(r,clk,mess,L):
    top=1023 if L>=4 else 255
    s=r.randrange(top+1) if mess<.1 else r.choice([0,1,7,top])
    k=r.choice('TPHV' if L>=2 else 'TPH')
    if L>=9 and r.random()<.04: k='M'
    p=r.random(); t=clk.get(s,1000)
    t+=r.randrange(1,50) if p>mess else r.choice([0,-1,-1000000,-1000001,-5000000,1,3000000])
    t=max(0,min(t,999999999)); clk[s]=t
    v={'T':r.randrange(700,1050),'P':r.randrange(9000,11000),'H':r.randrange(1001),'V':r.randrange(5001),'M':int(r.random()<.3)}[k]
    if r.random()<mess: v=r.choice([-1,0,1,2,1000,1001,-400,-401,1500,1501,900,899,850,849,5000,5001,9900,10000,10001,999999,-999999])
    b='%d,%d,%s,%d'%(t,s,k,v)
    if r.random()<mess: b=r.choice(['%09d,%03d,%s,%06d'%(t,s,k,abs(v)),'%d,%04d,%s,%d'%(t,s,k,v),'%d,%05d,%s,%d'%(t,s,k,v),b+'0'*r.randrange(6),'%d,%d,%s,%d'%(t,s+top-3,k,v),'0'+b,b.replace(',',',,',1),b.replace(k,r.choice('XVMU')),b+' ',b[1:],'%d,%d,%s,-'%(t,s,k),b+',1',''])
    x=0
    for c in b.encode(): x^=c
    h='%02x'%x
    if r.random()<mess: h=r.choice([h.upper(),h+'0',h[:1],'zz','00',h+'\r',h+'\r\r',h])
    q=b+','+h
    if r.random()<mess/4: q=r.choice(['',',',',,,,','\r','\r\r',q[:r.randrange(len(q)+1)],'x'*r.randrange(80)])
    return q+('\r' if L>=6 and r.random()<.1 else '')
def gen(seed,n,mess,L,nl=True):
    r=random.Random(seed); c={}; return ('\n'.join(line(r,c,mess,L) for _ in range(n))+('\n' if nl else '')).encode()
def hidden(i,L):
    r=random.Random(i*31+L)
    X=gen(i+70000,r.choice([r.randrange(1,40),r.randrange(1,1500),r.randrange(700,2500)]),r.choice([.02,.2,.5]),L,r.random()<.5).split(b'\n')
    if i%2:
        for j in range(len(X)):
            if X[j].count(b',')==4 and r.random()<.3:
                b=bytearray(X[j].rsplit(b',',1)[0]); z=r.randrange(len(b)); c=r.randrange(256); m=r.randrange(3)
                if m==0: b[z]=c
                elif m==1: b.insert(z,c)
                else: del b[z]
                if 10 in b: continue
                x=0
                for q in b: x^=q
                X[j]=bytes(b)+b',%02x'%x
    return b'\n'.join(X)
