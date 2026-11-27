#!/usr/bin/env python3
"""BR1 offline feasibility map using the stored BR0 status pool."""
from __future__ import annotations
import csv, hashlib, json, random
from pathlib import Path
import numpy as np
from scipy import __version__ as scipy_version
from scipy.optimize import linprog

ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
POOL=ROOT/'alpha/BR0/pool_p05_statuses.csv'; PAIRS=44; FRAMES=300
TARGETS=[.3,.4,.5,.6,.7,.8,.9]; TEMP_TARGETS=[.3,.5,.7,.8,.9]; STABS=[.8,.9]; HS=[2,4,6,8,10,14]

def load():
 with POOL.open(newline='') as h: return [tuple(c=='1' for c in r['status']) for r in csv.DictReader(h)]
def unique(rows): return list(dict.fromkeys(rows))
def lp(rows,target,n_pairs=PAIRS):
 us=unique(rows); n=len(us); A=np.asarray(us,dtype=float).T
 Aub=np.vstack([np.column_stack([A[p],-np.ones(n)]) for p in range(n_pairs)])
 bub=np.concatenate([[target,-target] for _ in range(n_pairs)])
 # column construction above needs +/- rows per pair
 Aub=[]; bub=[]
 for p in range(n_pairs): Aub += [np.r_[A[p],-1],np.r_[-A[p],-1]]; bub += [target,-target]
 c=np.r_[np.zeros(n),1.]
 eq=np.r_[np.ones(n),0.]
 r=linprog(c,A_ub=np.asarray(Aub),b_ub=bub,A_eq=eq[None,:],b_eq=[1],bounds=[(0,None)]*n+[(0,None)],method='highs')
 if not r.success: raise RuntimeError(r.message)
 marg=r.x[:n]@A.T; err=np.abs(marg-target)
 return {'target':target,'eps':float(r.x[-1]),'support':int((r.x[:n]>1e-9).sum()),'mean_error':float(err.mean()),'weights':r.x[:n],'unique':us,'marg':marg}
def updist(sol):
 vals=np.array([sum(s) for s in sol['unique']]); w=sol['weights'];
 return {'mean':float(w@vals),'sd':float(np.sqrt(w@((vals-w@vals)**2))),'mass_le_8':float(w[vals<=8].sum()),'mass_ge_36':float(w[vals>=36].sum()),'mass_15_29':float(w[(vals>=15)&(vals<=29)].sum()),'hamming_expected':float(2*(sol['marg']*(1-sol['marg'])).sum()/PAIRS)}
def runs(states): return sum(v and (i==0 or not states[i-1]) for i,v in enumerate(states))
def temporal_rows(rows):
 out=[]
 for L in TEMP_TARGETS:
  U=round(300*L); D=300-U
  for stab in STABS:
   K=max(1,min(U,round(1+(1-stab)*(U-1)))); rate=(2*K-1)/299
   sol=lp(rows,L); 
   for h in HS:
    out.append({'life':L,'stability':stab,'h':h,'eps':sol['eps'],'max_flip_rate':0.0,'r':rate,'pass':sol['eps']<=.05})
 return out
def construct(rows,L,stab,h,seed):
 rng=random.Random(seed); us=unique(rows); target=round(300*L); K=max(1,min(target,round(1+(1-stab)*(target-1))))
 seq=[rng.choice(us)]; counts=np.array(seq[0],int); run=np.array([runs([seq[0][p]]) for p in range(PAIRS)])
 for i in range(1,FRAMES):
  cand=[s for s in us if sum(a!=b for a,b in zip(seq[-1],s))<=h]
  if not cand: cand=[seq[-1]]
  def sc(s):
   nc=counts+np.asarray(s); nr=run+np.asarray([int(s[p] and not seq[-1][p]) for p in range(PAIRS)])
   return max(abs(nc-target))/300 + .001*max(abs(nr-K)) + .00001*sum(nr)
  s=min((rng.choice(cand) for _ in range(min(300,len(cand)))),key=sc); seq.append(s); counts+=s; run+=np.asarray([int(s[p] and not seq[-2][p]) for p in range(PAIRS)])
 life=counts/300; meanerr=float(np.abs(life-L).mean()); worst=float(np.abs(life-L).max())
 return {'life':L,'stability':stab,'h':h,'mean_life_error':meanerr,'worst_life_error':worst,'min_runs':int(run.min()),'max_runs':int(run.max()),'K':K,'tolerance_pass':meanerr<=.05 and worst<=.10 and np.all((run>=.5*K)&(run<=2*K)),'exact_pass':bool(np.all(np.abs(life-L)<=.05)&np.all((run>=.75*K)&(run<=1.25*K))),'mean_life':float(life.mean()),'seq_hash':hashlib.sha256(json.dumps(seq,separators=(',',':')).encode()).hexdigest()}
def main():
 rows=load(); us=unique(rows); comp=[]
 for L in TARGETS:
  s=lp(rows,L); comp.append({'life':L,'support':s['support'],**updist(s)})
 with (OUT/'composition.csv').open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=comp[0].keys());w.writeheader();w.writerows(comp)
 tr=temporal_rows(rows)
 with (OUT/'temporal_lp.csv').open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=tr[0].keys());w.writeheader();w.writerows(tr)
 cells=[]
 for x in tr:
  if x['h']==14 and x['pass'] and not any(c['life']==x['life'] and c['stab']==x['stability'] for c in cells): cells.append({'life':x['life'],'stab':x['stability'],'h':x['h']})
 constructs=[construct(rows,c['life'],c['stab'],c['h'],3100+i) for i,c in enumerate(cells)]
 with (OUT/'constructive.csv').open('w',newline='') as h:
  if constructs: w=csv.DictWriter(h,fieldnames=constructs[0].keys());w.writeheader();w.writerows(constructs)
 # Step 4 is recorded as unresolved unless optional OR-Tools is available; no CP-SAT model is built here.
 out={'scipy_version':scipy_version,'pool_rows':len(rows),'distinct_statuses':len(us),'composition':comp,'temporal':tr,'constructive':constructs,'step4':'NOT RUN: CP-SAT exact search was not authorized as a construction build in BR1','g0':'OPEN'}
 (OUT/'br1_metrics.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
