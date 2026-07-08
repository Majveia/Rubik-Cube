import pickle, random, json, solver
from cube import SOLVED, applyseq, apply
solver._LLTAB=pickle.load(open('lltab.pkl','rb'))
solver._CROSSTAB=pickle.load(open('crosstab.pkl','rb'))
solver._MIDTAB=pickle.load(open('midtab.pkl','rb'))
from solver import full_solve, rand_scramble

def verify(scr,phases):
    st=applyseq(SOLVED,scr)
    for _,mv in phases:
        for m in mv: st=apply(st,m)
    return st==SOLVED

random.seed(2024)
pool=[]
for _ in range(600):
    scr=rand_scramble(random.choice([12,15,18,20]))
    d=full_solve(scr)
    assert verify(scr,d['phases'])
    total=sum(len(mv) for _,mv in d['phases'])
    # require all four phases non-trivial-ish and cross present
    if all(len(mv)>0 for _,mv in d['phases']):
        pool.append((total,d))
pool.sort(key=lambda x:x[0])
# pick a spread: a few short, several medium
picks=[]
picks+= [pool[i] for i in range(0,3)]                       # shortest 3 (gentle)
picks+= [pool[len(pool)//4], pool[len(pool)//3], pool[len(pool)//2]]
picks+= [pool[int(len(pool)*0.6)], pool[int(len(pool)*0.7)], pool[int(len(pool)*0.8)]]
# de-dup by scramble
seen=set(); solves=[]
for total,d in picks:
    key=tuple(d['scramble'])
    if key in seen: continue
    seen.add(key)
    solves.append({'scramble':d['scramble'],
                   'phases':[{'name':n,'moves':mv} for n,mv in d['phases']],
                   'total':total})
out={'faceShades':{'U':6,'D':1,'F':2,'B':5,'R':3,'L':4},
     'shadesEnhanced':['#FCFCFA','#C4C4C1','#8C8C89','#565654','#333331','#121211'],
     'shadesTrue':['#F2F2F0','#C9C9C7','#9C9C9A','#7A7A78','#4E4E4C','#262625'],
     'solves':solves}
json.dump(out,open('solves.json','w'))
print("exported",len(solves),"solves; totals:",[s['total'] for s in solves])
for s in solves[:2]:
    print(" scramble:",' '.join(s['scramble']))
    for ph in s['phases']: print("   ",ph['name'],len(ph['moves']),' '.join(ph['moves'][:14]),'...')
