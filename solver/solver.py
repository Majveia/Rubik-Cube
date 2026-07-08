import cube as K
from cube import (SOLVED, apply, applyseq, corner_loc, edge_loc, corner_at, edge_at,
                  corner_solved, edge_solved, CORNERS, EDGES, FACES)
from collections import deque
import random, time

Q3=lambda f:[f,f+"'",f+"2"]
ALL18=[m for f in FACES for m in Q3(f)]
def parse(s): return s.split()
def cslot(*fs):
    for i,c in enumerate(CORNERS):
        if set(c)==set(fs): return i
def eslot(a,b):
    for i,c in enumerate(EDGES):
        if set(c)=={a,b}: return i
def slot_faces(kind,i): return CORNERS[i] if kind=='c' else EDGES[i]
def solved_slot(state,kind,i): return corner_solved(state,i) if kind=='c' else edge_solved(state,i)
def cur_corner_slot(state,piece): return state[0][piece]//3
def cur_edge_slot(state,piece): return state[1][piece]//2

def all_solved(must):
    return lambda st: all((st[0][i]==i*3) if k=='c' else (st[1][i]==i*2) for k,i in must)

def bfs(state,allowed,tracked,goal_fn,max_depth,node_cap=2000000):
    C=[('c',i) for k,i in tracked if k=='c']; E=[('e',i) for k,i in tracked if k=='e']
    ci=[i for k,i in tracked if k=='c']; ei=[i for k,i in tracked if k=='e']
    def sig(st):
        a=st[0]; b=st[1]
        return (tuple(a[i] for i in ci), tuple(b[i] for i in ei))
    if goal_fn(state): return []
    seen={sig(state)}; fr=deque([(state,())]); cnt=0
    while fr:
        st,path=fr.popleft()
        if len(path)>=max_depth: continue
        for m in allowed:
            ns=apply(st,m)
            if goal_fn(ns): return list(path)+[m]
            g=sig(ns)
            if g in seen: continue
            seen.add(g); fr.append((ns,path+(m,))); cnt+=1
            if cnt>node_cap: return None
    return None

# ---------- last layer macros + precomputed table ----------
RAW_MACROS={'U':'U','U2':'U2',"U'":"U'",
 'EO':"F R U R' U' F'", 'Sune':"R U R' U R U2 R'", 'AntiSune':"R U2 R' U' R U' R'",
 'Tperm':"R U R' U' R' F R2 U' R' U' R U R' F'", 'Ua':"R U' R U R U R U' R' U' R2",
 'Ub':"R2 U R U R' U' R' U' R' U R'", 'Aperm':"R' F R' B2 R F' R' B2 R2",
 'Yperm':"F R U' R' U' R U R' F' R U R' U' R' F R F'"}
F2L_SLOTS=[('e',eslot('D',f)) for f in 'FRBL']+[('c',cslot('D',*p)) for p in [('F','R'),('F','L'),('B','L'),('B','R')]]+[('e',eslot(*e)) for e in [('F','R'),('F','L'),('B','R'),('B','L')]]
def preserves_f2l(seq):
    try: st=applyseq(SOLVED,seq)
    except KeyError: return False
    return all(solved_slot(st,k,i) for k,i in F2L_SLOTS)
MACROS={n:parse(s) for n,s in RAW_MACROS.items() if preserves_f2l(parse(s))}
def inv_moves(seq):
    out=[]
    for m in reversed(seq):
        out.append(m[:-1] if m.endswith("'") else (m if m.endswith("2") else m+"'"))
    return out
LL_C=[0,1,2,3]; LL_E=[0,1,2,3]
def ll_sig(st): return (tuple(st[0][i] for i in LL_C), tuple(st[1][i] for i in LL_E))
_LLTAB=None
def build_ll_table():
    global _LLTAB
    ssig=ll_sig(SOLVED); parent={ssig:None}; fr=deque([(SOLVED,ssig)]); names=list(MACROS)
    while fr:
        st,sg=fr.popleft()
        for nm in names:
            ns=applyseq(st,MACROS[nm]); nsg=ll_sig(ns)
            if nsg in parent: continue
            parent[nsg]=(sg,nm); fr.append((ns,nsg))
    _LLTAB=(parent,ssig); return len(parent)
def solve_LL(state):
    if _LLTAB is None: build_ll_table()
    parent,ssig=_LLTAB; sg=ll_sig(state)
    if sg not in parent: return None
    fwd=[]; cur=sg
    while parent[cur] is not None:
        psg,nm=parent[cur]; fwd.append(nm); cur=psg
    fwd.reverse(); seq=[]
    for nm in fwd: seq+=MACROS[nm]
    return inv_moves(seq)

