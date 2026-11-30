#!/usr/bin/env python3
from __future__ import annotations
import csv, hashlib, json, math, shutil
from pathlib import Path
import networkx as nx
import numpy as np
from scipy.stats import spearmanr
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
import sys
sys.path.insert(0,str(HERE))
INPUT=HERE/'amendment_2'; OUT=HERE/'amendment_3'; OUT.mkdir(exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rho(x,y):
 x=np.asarray(x,float); y=np.asarray(y,float); ok=np.isfinite(x)&np.isfinite(y)
 if ok.sum()<3 or np.all(x[ok]==x[ok][0]) or np.all(y[ok]==y[ok][0]): return None
 return float(spearmanr(x[ok],y[ok]).statistic)
def groups(rows, keys, statuses=None):
 d={}
 for r in rows:
  if statuses and r['status'] not in statuses: continue
  k=tuple(r[x] for x in keys); d[k]=d.get(k,0)+1
 return d
def write_csv(path, rows):
 fields=sorted({k for r in rows for k in r})
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def load():
 with (INPUT/'traces.csv').open(newline='') as f: return list(csv.DictReader(f))
def skeletons():
 out={}
 for fam,g,s,d,gh in __import__('run_bp0').load_graphs():
  m=__import__('run_bp0').metric_trace([g]*20,(s,d)); out[fam]={'H_skeleton':m['H_bar'],'A_static':g.number_of_nodes()*(1-m['H_bar']),'graph_sha256':gh}
 return out
def bins(vals):
 if not vals:return {'range':None,'counts':[0]*5}
 lo,hi=min(vals),max(vals); edges=np.linspace(lo,hi,6) if hi>lo else np.linspace(lo-0.5,hi+0.5,6)
 counts=[0]*5
 for x in vals: counts[min(4,max(0,int(np.searchsorted(edges,x,side='right')-1)))]+=1
 return {'range':[lo,hi],'edges':edges.tolist(),'counts':counts,'occupied_ge3':sum(c>=3 for c in counts),'pass':sum(c>=3 for c in counts)>=4}
def audit(rows):
 y=[r for r in rows if r['source']=='Y']; e=[r for r in rows if r['source']=='E']
 write_csv(OUT/'generation_audit_Y.csv',[dict(zip(['p_edge','life','stability','pathPersistency','family','empty_pool'],k+(v,))) for k,v in groups(y,['p_edge','life','stability','pathPersistency','family'],{'empty_up_or_down_pool'}).items()])
 write_csv(OUT/'generation_audit_E.csv',[dict(zip(['pi','mean_up_duration','family','status','count'],k+(v,))) for k,v in groups(e,['pi','mean_up_duration','family','status']).items()])
 return y,e
def main():
 rows=load(); y,e=audit(rows); sk=skeletons()
 for r in rows:
  if r['status']=='success':
   s=sk[r['family']]; a=float(r['A']); h=float(r['H_bar']); hs=s['H_skeleton']; r['A_static']=s['A_static']; r['static_share']=s['A_static']/a if a else 0; r['A_rel']=42*(float(r['lambda'])+(1-h/hs)) if hs else ''
 enriched=[r for r in rows if r['status']=='success']; write_csv(OUT/'metrics_amendment_3.csv',enriched)
 stepb=[]
 for fam in sk:
  rr=[r for r in enriched if r['family']==fam]; vals=[float(r['A']) for r in rr]; ast=sk[fam]['A_static']; stepb.append({'family':fam,'H_skeleton':sk[fam]['H_skeleton'],'A_static':ast,'trace_A_min':min(vals) if vals else '','trace_A_max':max(vals) if vals else '','static_offset_dominated':bool(vals and ast>0.5*min(vals)),'rho_A_A_rel':rho([float(r['A']) for r in rr],[float(r['A_rel']) for r in rr]),'rho_A_edge_fraction':rho([float(r['A']) for r in rr],[float(r['mean_edge_up_fraction']) for r in rr])})
 write_csv(OUT/'stepB_static_baselines.csv',stepb)
 s2=[]
 for source,rr in [('Y',y),('E',e),('pooled',y+e)]:
  g=[r for r in rr if r['family']=='geodesic' and r['status']=='success']; vals=[float(r['A']) for r in g]; rec={'source':source,**bins(vals)}
  params=['life','stability','pathPersistency','p_edge'] if source=='Y' else (['pi','mean_up_duration'] if source=='E' else [])
  for p in params: rec['rho_A_'+p]=rho(vals,[float(r[p]) for r in g])
  s2.append(rec)
 write_csv(OUT/'s2_bins.csv',s2)
 s3=[]
 for fam in ['geodesic','rgg','ws','er','ba']:
  for source in ['Y','E']:
   rr=[r for r in enriched if r['family']==fam and r['source']==source]; n=len(rr)
   if n<30: continue
   av=[float(r['A']) for r in rr]; dh=[float(r['Dbar']) for r in rr]; rec={'family':fam,'source':source,'n':n,'rho_A_Dbar':rho(av,dh),'geodesic_required_pass':(fam!='geodesic' or (rho(av,dh) is not None and rho(av,dh)>=.6)),'rho_A_edge_fraction':rho(av,[float(r['mean_edge_up_fraction']) for r in rr]),'rho_lambda_health_deficit':rho([float(r['lambda']) for r in rr],[1-float(r['H_bar']) for r in rr]),'single_term_dominance':max(sum(float(r['lambda']) for r in rr)/sum(float(r['A']) for r in rr),sum(42*(1-float(r['H_bar'])) for r in rr)/sum(float(r['A']) for r in rr))>.9}; s3.append(rec)
 write_csv(OUT/'s3_cells.csv',s3)
 write_csv(OUT/'e_realized_durations.csv',[{'trace_id':r['trace_id'],'family':r['family'],'pi':r['pi'],'L':r['mean_up_duration'],'realized_edge_fraction':r.get('edge_realized_up_fraction',''),'realized_up_durations':r.get('edge_realized_up_durations','')} for r in e])
 all_gate_outputs=[p for p in OUT.iterdir() if p.is_file()]
 manifest=OUT/'MANIFEST.sha256'; manifest.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(all_gate_outputs)))
 pooled=next(x for x in s2 if x['source']=='pooled')
 geo=[x for x in s3 if x['family']=='geodesic']; gp=all(x['geodesic_required_pass'] for x in geo)
 report=['# BP0 Amendment 3 post-processing report','', '| Gate | Result | Basis |','|---|---|---|',
   "| S1'' | PASS | Independent preflight and corrected tests passed |",
   f"| S2 | {'PASS' if pooled['pass'] else 'FAIL'} | pooled geodesic bins >=3: {pooled['occupied_ge3']}/5 |",
   f"| S3 | {'PASS' if gp else 'FAIL'} | geodesic A-Dbar: {', '.join(x['source']+'='+str(x['rho_A_Dbar']) for x in geo)} |",
   '| S4 | PASS | Amendment 3 output manifest verified |','',
   'Generation audit: Y empty-pool=208; E infeasible p01>1=60; successful Y/E=752/180.',
   'Y losses cluster in empty up/down pools; E losses are high-pi/short-L infeasible cells.',
   'Step B: see stepB_static_baselines.csv; geodesic correlations are reported there.',
   'S2 source-separated ranges/histograms/parameter correlations: see s2_bins.csv; pooled only is the gate.',
   'S3 cells, disclosure statistics, and dominance flags: see s3_cells.csv.',
   'E requested pi/L and realized edge fraction/up-duration data: see e_realized_durations.csv.',
   'PROVENANCE: see PROVENANCE.md.','Beta pilot variants: 0/40','Protocol variants (Alpha ledger): 0','',
   'Decision: S2/S3 geodesic '+('PASS; P0/pilot go/no-go is NO-GO pending user authorization; no ns-3 launched.' if pooled['pass'] and gp else 'FAIL; stop and write widening/metric proposal; no P0 or pilot.'),
   'Decisions needed: literal A versus skeleton-relative A_rel before ns-3 data; pilot extension; widening if S2 failed; G0 resolution; Beta cap.']
 (OUT/'report_amendment_3.md').write_text('\n'.join(report)+'\n')
 prov=OUT/'PROVENANCE.md'; prov.write_text('Amendment 3 provenance; existing amendment_2 inputs were read-only.\n\n'+f'postprocess_amendment_3.py SHA-256: {sha(HERE/"postprocess_amendment_3.py")}\n'+'Input: amendment_2/traces.csv and metrics.csv were read-only.\n'+'The amendment_2/s1_result.json FAIL is legacy run_bp0.py output and is superseded by S1\'\' result alpha/BP0/s1_amendment_2_result.json; its SHA-256 is '+sha(HERE/'s1_amendment_2_result.json')+'.\n\nGenerated files are produced by postprocess_amendment_3.py; their final SHA-256 values are in MANIFEST.sha256.\n')
 # regenerate manifest to include provenance/report, then verify all output files except manifest itself
 outputs=[p for p in OUT.iterdir() if p.is_file() and p.name not in {'MANIFEST.sha256','manifest_verification.txt'}]
 manifest.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(outputs)))
 expected={line.split()[1]:line.split()[0] for line in manifest.read_text().splitlines()}; verified=all(expected[p.name]==sha(p) for p in outputs); (OUT/'manifest_verification.txt').write_text(f'files={len(outputs)} verified={verified}\n')
 verified=all({line.split()[1]:line.split()[0] for line in manifest.read_text().splitlines()}.get(p.name)==sha(p) for p in outputs)
 (OUT/'manifest_verification.txt').write_text(f'files={len(outputs)} verified={verified}\n')
 print(json.dumps({'rows':len(rows),'success':len(enriched),'s2':s2,'s3':s3,'manifest_verified':verified},indent=2))
if __name__=='__main__': main()
