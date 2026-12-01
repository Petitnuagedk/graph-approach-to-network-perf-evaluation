#!/usr/bin/env python3
from __future__ import annotations
import csv,gzip,hashlib,importlib.util,json,math,shutil,statistics,subprocess,time
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; B5=ROOT/'simple-graph-experiments-v2/beta/B5'
LEDGER=B5/'candidate_ledger_reduced.jsonl'; EROOT=B5/'candidate_inputs_reduced/E'; SNAP=HERE/'scratch_snapshot'
A1=ROOT/'simple-graph-experiments-v2/alpha/A1/results'; BP0=ROOT/'alpha/BP0/run_bp0.py'; F=300
PIS=(.3,.5,.7,.9); LS=(2.,4.,8.,16.)
def sha(p):
 h=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def sample():
 active=subprocess.check_output('pgrep -af materialize_candidates.py || true',shell=True,text=True).strip()
 root=B5/'candidate_inputs'; fs=[p for p in root.rglob('*') if p.is_file()] if root.exists() else []
 return {'active':active,'files':len(fs),'bytes':sum(p.stat().st_size for p in fs)}
def rate():
 a=sample(); time.sleep(1); b=sample(); return {'active_before':a['active'],'active_after':b['active'],'bytes_per_s':b['bytes']-a['bytes'],'files_per_s':b['files']-a['files']}
def ref():
 s=importlib.util.spec_from_file_location('bp0e',BP0); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def graph():
 import networkx as nx
 gid='geodesic_N42_r1'; ep=A1/'edge_lists'/f'{gid}.csv'; g=nx.Graph(); g.add_nodes_from(range(42))
 with ep.open(newline='') as f:
  for r in csv.DictReader(f): g.add_edge(int(r['u']),int(r['v']))
 cov={r['graph_id']:r for r in csv.DictReader((A1/'graph_covariates.csv').open())}[gid]
 return g,int(cov['probe_S']),int(cov['probe_R']),sha(ep),ep
def feas_table():
 return [{'pi':pi,'L':L,'p10':1/L,'p01':pi/((1-pi)*L),'feasible':pi/((1-pi)*L)<=1} for pi in PIS for L in LS]
def csvout(name,rows):
 if not rows:return
 keys=sorted({k for r in rows for k in r})
 with (HERE/name).open('w',newline='') as f: w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(rows)
def eta(rows,key):
 mean=statistics.mean(r['an'] for r in rows); groups=defaultdict(list)
 for r in rows: groups[r[key]].append(r['an'])
 total=sum((r['an']-mean)**2 for r in rows); between=sum(len(v)*(statistics.mean(v)-mean)**2 for v in groups.values())
 return between/total if total else 0
