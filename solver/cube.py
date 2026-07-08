"""Fast piece-indexed cube model. State = (cstate[8], estate[12]) where each entry is a
location code: corner code = slot*3+ori (ori 0..2), edge code = slot*2+ori (ori 0..1).
Move tables MOVEC/MOVEE derived exactly from sticker geometry (no orientation-cocycle assumptions).
Internal solved: faces U R F D L B (0..5). First layer=D, last layer=U.
"""
from cube_core import FACES,NORMALS,NORM2FACE,stickers,MOVES,N
import random
FIDX={f:i for i,f in enumerate(FACES)}
SOL_COL=[FIDX[stickers[i]['face']] for i in range(N)]
MOVEP={m:list(MOVES[m]) for m in MOVES}
CORNERS=[('U','F','R'),('U','F','L'),('U','B','L'),('U','B','R'),('D','F','R'),('D','F','L'),('D','B','L'),('D','B','R')]
EDGES=[('U','F'),('U','R'),('U','B'),('U','L'),('D','F'),('D','R'),('D','B'),('D','L'),('F','R'),('F','L'),('B','R'),('B','L')]
def cof(faces):
    v=[0,0,0]
    for f in faces:
        n=NORMALS[f]; v=[v[i]+n[i] for i in range(3)]
    return tuple(v)
CST={}
for i,s in enumerate(stickers): CST.setdefault(s['cubie'],[]).append((s['normal'],i))
def axis(n): return 0 if n[0] else (1 if n[1] else 2)
corner_sids=[i for i,s in enumerate(stickers) if sum(1 for c in s['cubie'] if c!=0)==3]
edge_sids  =[i for i,s in enumerate(stickers) if sum(1 for c in s['cubie'] if c!=0)==2]
cloc={g:i for i,g in enumerate(corner_sids)}; eloc={g:i for i,g in enumerate(edge_sids)}
def perm_local(move,sids,loc):
    p=MOVEP[move]; out=[0]*len(sids)
    for g in sids: out[loc[g]]=loc[p[g]]
    return out
CPERM={m:perm_local(m,corner_sids,cloc) for m in MOVES}
EPERM={m:perm_local(m,edge_sids,eloc) for m in MOVES}
# per corner slot: ordered local positions [y,x,z]; ori = index of U/D sticker
CSLOT=[]
for fs in CORNERS:
    cub=cof(fs); by={axis(n):cloc[sid] for n,sid in CST[cub]}
    CSLOT.append((by[1],by[0],by[2]))
# per edge slot: [primary,secondary]; primary=y(U/D) if present else z(F/B)
ESLOT=[]
for fs in EDGES:
    cub=cof(fs); by={axis(n):eloc[sid] for n,sid in CST[cub]}
    if 1 in by: ESLOT.append((by[1],[by[a] for a in by if a!=1][0]))
    else: ESLOT.append((by[2],by[0]))
CPOS2SO={}; 
for s,poss in enumerate(CSLOT):
    for idx,lp in enumerate(poss): CPOS2SO[lp]=(s,idx)
EPOS2SO={}
for s,poss in enumerate(ESLOT):
    for idx,lp in enumerate(poss): EPOS2SO[lp]=(s,idx)
# build move tables on location codes
MOVEC={}; MOVEE={}
for m in MOVES:
    tc=[0]*24
    for s in range(8):
        for o in range(3):
            lp=CSLOT[s][o]; nlp=CPERM[m][lp]; s2,o2=CPOS2SO[nlp]; tc[s*3+o]=s2*3+o2
    MOVEC[m]=tc
    te=[0]*24
    for s in range(12):
        for o in range(2):
            lp=ESLOT[s][o]; nlp=EPERM[m][lp]; s2,o2=EPOS2SO[nlp]; te[s*2+o]=s2*2+o2
    MOVEE[m]=te
SOLVED=(tuple(p*3 for p in range(8)), tuple(p*2 for p in range(12)))
def apply(state,m):
    C,E=state; tc=MOVEC[m]; te=MOVEE[m]
    return (tuple(tc[C[p]] for p in range(8)), tuple(te[E[p]] for p in range(12)))
def applyseq(state,seq):
    for m in seq: state=apply(state,m)
    return state
# queries
def corner_loc(state,piece):
    c=state[0][piece]; return (c//3,c%3)
def edge_loc(state,piece):
    c=state[1][piece]; return (c//2,c%2)
def corner_solved(state,slot): return state[0][slot]==slot*3
def edge_solved(state,slot): return state[1][slot]==slot*2
def corner_at(state,slot):
    C=state[0]
    for p in range(8):
        if C[p]//3==slot: return (p,C[p]%3)
def edge_at(state,slot):
    E=state[1]
    for p in range(12):
        if E[p]//2==slot: return (p,E[p]%2)

if __name__=="__main__":
    # verify against sticker/facelet model equivalence
    from cube_core import apply as fap
    def fseq(col,seq):
        st=col[:]
        for m in seq:
            p=MOVEP[m]; ns=[0]*N
            for i in range(N): ns[p[i]]=st[i]
            st=ns
        return st
    fm=[f+s for f in FACES for s in ('',"'","2")]
    UD={FIDX['U'],FIDX['D']}
    def decode_from_facelet(col):
        cs=[0]*8; es=[0]*12
        for s in range(8):
            y,x,z=[corner_sids[p] for p in CSLOT[s]]
            trip=[col[y],col[x],col[z]]
            mask=0
            for c in trip: mask|=(1<<c)
            piece=[i for i,f in enumerate(CORNERS) if sum(1<<FIDX[ff] for ff in f)==mask][0]
            ori=0 if trip[0] in UD else (1 if trip[1] in UD else 2)
            cs[piece]=s*3+ori
        for s in range(12):
            p0,p1=[edge_sids[q] for q in ESLOT[s]]
            cols=[col[p0],col[p1]]; mask=(1<<cols[0])|(1<<cols[1])
            piece=[i for i,f in enumerate(EDGES) if sum(1<<FIDX[ff] for ff in f)==mask][0]
            fs=EDGES[piece]
            prim=FIDX['U'] if 'U' in fs else (FIDX['D'] if 'D' in fs else (FIDX['F'] if 'F' in fs else FIDX['B']))
            ori=0 if cols[0]==prim else 1
            es[piece]=s*2+ori
        return (tuple(cs),tuple(es))
    bad=0
    for _ in range(3000):
        seq=[random.choice(fm) for _ in range(random.randint(1,30))]
        want=decode_from_facelet(fseq(SOL_COL[:],seq))
        got=applyseq(SOLVED,seq)
        if got!=want: bad+=1
    print(f"piece-indexed vs facelet: {3000-bad}/3000")
    def inv(m): return m[:-1] if m.endswith("'") else (m if m.endswith("2") else m+"'")
    ok=all(applyseq(applyseq(SOLVED,[random.choice(fm) for _ in range(25)]) ,
                    [] ) is not None for _ in range(1))
    okinv=True
    for _ in range(500):
        seq=[random.choice(fm) for _ in range(25)]
        st=applyseq(SOLVED,seq); st=applyseq(st,[inv(x) for x in reversed(seq)])
        if st!=SOLVED: okinv=False;break
    print("scramble/inverse:",okinv)
    assert all(corner_solved(SOLVED,i) for i in range(8)) and all(edge_solved(SOLVED,i) for i in range(12))
