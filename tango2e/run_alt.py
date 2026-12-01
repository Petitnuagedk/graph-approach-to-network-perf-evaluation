#!/usr/bin/env python3
from __future__ import annotations
import csv, gzip, hashlib, importlib.util, json, math, shutil, statistics
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parent
B5=ROOT/'simple-graph-experiments-v2/beta/B5'; LEDGER=B5/'candidate_ledger_reduced.jsonl'
A1=ROOT/'simple-graph-experiments-v2/alpha/A1/results'; BP0=ROOT/'alpha/BP0/run_bp0.py'
OUT=HERE/'rgg_N42'; SNAP=OUT/'scratch_snapshot'; F=300; PIS=(.3,.5,.7,.9); LS=(2.,4.,8.,16.)
FAMILY='rgg'; N=42

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()

def load_ref():
 s=importlib.util.spec_from_file_location('bp0_alt',BP0); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def graph():
 gid=f'{FAMILY}_N{N}_r1'; ep=A1/'edge_lists'/f'{gid}.csv'; import networkx as nx
 g=nx.Graph(); g.add_nodes_from(range(N))
 with ep.open(newline='') as f:
  for r in csv.DictReader(f): g.add_edge(int(r['u']),int(r['v']))
 cov={r['graph_id']:r for r in csv.DictReader((A1/'graph_covariates.csv').open())}[gid]
 return g,int(cov['probe_S']),int(cov['probe_R']),sha(ep),ep

def feas(): return [{'pi':pi,'L':L,'p10':1/L,'p01':pi/((1-pi)*L),'feasible':pi/((1-pi)*L)<=1} for pi in PIS for L in LS]
def write_csv(name,rows):
 if not rows:return
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r})); w.writeheader(); w.writerows(rows)
def eta(rows,key):
 mean=statistics.mean(r['an'] for r in rows); groups=defaultdict(list)
 for r in rows: groups[r[key]].append(r['an'])
 total=sum((r['an']-mean)**2 for r in rows); between=sum(len(v)*(statistics.mean(v)-mean)**2 for v in groups.values())
 return between/total if total else 0

def main():
 OUT.mkdir(exist_ok=True); SNAP.mkdir(exist_ok=True); m=load_ref(); g,s,d,gh,ep=graph(); ft=feas()
 ledger=[json.loads(x) for x in LEDGER.open()]; er=[r for r in ledger if r.get('source_class')=='E' and r.get('family')==FAMILY and r.get('N')==N and r.get('status')=='success']
 if len(er)!=sum(x['feasible'] for x in ft): raise RuntimeError(f'incomplete {FAMILY} N{N}: {len(er)}')
 base=[]
 for i,r in enumerate(er,1):
  src=B5/r['frame_path']; dst=SNAP/Path(r['frame_path']).name; shutil.copy2(src,dst)
  with gzip.open(dst,'rt') as f:
   for j,line in enumerate(f):
    if json.loads(line).get('frame')!=j: raise RuntimeError('bad frame numbering')
  if sha(dst)!=r['frame_sha256']: raise RuntimeError('snapshot hash mismatch')
  base.append({'row_id':r['row_id'],'pi':float(r['pi']),'L':float(r['mean_up_duration']),'A':float(r['A']),'an':float(r['A'])/N,'lambda':float(r['lambda']),'H_bar':float(r['H_bar']),'probe_uptime':float(r['probe_uptime'])})
  print(f'baseline {i}/{len(er)}',flush=True)
 reps=[]
 for seed in range(43,48):
  for c in ft:
   if not c['feasible']: continue
   frames,status,durations=m.gen_e(g,s,d,c['pi'],c['L'],seed)
   z=m.metric_trace(frames,(s,d)); reps.append({'seed':seed,'pi':c['pi'],'L':c['L'],'A':z['A'],'an':z['A']/N,'lambda':z['lambda'],'H_bar':z['H_bar'],'realized_pi':sum(len(x.edges()) for x in frames)/(F*g.number_of_edges()),'realized_mean_up_duration':statistics.mean(durations),'probe_uptime':z['probe_uptime']})
   print(f'replication seed={seed} cell=({c["pi"]},{c["L"]}) {len(reps)}/60',flush=True)
 by=defaultdict(list)
 for r in reps: by[(r['pi'],r['L'])].append(r['an'])
 pooled=math.sqrt(statistics.mean([statistics.variance(v) for v in by.values()]))
 for b in base:
  v=by[(b['pi'],b['L'])]; b['sd_ddof1']=statistics.stdev(v); b['rep_mean_an']=statistics.mean(v); b['realized_pi_corrected']=sum(float(r['realized_pi']) for r in reps if r['pi']==b['pi'] and r['L']==b['L'])/5; b['rep_realized_mean_up_duration']=statistics.mean(r['realized_mean_up_duration'] for r in reps if r['pi']==b['pi'] and r['L']==b['L'])
 ordered=sorted(base,key=lambda x:(x['an'],x['pi'],x['L'])); levels=1+sum(ordered[i]['an']-ordered[i-1]['an']>2*pooled for i in range(1,len(ordered))); rank=[ordered[round(q*(len(ordered)-1))]['an'] for q in (0,.25,.5,.75,1)]; gaps=[rank[i+1]-rank[i] for i in range(4)]
 result={'family':FAMILY,'N':N,'prereg_sha256':sha(HERE/'prereg.md'),'source_sha256':sha(BP0),'graph_sha256':gh,'feasibility':ft,'completed_rows':len(er),'pooled_sd_ddof1':pooled,'effective_levels':levels,'rank_values_an':rank,'rank_gaps_an':gaps,'eta2_pi':eta(base,'pi'),'eta2_L':eta(base,'L'),'lambda_gt_0.9_share':sum(r['lambda']>.9 for r in base)/len(base),'gates':{'effective_levels_ge5':levels>=5,'rank_gaps_gt_2sd':all(x>2*pooled for x in gaps)}}
 write_csv('e1_baseline.csv',base); write_csv('e1_replication.csv',reps); (OUT/'e_result.json').write_text(json.dumps(result,indent=2)+'\n')
 report=['# Tango2-E alternate topology report','',f'**Stratum:** {FAMILY} N={N}; E only; zero ns-3 runs and zero protocol variants.','',f'Completed {len(er)} feasible cells and {sum(not x["feasible"] for x in ft)} infeasible cells.','',f'Effective levels: {levels}; pooled replication SD(ddof=1): {pooled:.6g}.','Rank A/N values: '+', '.join(f'{x:.6g}' for x in rank)+'.','Adjacent gaps: '+', '.join(f'{x:.6g}' for x in gaps)+'.',f'Gates: effective levels >=5: {"PASS" if levels>=5 else "FAIL"}; rank gaps >2 SD: {"PASS" if all(x>2*pooled for x in gaps) else "FAIL"}.',f'eta2(pi)={result["eta2_pi"]:.4f}; eta2(L)={result["eta2_L"]:.4f}; lambda>0.9 share={result["lambda_gt_0.9_share"]:.4f}.','Corrected realized pi uses total active edge-time divided by F times static skeleton edges.','The registered alternate-topology E result is descriptive and stops here pending review.']
 (OUT/'report.md').write_text('\n'.join(report)+'\n'); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
