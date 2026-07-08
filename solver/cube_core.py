"""Rubik's cube engine — move permutations generated from 3D geometry (no hand tables).
Internal solved convention: faces U R F D L B. First layer built on D, last layer on U.
"""
import numpy as np, itertools, random

FACES = ['U','R','F','D','L','B']
NORMALS = {'U':(0,1,0),'D':(0,-1,0),'F':(0,0,1),'B':(0,0,-1),'R':(1,0,0),'L':(-1,0,0)}
NORM2FACE = {v:k for k,v in NORMALS.items()}

# Build 54 stickers: each on a cubie (outer coord along its normal). id order = FACES x 9.
stickers=[]  # each: dict(cubie=(x,y,z), normal=(nx,ny,nz), face=face_letter)
for f in FACES:
    n=NORMALS[f]
    # in-plane axes
    axis=[i for i in range(3) if n[i]!=0][0]
    other=[i for i in range(3) if i!=axis]
    for a in (-1,0,1):
        for b in (-1,0,1):
            c=[0,0,0]; c[axis]=n[axis]; c[other[0]]=a; c[other[1]]=b
            stickers.append({'cubie':tuple(c),'normal':n,'face':f})

KEY=lambda s:(s['cubie'],s['normal'])
key2id={KEY(s):i for i,s in enumerate(stickers)}
N=len(stickers); assert N==54

def rot(vec,axis,k):
    """rotate integer vector by k*90deg about +axis (0=x,1=y,2=z), right-hand rule."""
    x,y,z=vec
    for _ in range(k%4):
        if axis==0: x,y,z=x,-z,y
        elif axis==1: x,y,z=z,y,-x
        else: x,y,z=-y,x,z
    return (x,y,z)

AXIS={'x':0,'y':1,'z':2}
# A face move rotates the layer whose cubie coord along the face-normal axis == n[axis].
def gen_face_perm(face, k):
    n=NORMALS[face]; ax=[i for i in range(3) if n[i]!=0][0]; sign=n[ax]
    perm=list(range(N))
    for i,s in enumerate(stickers):
        if s['cubie'][ax]==sign:   # sticker on this layer
            nc=rot(s['cubie'],ax,k); nn=rot(s['normal'],ax,k)
            j=key2id[(nc,nn)]
            perm[i]=j
    return perm  # perm[i]=where sticker i goes

def gen_cube_rot(axis_letter,k):
    ax=AXIS[axis_letter]; perm=list(range(N))
    for i,s in enumerate(stickers):
        nc=rot(s['cubie'],ax,k); nn=rot(s['normal'],ax,k)
        perm[i]=key2id[(nc,nn)]
    return perm

# Calibrate handedness: standard face turn = clockwise viewed from OUTSIDE the face.
# For +axis faces (U,R,F) that's k=-1 (=3) about +axis; for -axis faces (D,L,B) it's k=+1 about +axis.
def face_quarter_k(face):
    n=NORMALS[face]; ax=[i for i in range(3) if n[i]!=0][0]; sign=n[ax]
    # clockwise from outside (+normal): rotation by -90 about +normal-direction
    # about +axis, +normal along +axis -> k=3 ; along -axis -> k=1
    return 3 if sign>0 else 1

MOVES={}
for f in FACES:
    kq=face_quarter_k(f)
    MOVES[f]=gen_face_perm(f,kq)
    MOVES[f+"'"]=gen_face_perm(f,(kq*3)%4)
    MOVES[f+"2"]=gen_face_perm(f,(kq*2)%4)
for axl in 'xyz':
    MOVES[axl]=gen_cube_rot(axl,3 if axl in 'xyz' else 1)  # x,y,z = clockwise looking along + axis
    MOVES[axl+"'"]=gen_cube_rot(axl,1)
    MOVES[axl+"2"]=gen_cube_rot(axl,2)
# redefine x,y,z properly as +90 CW looking from + end (k=3 about +axis to match face convention)
for axl in 'xyz':
    MOVES[axl]=gen_cube_rot(axl,3)
    MOVES[axl+"'"]=gen_cube_rot(axl,1)
    MOVES[axl+"2"]=gen_cube_rot(axl,2)

SOLVED=list(range(N))
def apply(state,move):
    p=MOVES[move]; ns=state[:]  # ns[p[i]] = state[i]
    for i in range(N): ns[p[i]]=state[i]
    return ns
def apply_seq(state,seq):
    for m in seq: state=apply(state,m)
    return state
def face_of(state,face,pos_index):  # helper not used heavily
    pass

# ---- Invariant tests ----
def col(state,i): return stickers[i]['face']  # SOLVED color label of the sticker currently at slot i is stickers[state? ] 
# color currently shown at slot i = original face of the sticker now occupying slot i
def shown(state,i): 
    # find sticker whose destination is i? state maps slot->? We stored state as: state[slot]=sticker_original_id? 
    return stickers[state[i]]['face']

# We used ns[p[i]]=state[i]; interpret state[slot]=original sticker id occupying that slot.
def check():
    # 1) each move order 4
    for f in FACES:
        s=SOLVED[:]
        for _ in range(4): s=apply(s,f)
        assert s==SOLVED, ("order4",f)
    # 2) move then prime = identity
    for f in FACES:
        s=apply(apply(SOLVED[:],f),f+"'")
        assert s==SOLVED,("inv",f)
    # 3) f2 == f f
    for f in FACES:
        assert apply(SOLVED[:],f+"2")==apply(apply(SOLVED[:],f),f),("dbl",f)
    # 4) handedness: U should send UF sticker to UL slot.
    # slot for UF top sticker: face U, cubie (0,1,1) normal (0,1,0)
    uf=key2id[((0,1,1),(0,1,0))]; ul=key2id[((-1,1,0),(0,1,0))]
    s=apply(SOLVED[:],'U')
    # after U, which original sticker sits at ul slot? s[ul]. It should be the UF sticker (id uf).
    assert s[ul]==uf, ("U-handedness", s[ul], uf, ul)
    # 5) random scramble then inverse returns solved
    inv={"":""}
    def invmove(m):
        if m.endswith("'"): return m[:-1]
        if m.endswith("2"): return m
        return m+"'"
    for _ in range(200):
        seq=[random.choice([f+suf for f in FACES for suf in ('',"'","2")]) for _ in range(25)]
        s=apply_seq(SOLVED[:],seq)
        s=apply_seq(s,[invmove(m) for m in reversed(seq)])
        assert s==SOLVED,"scramble/inverse"
    # 6) x2 sanity: U center goes to D
    s=apply(SOLVED[:],'x2')
    uc=key2id[((0,1,0),(0,1,0))]; dc=key2id[((0,-1,0),(0,-1,0))]
    assert stickers[s[dc]]['face']=='U',"x2 flip"
    print("ALL MOVE INVARIANTS PASS")
check()
np.save('moves.npy', {m:MOVES[m] for m in MOVES}, allow_pickle=True)
print("faces:",FACES,"| #moves:",len(MOVES))
