#!/usr/bin/env python3
from __future__ import annotations
import csv, gzip, hashlib, importlib.util, json, math, statistics, subprocess
from pathlib import Path
import networkx as nx

HERE=Path(__file__).resolve().parent; REPO=HERE.parents[2]
B5=REPO/'simple-graph-experiments-v2/beta/B5'; B6=REPO/'simple-graph-experiments-v2/beta/B6'; A1=REPO/'simple-graph-experiments-v2/alpha/A1/results'; NS3=Path('/home/hledirach/Documents/sp1-sp2')
EXPECTED='37f1709e5576d37829bf36cd5c87377dad1610b475c804a8447a388c1626917b'

def sha(p):
 h=hashlib.sha256();
 with open(p,'rb') as f:
  for x in iter(lambda:f.read(1<<20),b''):h.update(x)
 return h.hexdigest()
def readcsv(p):
 with open(p,newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def write(p,rows):
 fs=sorted({k for r in rows for k in r})
 with open(p,'w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fs);w.writeheader();w.writerows(rows)
def graph(gid):
 g=nx.Graph();n=int(gid.split('_N')[1].split('_')[0]);g.add_nodes_from(range(n))
 with open(A1/'edge_lists'/f'{gid}.csv',newline='') as f:
  for r in csv.DictReader(f):g.add_edge(int(r['u']),int(r['v']))
 cov=next(r for r in readcsv(A1/'graph_covariates.csv') if r['graph_id']==gid)
 return g,int(cov['probe_S']),int(cov['probe_R'])
def complete_runs(bits):
 out=[];start=None
 for i,b in enumerate(bits+[False]):
  if b and start is None:start=i
  if not b and start is not None:
   if start>0 and i<len(bits):out.append(i-start)
   start=None
 return out
def shortest_edge_sets_fast(g):
 edges={e:i for i,e in enumerate(sorted((min(a,b),max(a,b)) for a,b in g.edges()))}
 adj={u:[] for u in g}
 for (a,b),i in edges.items(): adj[a].append((b,1<<i));adj[b].append((a,1<<i))
 result={};dist_all={}
 for source in sorted(g):
  dist={source:0};queue=[source]
  for u in queue:
   for v,_ in adj[u]:
    if v not in dist:dist[v]=dist[u]+1;queue.append(v)
  masks={source:0}
  for v in sorted(queue,key=lambda x:dist[x]):
   if v==source:continue
   mask=0
   for p,bit in adj[v]:
    if dist.get(p)==dist[v]-1:mask |= masks[p]|bit
   masks[v]=mask
  if v!=source:result[tuple(sorted((source,v)))]=frozenset(e for e,i in edges.items() if mask>>i&1)
  dist_all[source]=dist
 for u in sorted(g):
  for v in sorted(g):
   if u<v:result.setdefault((u,v),frozenset())
 return result,dist_all
def main():
 if sha(HERE/'prereg.md')!=EXPECTED:raise RuntimeError('prereg hash changed')
 rows=[]; ledger=[json.loads(x) for x in open(B5/'candidate_ledger_reduced.jsonl') if x.strip()]
 base=[r for r in ledger if r.get('source_class')=='E' and r.get('graph_id')=='geodesic_N42_r1' and r.get('status')=='success']
 if len(base)!=12:raise RuntimeError(f'expected 12 feasible cells, found {len(base)}')
 spec=importlib.util.spec_from_file_location('bp0',REPO/'alpha/BP0/run_bp0.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);g,s,d=graph('geodesic_N42_r1')
 mod.shortest_edge_sets=shortest_edge_sets_fast
 mod.F=20
 for F in (20,120,300):
  mod.F=F
  for r in base:
   for seed in range(43,48):
    print(f'B7-0 progress: F={F} cell={r["row_id"]} seed={seed}',flush=True)
    frames,status,durations=mod.gen_e(g,s,d,float(r['pi']),float(r['mean_up_duration']),seed)
    if status!='success' or len(frames)!=F:raise RuntimeError(f'generator failure {r["row_id"]} F={F} seed={seed}')
    m=mod.metric_trace(frames,(s,d)); up=sum(x.number_of_edges() for x in frames)/(F*g.number_of_edges()); runs=[]
    edges=sorted(g.edges())
    for e in edges:
     bits=[e in x.edges for x in frames];runs.extend(complete_runs(bits))
    rows.append({'cell_id':r['row_id'],'pi':r['pi'],'L':r['mean_up_duration'],'seed':seed,'F_requested':F,'F_realized':len(frames),'realized_up_fraction':up,'mean_completed_up_run_length':statistics.mean(runs) if runs else 0,'complete_up_runs':len(runs),'A_over_N':m['A']/42,'lambda':m['lambda'],'H_bar':m['H_bar']})
 write(HERE/'b7_0_f_sensitivity.csv',rows)
 summary=[]
 for F in (20,120,300):
  for cell in sorted({r['cell_id'] for r in rows}):
   z=[r for r in rows if r['F_requested']==F and r['cell_id']==cell]
   vals=[float(r['A_over_N']) for r in z]; runs=[float(r['complete_up_runs']) for r in z]
   summary.append({'cell_id':cell,'F':F,'pooled_sd_A_over_N_ddof1':statistics.stdev(vals),'mean_complete_up_runs':statistics.mean(runs),'fewer_than_3_complete_up_runs':statistics.mean(runs)<3})
 write(HERE/'b7_0_f_summary.csv',summary)
 audit=[]
 for p in (B6/'run_b6.py',B6/'runs_e_only/plan.csv',B6/'runs_e_only/selected_cells.csv',B6/'runs_e_only/protocol_ledger.jsonl',B5/'prereg.md',A1/'graph_covariates.csv'):
  audit.append({'path':str(p.relative_to(REPO)),'sha256':sha(p),'exists':p.exists()})
 audit.append({'path':str(NS3/'ns3'),'sha256':sha(NS3/'ns3') if (NS3/'ns3').is_file() else 'missing','exists':(NS3/'ns3').is_file(),'recorded_comparison':'none found; fail closed'})
 write(HERE/'b7_0_integrity_audit.csv',audit)
 # seed/config facts from source and B6 plan
 write(HERE/'b7_0_seed_audit.csv',[{'fact':'ns3_run_seed','value':'42','evidence':'B6 run_b6.py command()'}, {'fact':'flow_seed','value':'sha256(B6|E|graph_id|candidate_rank)[:8]','evidence':'B6 run_b6.py command()'}, {'fact':'routing_seed','value':'not separately parameterized in B6 command','evidence':'B6 run_b6.py command()'}, {'fact':'F_B6','value':'300','evidence':'B6 run_b6.py F constant and frame validation'}, {'fact':'run_seed_effect_existing_logs','value':'not tested; no paired seed replay exists','evidence':'offline audit'}])
 # accounting
 write(HERE/'b7_0_accounting.csv',[{'stage':'B7-0','variants':0,'status':'executed_offline'}, {'stage':'B7-1','variants_max':60,'status':'not_authorized'}, {'stage':'B7-2_option_all_12_cells_5_families_2_sizes_2_protocols_3_seeds','variants':720,'status':'proposal_only; F=500; seed count conditional'}, {'stage':'Beta_cap','variants':1200,'status':'amended_repository_cap'}, {'stage':'remaining_after_B6_100','variants':1100,'status':'descriptive; excludes unresolved historical accounting'}])
 report=['# B7-0 preflight report','',f'- Preregistration SHA-256: `{sha(HERE/"prereg.md")}`.','- Variants spent: 0; no ns-3 process launched.','- B6 uses F=300 and run seed 42; its flow seed is deterministic from B6, E, graph ID, and candidate rank. Routing seed is not separately parameterized in the B6 command.','- The existing repository contains no paired B6 runs differing only in run seed, so seed invariance cannot be established offline; B7-1 remains unauthorized.','- F sensitivity was computed for 12 feasible geodesic N=42 E cells, seeds 43-47, and F=20,120,300. See `b7_0_f_sensitivity.csv`.','- Integrity audit found no recorded ns-3 binary comparison hash; this is a fail-closed blocker for protocol execution, not for this offline stage.','- The amended repository Beta cap is 1,200. The requested 135/300 versus 335/340 discrepancy was not found; 335/340 is Alpha accounting and not charged to Beta.','- B7-1 maximum is 60 variants. The all-12-cell, five-family, two-size, two-protocol, three-seed proposal is 720 variants before any additional replication.','- B7-2 is proposal-only and uses user-selected F=500.','', '## F=20 short-run note','', 'The complete-up-run summary and pooled ddof=1 SD by cell and F are in the CSV; no numerical gate was applied.','', 'Status: stop after B7-0 and await authorization.']
 (HERE/'report.md').write_text('\n'.join(report)+'\n')
 print(json.dumps({'rows':len(rows),'cells':12,'F_values':[20,120,300],'variants_spent':0},indent=2))
if __name__=='__main__':main()
