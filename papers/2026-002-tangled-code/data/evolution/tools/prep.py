"""Precompute public cases, bench and hidden cases for every level."""
import os,sys
from multiprocessing import Pool
import model
H=os.path.dirname(os.path.abspath(__file__))
def w(p,d):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d)
def job(a):
    kind,L,i=a; P=os.path.join(H,'data','L%d'%L)
    if kind=='h': d=model.hidden(i,L); n='hidden/%03d'%i
    elif kind=='p': d=[b'',b'\n'][i] if i<2 else model.gen(i+100*L,[5+i*9,1500][i%5==0],[.02,.2][i%2],L,i%3>0); n='public/%02d'%i
    else: d=model.gen(99,1000000,.01,L); n='public/bench'
    w(P+'/'+n+'.in',d); w(P+'/'+n+'.exp',model.run(d,L))
if __name__=='__main__':
    J=[('b',L,0) for L in range(11)]+[(k,L,i) for L in range(11) for k,n in (('p',30),('h',300)) for i in range(n)]
    with Pool(12) as p: p.map(job,J,chunksize=1)