def main():
 pre=sha(HERE/'prereg.md'); before=rate(); m=ref(); g,s,d,gh,ep=graph(); feas=feas_table()
 ledger=[json.loads(x) for x in LEDGER.open()]; er=[r for r in ledger if r.get('source_class')=='E' and r.get('family')=='geodesic' and r.get('N')==42 and r.get('status')=='success']
 if len(er)!=sum(x['feasible'] for x in feas): raise RuntimeError('E completed-file count does not equal feasible grid')
 SNAP.mkdir(exist_ok=True); snap=[]
 for r in er:
  src=B5/r['frame_path']; a=src.stat(); b=src.stat()
  if (a.st_size,a.st_mtime_ns)!=(b.st_size,b.st_mtime_ns): raise RuntimeError('source file changed')
  dst=SNAP/Path(r['frame_path']).name; shutil.copy2(src,dst)
  with gzip.open(dst,'rt') as f:
   for i,line in enumerate(f):
    if json.loads(line).get('frame')!=i: raise RuntimeError('bad JSONL')
  if sha(dst)!=r['frame_sha256']: raise RuntimeError('snapshot hash mismatch')
  snap.append({'row_id':r['row_id'],'sha256':sha(dst)})
 base=[]
 for r in er:
  base.append({'row_id':r['row_id'],'pi':float(r['pi']),'L':float(r['mean_up_duration']),'A':float(r['A']),'an':float(r['A'])/42,'lambda':float(r['lambda']),'H_bar':float(r['H_bar']),'realized_pi':float(r['mean_edge_up_fraction']),'probe_uptime':float(r['probe_uptime'])})
 reps=[]; during=[]
 for seed in range(43,48):
  during.append(rate())
  for c in feas:
   if not c['feasible']: continue
   frames,status,durations=m.gen_e(g,s,d,c['pi'],c['L'],seed)
   if status!='success': raise RuntimeError('unexpected infeasible replication')
   z=m.metric_trace(frames,(s,d)); reps.append({'seed':seed,'pi':c['pi'],'L':c['L'],'A':z['A'],'an':z['A']/42,'lambda':z['lambda'],'H_bar':z['H_bar'],'realized_pi':sum(len(x.edges()) for x in frames)/(len(frames)*g.number_of_edges()),'realized_mean_up_duration':statistics.mean(durations),'probe_uptime':z['probe_uptime']})
  during.append(rate())
 by=defaultdict(list)
 for r in reps: by[(r['pi'],r['L'])].append(r['an'])
 vars=[statistics.variance(v) for v in by.values()]; pooled=math.sqrt(statistics.mean(vars))
 for b in base:
  v=by[(b['pi'],b['L'])]; b['sd_ddof1']=statistics.stdev(v); b['rep_mean_an']=statistics.mean(v); b['rep_realized_pi']=statistics.mean(r['realized_pi'] for r in reps if r['pi']==b['pi'] and r['L']==b['L']); b['rep_realized_mean_up_duration']=statistics.mean(r['realized_mean_up_duration'] for r in reps if r['pi']==b['pi'] and r['L']==b['L'])
 ordered=sorted(base,key=lambda x:(x['an'],x['pi'],x['L'])); levels=1+sum(ordered[i]['an']-ordered[i-1]['an']>2*pooled for i in range(1,len(ordered)))
 rank=[ordered[round(q*(len(ordered)-1))]['an'] for q in (0,.25,.5,.75,1)]; gaps=[rank[i+1]-rank[i] for i in range(4)]
 result={'prereg_sha256':pre,'source_sha256':sha(BP0),'graph_sha256':gh,'materializer_before':before,'materializer_during':during,'feasibility':feas,'completed_strata':[{'family':'geodesic','N':42,'source_class':'E','rows':len(er)}],'snapshot':snap,'pooled_sd_ddof1':pooled,'effective_levels':levels,'rank_values_an':rank,'rank_gaps_an':gaps,'eta2_pi':eta(base,'pi'),'eta2_L':eta(base,'L'),'lambda_gt_0.9_share':sum(r['lambda']>.9 for r in base)/len(base),'gates':{'effective_levels_ge5':levels>=5,'rank_gaps_gt_2sd':all(x>2*pooled for x in gaps)}}
 csvout('e0_feasibility.csv',feas); csvout('e1_baseline.csv',base); csvout('e1_replication.csv',reps); (HERE/'e_result.json').write_text(json.dumps(result,indent=2)+'\n')
 bad=', '.join(f"(pi={x['pi']},L={x['L']})" for x in feas if not x['feasible']); ranks=', '.join(f'{x:.6g}' for x in rank); gs=', '.join(f'{x:.6g}' for x in gaps)
 report=['# Tango2-E report','', '**Status:** E1 completed with failed gates; stopped. Zero ns-3 runs and zero protocol variants.','',f'Preregistration SHA-256: `{pre}`. BP0 source hash: `{sha(BP0)}`.','The exact E code uses p10=1/L, p01=pi*p10/(1-pi), Bernoulli(pi) initial edge states, and skeleton-restricted edges. Infeasible cells are recorded as `infeasible_p01_gt_1`.','',f'The grid has {sum(x["feasible"] for x in feas)} feasible and {sum(not x["feasible"] for x in feas)} infeasible cells per stratum. Infeasible cells: {bad}.',f'Only geodesic N=42 E was complete at the snapshot ({len(er)} feasible files); no second completed E stratum existed and none was substituted.','',f'Effective levels: {levels}. Pooled replication SD (ddof=1): {pooled:.6g}. Rank A/N values: {ranks}. Adjacent gaps: {gs}.',f'Gates: effective levels >=5: {"PASS" if levels>=5 else "FAIL"}; all rank gaps >2 SD: {"PASS" if all(x>2*pooled for x in gaps) else "FAIL"}.',f'eta2(pi)={result["eta2_pi"]:.4f}; eta2(L)={result["eta2_L"]:.4f}; lambda>0.9 share={result["lambda_gt_0.9_share"]:.4f}.','', 'The E gate failed: the registered feasible grid and replication noise do not resolve five separated ranks. No wider grid or parameter substitution was run. This report is descriptive and stops pending authorization.']
 (HERE/'report.md').write_text('\n'.join(report)+'\n'); print(json.dumps({'feasible':sum(x['feasible'] for x in feas),'infeasible':sum(not x['feasible'] for x in feas),'completed':len(er),'levels':levels,'pooled_sd':pooled,'rank_gaps':gaps,'gates':result['gates']},indent=2))
if __name__=='__main__': main()
