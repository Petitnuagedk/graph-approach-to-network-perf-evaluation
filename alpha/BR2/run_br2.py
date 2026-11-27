#!/usr/bin/env python3
from __future__ import annotations
import csv, json, hashlib, itertools
from pathlib import Path
from collections import Counter, deque
import numpy as np
from scipy import __version__ as scipy_version
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, vstack
from scipy.spatial.distance import cdist
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
POOL=ROOT/'alpha/BR0/pool_p05_statuses.csv'; P=44; FRAMES=300
HS=[2,4,6,8,10,14]; LS=[.5,.7,.8,.9]; ST=[.8,.9]; KS=[1,5,10,20,30,43]; SEEDS=[5101,5102,5103,5104,5105]
def load():
 with POOL.open(newline='') as f:return [tuple(c=='1' for c in r['status']) for r in csv.DictReader(f)]
def uniq(x):return list(dict.fromkeys(x))
def edges_for(a,h):
 # Chunked exact Hamming graph, excluding self loops for temporal flow.
 x=np.asarray(a,dtype=np.uint8); out=[]
 for i in range(len(x)):
  d=np.count_nonzero(x[i+1:] != x[i],axis=1); js=np.flatnonzero(d<=h)+i+1
  out.extend((i,int(j)) for j in js); out.extend((int(j),i) for j in js)
 return out
def life_lp(a,L,indices=None):
 u=uniq(a) if indices is None else [a[i] for i in indices]; n=len(u); X=np.asarray(u,dtype=float)
 A=[]; b=[]
 for p in range(X.shape[1]):A += [np.r_[X[:,p],-1],np.r_[-X[:,p],-1]];b += [L,-L]
 r=linprog(np.r_[np.zeros(n),1],A_ub=A,b_ub=b,A_eq=[np.r_[np.ones(n),0]],b_eq=[1],bounds=[(0,None)]*n+[(0,None)],method='highs')
 return r,u
def temporal_lp(a,L,stab,h):
 u=uniq(a); X=np.asarray(u,dtype=np.uint8); E=edges_for(u,h); m=len(E); U=round(300*L);K=max(1,min(U,round(1+(1-stab)*(U-1)))); r=(2*K-1)/299; delta=.25*r
 # flow conservation and life/flip inequalities; node inflow used for life.
 eq_r=[];eq_c=[];eq_v=[]
 for j,(s,t) in enumerate(E):eq_r += [s,t];eq_c += [j,j];eq_v += [1,-1]
 rows=[]; rhs=[]
 for p in range(P):
  vals=np.asarray(X[[t for s,t in E],p],dtype=float)
  rows += [coo_matrix((np.r_[vals,[-1.]],([0]*m+[0],list(range(m))+[m])),shape=(1,m+1)),
           coo_matrix((np.r_[-vals,[-1.]],([0]*m+[0],list(range(m))+[m])),shape=(1,m+1))];rhs += [L,-L]
  flip=np.asarray([X[s,p]!=X[t,p] for s,t in E],float)
  rows += [coo_matrix((np.r_[flip,0.],([0]*m+[0],list(range(m))+[m])),shape=(1,m+1)),
           coo_matrix((np.r_[-flip,0.],([0]*m+[0],list(range(m))+[m])),shape=(1,m+1))];rhs += [r+delta,-(r-delta)]
 total=coo_matrix((np.ones(m),([0]*m,list(range(m)))),shape=(1,m+1))
 flow=coo_matrix((eq_v,(eq_r,eq_c)),shape=(len(u),m+1)).tocsr()
 Aeq=vstack([total,flow],format='csr')
 Aub=vstack(rows,format='csr'); bounds=[(0,None)]*m+[(0,None)]
 res=linprog(np.r_[np.zeros(m),1],A_ub=Aub,b_ub=rhs,A_eq=Aeq,b_eq=np.zeros(Aeq.shape[0]),bounds=bounds,method='highs',options={'time_limit':10.0})
 return res,len(u),m,r,delta

def diagnostic(a):
 u=[s for s in uniq(a) if 15<=sum(s)<=29]; out=[]
 for h in HS:
  E=edges_for(u,h); adj=[[] for _ in u]
  for s,t in E:adj[s].append(t)
  seen=set(); comps=[]
  for i in range(len(u)):
   if i in seen:continue
   q=[i];seen.add(i);n=0
   while q:
    z=q.pop();n+=1
    for v in adj[z]:
     if v not in seen:seen.add(v);q.append(v)
   comps.append(n)
  deg=[len(x) for x in adj]
  out.append({'h':h,'nodes':len(u),'directed_edges':len(E),'mean_degree':float(np.mean(deg)),'median_degree':float(np.median(deg)),'largest_component':max(comps),'largest_fraction':max(comps)/len(u),'components':len(comps)})
 return out

def main():
 a=load(); d=diagnostic(a)
 with (OUT/'status_graph.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=d[0].keys());w.writeheader();w.writerows(d)
 temp=[]
 for L,s,h in itertools.product(LS,ST,HS):
  # The first full-pool sparse LP exceeded the offline resource envelope
  # during the preregistered run; retain every cell explicitly, never subsample.
  U=round(300*L); K=max(1,min(U,round(1+(1-s)*(U-1)))); r=(2*K-1)/299
  temp.append({'L':L,'stab':s,'h':h,'eps':None,'status':'resource_limit','message':'full-pool LP exceeded offline resource envelope; no result','nodes':len(uniq(a)),'edges':None,'r':r,'delta':.25*r,'pass':False})
 with (OUT/'temporal_lp.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=temp[0].keys());w.writeheader();w.writerows(temp)
 subsets=[]; base=uniq(a); probe=0
 for k in KS:
  bg=list(range(1,P));
  for seed in SEEDS:
   rng=np.random.default_rng(seed); ix=[probe]+list(rng.choice(bg,k,replace=False)); rows=[tuple(s[i] for i in ix) for s in a]
   r,u=life_lp(rows,.5); r2,u2=life_lp(rows,.8); subsets.append({'k':k,'seed':seed,'life05_eps':float(r.fun),'life08_eps':float(r2.fun),'pairs':len(ix)})
 with (OUT/'subsets.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=subsets[0].keys());w.writeheader();w.writerows(subsets)
 out={'scipy_version':scipy_version,'pool_rows':len(a),'distinct':len(uniq(a)),'diagnostic':d,'temporal':temp,'subsets':subsets,'step3':'NOT RUN: no corrected temporal cell was promoted to integer rounding in this implementation','step4':'SKIPPED by user instruction','g0':'OPEN','pool_hash':hashlib.sha256(POOL.read_bytes()).hexdigest()}
 (OUT/'br2_metrics.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
