import re,sys
R=re.compile(rb'([0-9]{1,9}),([0-9]{1,3}),([TPH]),(-?[0-9]{1,6}),([0-9a-f]{2})')
def run(d):
    L=d.split(b'\n')
    if L[-1]==b'': L.pop()
    c=dict.fromkeys('ok bad crc range stale resets'.split(),0); last={}; st={}; on={}; al={}
    for l in L:
        m=R.fullmatch(l)
        if not m or int(m[2])>255: c['bad']+=1; continue
        x=0
        for b in l[:-3]: x^=b
        if x!=int(m[5],16): c['crc']+=1; continue
        t,s,k,v=int(m[1]),int(m[2]),m[3].decode(),int(m[4])
        if (k=='P' and v<0) or (k=='H' and not 0<=v<=1000): c['range']+=1; continue
        if s in last:
            if t<=last[s] and last[s]-t<=1000000: c['stale']+=1; continue
            if last[s]-t>1000000:
                c['resets']+=1; on[s]=False
                for q in 'TPH':
                    if (s,q) in st: st[s,q][3]=None
        c['ok']+=1; last[s]=t
        if k=='T': v=max(-400,min(1500,v))
        r=st.setdefault((s,k),[0,v,v,None]); r[0]+=1; r[1]=min(r[1],v); r[2]=max(r[2],v)
        if r[3] is None: r[3]=v
        else:
            q=v-r[3]; r[3]+= q//8 if q>=0 else -((-q)//8)
        if k=='T':
            if not on.get(s) and r[3]>=900: on[s]=True; al[s]=al.get(s,0)+1
            elif on.get(s) and r[3]<850: on[s]=False
    o=[]
    for s in range(256):
        for k in 'TPH':
            if (s,k) in st:
                n,a,b,e=st[s,k]
                o.append('s%d %s n=%d min=%d max=%d ema=%s%s'%(s,k,n,a,b,'-' if e is None else e,' alarms=%d'%al.get(s,0) if k=='T' else ''))
    o.append('lines=%d '%len(L)+' '.join('%s=%d'%i for i in c.items()))
    return ('\n'.join(o)+'\n').encode()
if __name__=='__main__': sys.stdout.buffer.write(run(open(sys.argv[1],'rb').read()))
