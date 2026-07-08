import pickle, time
from collections import deque
import cube as K
from cube import SOLVED, apply, applyseq, FACES, EDGES
import solver
Q3=lambda f:[f,f+"'",f+"2"]; ALL18=[m for f in FACES for m in Q3(f)]
def eslot(a,b):
    for i,c in enumerate(EDGES):
        if set(c)=={a,b}: return i
DE=[eslot('D',f) for f in 'FRBL']  # cross edge piece indices 4,5,6,7
def cross_key(st): return tuple(st[1][i] for i in DE)
def build_cross():
    ssig=cross_key(SOLVED); parent={ssig:None}; fr=deque([(SOLVED,ssig)])
    while fr:
        st,sg=fr.popleft()
        for m in ALL18:
            ns=apply(st,m); k=cross_key(ns)
            if k in parent: continue
            parent[k]=(sg,m); fr.append((ns,k))
    return parent
t=time.time(); ct=build_cross()
print(f"cross table {len(ct)} states in {time.time()-t:.1f}s")
pickle.dump(ct,open('crosstab.pkl','wb'))
