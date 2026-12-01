#!/usr/bin/env python3
from __future__ import annotations
import csv,json,math,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE/'b7_1_runs'; OUT=HERE/'b7_1_analysis'; OUT.mkdir(exist_ok=True)
def read(p):
 with open(p,newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def num(x):
 try:
  v=float(x);return v if math.isfinite(v) else math.nan
 except (TypeError,ValueError):return math.nan
def q(xs,p):
 xs=sorted(x for x in xs if math.isfinite(x));
 if not xs:return math.nan
 pos=(len(xs)-1)*p;lo=math.floor(pos);hi=math.ceil(pos)
 return xs[lo]+(xs[hi]-xs[lo])*(pos-lo)
def icc21(values):
 # rows=cell/protocol subjects, columns=seed raters; two-way random absolute agreement
 x=[r for r in values if len(r)==3 and all(math.isfinite(v) for v in r)]
 n=len(x);k=3
 if n<2:return math.nan,n
 gm=statistics.mean(v for r in x for v in r); sm=[statistics.mean(r) for r in x]; rm=[statistics.mean(x[i][j] for i in range(n)) for j in range(k)]
 ms_s=k*sum((v-gm)**2 for v in sm)/(n-1);ms_r=n*sum((v-gm)**2 for v in rm)/(k-1);ms_e=sum((x[i][j]-sm[i]-rm[j]+gm)**2 for i in range(n) for j in range(k))/((n-1)*(k-1))
 den=ms_s+(k-1)*ms_e+k*(ms_r-ms_e)/n
 return ((ms_s-ms_e)/den if den else math.nan),n
plan={r['run_id']:r for r in read(ROOT/'plan.csv')}; records=[]; missing=[]; invalid=[]
for rid,r in plan.items():
 d=Path(r['output_dir']); result=d/'trace_replay_results.csv'; flows=d/'flows.csv'
 if not result.exists() or not flows.exists():missing.append(rid);continue
 tr=read(result);fs=read(flows)
 if len(tr)!=1:invalid.append((rid,'trace rows'));continue
 proto=r['protocol']; pf=[x for x in fs if x.get('protocol')==proto]; probe=[x for x in pf if x.get('is_probe')=='1']; bg=[x for x in pf if x.get('is_probe')!='1']
 pp=num(probe[0].get('delivered_unique_packets'))/num(probe[0].get('offered_packets')) if probe and num(probe[0].get('offered_packets')) else math.nan
 bp=[num(x.get('delivered_unique_packets'))/num(x.get('offered_packets')) for x in bg if num(x.get('offered_packets'))]
 records.append({**r,'seed':int(r['seed']),'N':int(r['N']),'A':num(r['A']),'probe_pdr':pp,'background_pdr_median':q(bp,.5),'background_pdr_p10':q(bp,.1),'goodput_mbps':num(tr[0].get('goodput_mbps')),'eed_mean_s':num(tr[0].get('eed_mean_s')),'control_bytes':num(tr[0].get('control_bytes')),'oracle_uptime_ratio':num(tr[0].get('oracle_uptime_ratio'))})
fields=['run_id','family','N','graph_id','protocol','seed','A','probe_pdr','background_pdr_median','background_pdr_p10','goodput_mbps','eed_mean_s','control_bytes','oracle_uptime_ratio']
with open(OUT/'per_replay.csv','w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(records)
summary=[]; metrics=('probe_pdr','background_pdr_median','goodput_mbps','eed_mean_s','control_bytes','oracle_uptime_ratio')
for proto in ('aodv','olsr'):
 for metric in metrics:
  groups={}
  for r in records: 
   if r['protocol']==proto:groups.setdefault((r['family'],r['N']),{})[r['seed']]=r[metric]
  vals=[v for g in groups.values() for v in [g.get(42),g.get(43),g.get(44)] if v is not None]
  icc,n=icc21([list(g[s] for s in (42,43,44)) for g in groups.values() if all(s in g for s in (42,43,44))])
  diffs=[g[44]-g[42] for g in groups.values() if all(s in g for s in (42,44)) and math.isfinite(g[44]) and math.isfinite(g[42])]
  summary.append({'protocol':proto,'metric':metric,'complete_cells':n,'icc_2_1':icc,'mean_seed44_minus42':statistics.mean(diffs) if diffs else math.nan,'sd_seed44_minus42':statistics.stdev(diffs) if len(diffs)>1 else math.nan,'pooled_mean':statistics.mean(vals) if vals else math.nan,'pooled_sd':statistics.stdev(vals) if len(vals)>1 else math.nan})
with open(OUT/'noise_summary.csv','w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=summary[0].keys());w.writeheader();w.writerows(summary)
report=['# B7-1 noise-gate report','',f'- Planned variants: {len(plan)}; valid replay outputs: {len(records)}; missing/incomplete outputs: {len(missing)+len(invalid)}.','- Existing results were not rerun; the first launch was interrupted and the continuation executed only never-started rows.','- ICC estimator: ICC(2,1), two-way random-effects absolute agreement, subjects = family-size cells, raters = seeds 42/43/44.','- Primary metrics: probe PDR and background median PDR; all metric rows are in `noise_summary.csv`.','- Missing/incomplete run IDs: '+(', '.join(missing+ [x[0] for x in invalid]) if missing or invalid else 'none')+'.','- This report is descriptive; no ICC pass/fail threshold was registered in the B7-1 preregistration.','- Stop condition: no additional protocol variants are authorized.']
(OUT/'report.md').write_text('\n'.join(report)+'\n')
(OUT/'status.json').write_text(json.dumps({'planned':len(plan),'valid':len(records),'missing':missing,'invalid':invalid},indent=2)+'\n')
print(json.dumps({'planned':len(plan),'valid':len(records),'missing':len(missing),'invalid':len(invalid)},indent=2))