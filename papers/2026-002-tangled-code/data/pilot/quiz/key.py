import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from oracle import run
def mk(rows):
    o=[]
    for r in rows:
        x=0
        for c in r.encode(): x^=c
        o.append(r+',%02x'%x)
    return ('\n'.join(o)+'\n').encode()
def p(n,rows): print('---',n); print(run(mk(rows)).decode(),end='')
p('Q4 a',['5000000,1,P,1','4000000,1,P,1']); p('Q4 b',['5000000,1,P,1','3999999,1,P,1'])
p('Q5',['%d,1,T,950'%(5000000+i) for i in range(10)]+['5,1,P,7'])
p('Q6',['1,1,T,800']+['%d,1,T,900'%(i+2) for i in range(5000)])
p('Q7',['1,1,T,1000']+['%d,1,T,849'%(i+2) for i in range(5000)])
p('Q8',['1,1,T,5000']); p('Q10',['10,7,T,950','11,7,T,-900','11,7,P,5','12,7,H,1000','13,3,P,-1'])