DE_CROSS=[eslot('D',f) for f in 'FRBL']
def cross_key(st): return tuple(st[1][i] for i in DE_CROSS)
_CROSSTAB=None
def build_cross_table():
    global _CROSSTAB
    ssig=cross_key(SOLVED); parent={ssig:None}; fr=deque([(SOLVED,ssig)])
    while fr:
        st,sg=fr.popleft()
        for m in ALL18:
            ns=apply(st,m); k=cross_key(ns)
            if k in parent: continue
            parent[k]=(sg,m); fr.append((ns,k))
    _CROSSTAB=parent; return len(parent)
def solve_cross(state):
    if _CROSSTAB is None: build_cross_table()
    k=cross_key(state); 
    if k not in _CROSSTAB: return None
    fwd=[]; cur=k
    while _CROSSTAB[cur] is not None:
        psg,m=_CROSSTAB[cur]; fwd.append(m); cur=psg
    fwd.reverse()
    return inv_moves(fwd)

FIRST_LAYER=[('e',eslot('D',f)) for f in 'FRBL']+[('c',cslot('D',*p)) for p in [('F','R'),('F','L'),('B','L'),('B','R')]]
def preserves_first_layer(seq):
    try: st=applyseq(SOLVED,seq)
    except KeyError: return False
    return all(solved_slot(st,k,i) for k,i in FIRST_LAYER)
MID_RAW=['U','U2',"U'",
 "F2 U2 F U2 F2","F2 U2 F' U2 F2","B2 U2 B U2 B2","B2 U2 B' U2 B2",
 "U R U' R' U' F' U F","U' L' U L U F U' F'","U' B' U B U R U' R'","U B U' B' U' L' U L",
 "R U R' U' R U R' U' R U R'","F U F' U' F U F' U' F U F'",
 "U F' U' F U R U' R'","U' F U F' U' L' U L","d R U' R' U R U' R'"]
def norm_macro(s):
    seq=[]
    for tok in s.split():
        if tok[0] in 'ULFRBD' or tok[0] in 'xyz': seq.append(tok)
        else: return None
    return seq
MID_MACROS={}
for s in MID_RAW:
    seq=s.split()
    if all(m in K.MOVEC or m in ('d',"d'") for m in [t for t in seq]):
        pass
# keep only macros whose moves are all valid face moves and that preserve first layer
MID_MACROS={}
for s in MID_RAW:
    seq=s.split()
    if all(m in K.MOVEC for m in seq) and preserves_first_layer(seq):
        MID_MACROS[s]=seq
MID_E=[8,9,10,11]
def mid_key(st): return tuple(st[1][i] for i in MID_E)
_MIDTAB=None
def build_mid_table():
    global _MIDTAB
    ssig=mid_key(SOLVED); parent={ssig:None}; fr=deque([(SOLVED,ssig)]); names=list(MID_MACROS)
    while fr:
        st,sg=fr.popleft()
        for nm in names:
            ns=applyseq(st,MID_MACROS[nm]); k=mid_key(ns)
            if k in parent: continue
            parent[k]=(sg,nm); fr.append((ns,k))
    _MIDTAB=parent; return len(parent)
def solve_middle_tab(state):
    if _MIDTAB is None: build_mid_table()
    k=mid_key(state)
    if k not in _MIDTAB: return None
    fwd=[]; cur=k
    while _MIDTAB[cur] is not None:
        psg,nm=_MIDTAB[cur]; fwd.append(nm); cur=psg
    fwd.reverse(); seq=[]
    for nm in fwd: seq+=MID_MACROS[nm]
    return inv_moves(seq)

