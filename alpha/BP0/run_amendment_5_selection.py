#!/usr/bin/env python3
from __future__ import annotations
import csv, math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
IN=HERE/'amendment_3'; OUT=HERE/'amendment_5'; OUT.mkdir(exist_ok=True)

def main():
 with (IN/'metrics_amendment_3.csv').open(newline='') as f: rows=[r for r in csv.DictReader(f) if r['source']=='Y' and r['family']=='geodesic' and r['status']=='success']
 for r in rows:r['edge_up']=float(r['mean_edge_up_fraction'])
 rows.sort(key=lambda r:(r['edge_up'],r['trace_id']))
 cuts=np.quantile([r['edge_up'] for r in rows],[1/3,2/3])
 for r in rows:r['density_stratum']=1 if r['edge_up']<=cuts[0] else (2 if r['edge_up']<=cuts[1] else 3)
 selected=[]
 for s in (1,2,3):
  g=sorted([r for r in rows if r['density_stratum']==s],key=lambda r:(float(r['lambda']),r['trace_id']))
  pos=sorted(set([0,math.ceil(.25*len(g))-1,math.ceil(.5*len(g))-1,math.ceil(.75*len(g))-1,len(g)-1]))
  for i in pos:
   r=dict(g[i]);r['selection_rank']=i+1;r['stratum_n']=len(g);r['selection_note']='all traces; stratum <5' if len(g)<5 else 'nearest-rank';selected.append(r)
 fields=['trace_id','density_stratum','stratum_n','selection_rank','lambda','health_deficit','A','A_rel','edge_up','probe_uptime','life','stability','pathPersistency','p_edge','seed','selection_note']
 selected_rows=[{k:r.get(k,'') for k in fields} for r in selected]
 with (OUT/'selection.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(selected_rows)
 print({'pool_n':len(rows),'tercile_cuts':cuts.tolist(),'selected_n':len(selected),'selected_ids':[r['trace_id'] for r in selected]})
if __name__=='__main__':main()