class Solver:
    def __init__(self,state):
        self.state=state; self.moves=[]; self.stages=[]
    def do(self,seq,label):
        for m in seq:
            self.state=apply(self.state,m); self.moves.append(m)
        if seq: self.stages.append((label,list(seq)))
    def cross(self):
        sol=solve_cross(self.state)
        assert sol is not None,"cross"; self.do(sol,'White cross')
    def first_corners(self):
        cross=[('e',eslot('D',f)) for f in 'FRBL']; done=[]
        for c in [('D','F','R'),('D','F','L'),('D','B','L'),('D','B','R')]:
            ci=cslot(*c); must=cross+done+[('c',ci)]
            cs=cur_corner_slot(self.state,ci)
            if cs>=4:
                Xf=[f for f in CORNERS[cs] if f!='D']
                allowed=[m for f in ['U']+Xf for m in Q3(f)]
                goal=lambda st,pre=cross+done,ci=ci: (st[0][ci]//3<4 and all(solved_slot(st,k,i) for k,i in pre))
                sol=bfs(self.state,allowed,must,goal,8)
                assert sol is not None,("extract",c); self.do(sol,f'Setup {"".join(c)}')
            sides=[f for f in c if f!='D']
            allowed=[m for f in ['U']+sides for m in Q3(f)]
            sol=bfs(self.state,allowed,must,all_solved(must),9)
            assert sol is not None,("insert",c); self.do(sol,f'White corner {"".join(c)}'); done.append(('c',ci))
    def middle(self):
        sol=solve_middle_tab(self.state)
        if sol is not None:
            self.do(sol,'Middle layer'); return
        self.middle_bfs()
    def middle_bfs(self):
        fl=[('e',eslot('D',f)) for f in 'FRBL']+[('c',cslot('D',*p)) for p in [('F','R'),('F','L'),('B','L'),('B','R')]]
        mids=[('F','R'),('F','L'),('B','R'),('B','L')]
        for _ in range(20):
            if all(edge_solved(self.state,eslot(*e)) for e in mids): break
            sm=[('e',eslot(*e)) for e in mids if edge_solved(self.state,eslot(*e))]
            done=False
            for e in mids:
                ei=eslot(*e)
                if edge_solved(self.state,ei): continue
                if cur_edge_slot(self.state,ei)<4:
                    allowed=[m for f in ['U']+list(e) for m in Q3(f)]
                    must=fl+sm+[('e',ei)]
                    sol=bfs(self.state,allowed,must,all_solved(must),9)
                    if sol is not None: self.do(sol,f'Middle edge {"".join(e)}'); done=True; break
            if done: continue
            for e in mids:
                ei=eslot(*e)
                if edge_solved(self.state,ei): continue
                allowed=[m for f in ['U']+list(e) for m in Q3(f)]
                goal=lambda st,pre=fl+sm,ei=ei: (st[1][ei]//2<4 and all(solved_slot(st,k,i) for k,i in pre))
                sol=bfs(self.state,allowed,fl+sm+[('e',ei)],goal,8)
                if sol is not None: self.do(sol,'Middle setup'); done=True; break
            if not done: break
    def last_layer(self):
        sol=solve_LL(self.state)
        assert sol is not None,"LL"; self.do(sol,'Last layer')
    def solved(self):
        return all(corner_solved(self.state,i) for i in range(8)) and all(edge_solved(self.state,i) for i in range(12))

def rand_scramble(n=25): return [random.choice(ALL18) for _ in range(n)]

if __name__=="__main__":
    t0=time.time(); print("LL table states:",build_ll_table(),f"({time.time()-t0:.1f}s)")
    random.seed(0); ok=0; fail=[]; mv=[]; stimes=[]; t0=time.time(); NT=300
    for t in range(NT):
        sc=rand_scramble(); s=Solver(applyseq(SOLVED,sc)); st=time.time()
        try:
            s.cross(); s.first_corners(); s.middle()
            if not all(edge_solved(s.state,eslot(*e)) for e in [('F','R'),('F','L'),('B','R'),('B','L')]):
                fail.append((t,'f2l')); continue
            s.last_layer()
            if s.solved(): ok+=1; mv.append(len(s.moves)); stimes.append(time.time()-st)
            else: fail.append((t,'notsolved'))
        except AssertionError as e: fail.append((t,str(e)))
    dt=time.time()-t0
    print(f"FULL solve: {ok}/{NT} in {dt:.1f}s"+(f"; per-solve avg {sum(stimes)/len(stimes)*1000:.1f}ms max {max(stimes)*1000:.0f}ms; moves avg {sum(mv)/len(mv):.0f} max {max(mv)}" if mv else ""))
    for f in fail[:8]: print("fail",f)

AMT={'':1,"2":2,"'":3}; INV_AMT={1:'',2:'2',3:"'"}
def simplify(seq):
    st=[]
    for m in seq:
        f=m[0]; a=AMT[m[1:]]
        if st and st[-1][0]==f:
            na=(st[-1][1]+a)%4
            if na==0: st.pop()
            else: st[-1]=(f,na)
        else:
            st.append((f,a))
    return [f+INV_AMT[a] for f,a in st]

def full_solve(scramble):
    s=Solver(applyseq(SOLVED,scramble))
    s.cross(); s.first_corners(); s.middle(); s.last_layer()
    assert s.solved()
    # group stages into 4 teaching phases
    phases=[]
    cross=[]; corners=[]; mid=[]; ll=[]
    for label,mv in s.stages:
        if label=='White cross': cross+=mv
        elif label.startswith('White corner') or label.startswith('Setup'): corners+=mv
        elif label.startswith('Middle'): mid+=mv
        elif label=='Last layer': ll+=mv
    return {'scramble':scramble,
            'phases':[('cross',simplify(cross)),('corners',simplify(corners)),
                      ('middle',simplify(mid)),('last',simplify(ll))]}
