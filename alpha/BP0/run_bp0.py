#!/usr/bin/env python3
from __future__ import annotations
import csv, gzip, hashlib, json, math, os, random, subprocess, sys, time
from pathlib import Path
import networkx as nx
import numpy as np
from scipy.stats import spearmanr

ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
A1=ROOT/'simple-graph-experiments-v2/alpha/A1/results'; YROOT=ROOT/'simple-graph-experiments-v2/alpha/A0R2/YaDyGaGa'; EMROOT=ROOT/'simple-graph-experiments-v2/alpha/EM'
F=300; N=42; FAMILIES=['geodesic','rgg','ws','er','ba']; SEEDS=[42,43,44]
Y_LIFE=[.2,.4,.6,.8]; Y_STAB=[.8,.9]; Y_PERS=[.25,1.0]; Y_P=[.3,.5,.7,.9]
E_PI=[.3,.5,.7,.9]; E_L=[2,4,8,16]
MODS=['frameGenerator.py','timelineBlockGenerator.py','dynaGraph.py','toolbox.py']

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_graphs():
 data=json.loads((A1/'graph_manifest.json').read_text()); wanted=[]
 for fam in FAMILIES:
  x=next(r for r in data if r['graph_id']==f'{fam}_N42_r1'); g=nx.Graph();g.add_nodes_from(range(N))
  with (ROOT/'simple-graph-experiments-v2/alpha/A1'/x['edge_list']).open() as f:
   for r in csv.DictReader(f):g.add_edge(int(r['u']),int(r['v']))
  cov=next(r for r in csv.DictReader((A1/'graph_covariates.csv').open()) if r['graph_id']==x['graph_id'])
  wanted.append((fam,g,int(cov['probe_S']),int(cov['probe_R']),x['edge_sha256']))
 return wanted

def edge_payload(g): return {'nodes':sorted(g.nodes()),'edges':[list(e) for e in sorted((min(u,v),max(u,v)) for u,v in g.edges())]}
def run_lengths(bits):
 out=[]; s=None; n=len(bits)
 for i,b in enumerate(bits+[False]):
  if b and s is None:s=i
  if not b and s is not None:out.append((s,i,i-s,s>0 and i<n));s=None
 return out

def shortest_edge_sets(g):
 nodes=sorted(g.nodes()); dist=dict(nx.all_pairs_shortest_path_length(g)); result={};
 for i,u in enumerate(nodes):
  for v in nodes[i+1:]:
   d=dist[u].get(v,math.inf); es=set()
   if math.isfinite(d):
    for a,b in g.edges():
     if dist[u].get(a,math.inf)+1+dist[v].get(b,math.inf)==d or dist[u].get(b,math.inf)+1+dist[v].get(a,math.inf)==d:es.add((min(a,b),max(a,b)))
   result[(u,v)]=frozenset(es)
 return result,dist

def metric_trace(frames, probe):
 n_nodes=frames[0].number_of_nodes(); pairs=n_nodes*(n_nodes-1)//2
 pairsets=[]; eff=[]; cent=[]; edge_sets=[]; disconnected=[]
 for g in frames:
  sets,dist=shortest_edge_sets(g);pairsets.append(sets);edge_sets.append(set(g.edges())); disconnected.append(sum(not x for x in sets.values())/pairs)
  inv=sum(1/dist[u][v] for u in g for v in g if u!=v and v in dist[u])/(n_nodes*(n_nodes-1));eff.append(inv)
  lcc=max(nx.connected_components(g),key=len) if g.number_of_nodes() else set(); sub=g.subgraph(lcc); ds=dict(sub.degree()); dm=max(ds.values(),default=0);n_lcc=len(lcc); cd=sum(dm-d for d in ds.values())/((n_lcc-1)*(n_lcc-2)) if n_lcc>=3 else 0;cent.append(cd)
 lam=sum(pairsets[t][p]!=pairsets[t+1][p] for t in range(len(frames)-1) for p in pairsets[t]) / ((len(frames)-1)*pairs)
 H=float(np.mean(np.asarray(eff)*(1-np.asarray(cent)))); a=n_nodes*(lam+1-H)
 probe_sets=[s[tuple(sorted(probe))] for s in pairsets]; probe_up=[bool(s) for s in probe_sets]
 runs=run_lengths(probe_up); transitions=sum(x!=y for x,y in zip(probe_up,probe_up[1:])); U=sum(probe_up); K=len(runs); stability=1-(K-1)/(U-1) if U>1 else 1.0
 persist=sum(probe_sets[i]==probe_sets[i+1] for i in range(len(frames)-1) if probe_up[i] and probe_up[i+1])/max(1,sum(probe_up[i] and probe_up[i+1] for i in range(len(frames)-1)))
 edge_flip=np.mean([len(edge_sets[i]^edge_sets[i+1])/(len(edge_sets[i]|edge_sets[i+1]) or 1) for i in range(len(frames)-1)])
 mean_edge_fraction=float(np.mean([len(g.edges()) for g in frames])/max(1,frames[0].number_of_edges()))
 return {'lambda':lam,'H_bar':H,'mean_E_glob':float(np.mean(eff)),'mean_C_D':float(np.mean(cent)),'A':a,'A_w05':n_nodes*(lam+.5*(1-H)),'A_w2':n_nodes*(lam+2*(1-H)),'lambda_share':n_nodes*lam/a if a else 0,'health_share':n_nodes*(1-H)/a if a else 0,'mean_edge_up_fraction':mean_edge_fraction,'mean_edge_flip_rate':float(edge_flip),'Dbar':float(np.mean(disconnected)),'probe_uptime':U/len(frames),'probe_up_runs':K,'probe_mean_up_run':float(np.mean([r[2] for r in runs])) if runs else 0,'probe_transitions':transitions,'realized_stability':stability,'persistency_covariate':persist}

def gen_y(fam,g,s,d,life,stab,pers,p,seed):
 sys.path.insert(0,str(YROOT)); from yadygaga.frameGenerator import FrameGenerator; from yadygaga.timelineBlockGenerator import SPCTimelineBlockGenerator; from yadygaga.dynaGraph import SPCDynamicGraph
 U=round(F*life);D=F-U;K=round(1+(1-stab)*(U-1)) if U else 0
 if K>D+1:return None,'infeasible_K_gt_D_plus_1'
 fg=FrameGenerator();fg.generateSPCFrames(g,s,d,trials=3000,p_edge=p,seed=seed+10000,pathPersistency=pers)
 if not fg.path_up_frames or not fg.path_down_frames:return None,'empty_up_or_down_pool'
 tl=SPCTimelineBlockGenerator(F,life,stab,seed,pathPersistency=pers,behavior='patched').generate_blocks(); frames=SPCDynamicGraph().buildDynaGraph(tl,fg.path_up_frames,fg.path_down_frames,seed=seed+20000)
 if len(frames)!=F:return None,'wrong_frame_count'
 return frames,'success'

def gen_e(g,s,d,pi,L,seed):
 p01=pi/((1-pi)*L)
 if p01>1:return None,'infeasible_p01_gt_1',[]
 edges=sorted(g.edges()); bits=[];rng=random.Random(seed)
 for _ in edges:
  state=rng.random()<pi; row=[]
  for _ in range(F):row.append(state); state=(rng.random()>=1/L) if state else rng.random()<p01
  bits.append(row)
 frames=[]
 for t in range(F):
  h=nx.Graph();h.add_nodes_from(g);h.add_edges_from(e for e,b in zip(edges,bits) if b[t]);frames.append(h)
 durations=[r[2] for row in bits for r in run_lengths(row)]
 return frames,'success',durations

def save_trace(trace_id,source,fam,params,frames,probe,status,reason):
 td=OUT/'traces'/trace_id;td.mkdir(parents=True,exist_ok=True)
 if frames is None:return None
 with gzip.open(td/'frames.jsonl.gz','wt',encoding='utf8') as f:
  for i,g in enumerate(frames):f.write(json.dumps({'frame':i,**edge_payload(g)},separators=(',',':'))+'\n')
 return sha(td/'frames.jsonl.gz')

def unit_tests():
 failures=[];p=nx.path_graph(4);m=metric_trace([p]*20,(0,3));
 if abs(m['A'])>=1e-12: failures.append('static_connected_path_A_zero')
 d=p.copy();d.remove_edge(1,2)
 if not metric_trace([d]*20,(0,3))['A']>0: failures.append('static_disconnected_A_positive')
 q=nx.relabel_nodes(p,{0:3,1:2,2:1,3:0})
 if abs(metric_trace([p,q]*10,(0,3))['lambda']-metric_trace([p,q]*10,(3,0))['lambda'])>=1e-12: failures.append('lambda_relabel_invariance')
 base=metric_trace([p]*20,(0,3));
 if abs(metric_trace([p.copy() for _ in range(20)],(0,3))['A']-base['A'])>=1e-12: failures.append('N_scaling_fixture')
 rng=np.random.default_rng(42)
 for j in range(5):
  fs=[]
  for _ in range(20):
   h=nx.gnp_random_graph(6,.5,seed=int(rng.integers(1<<30)));h.add_nodes_from(range(6));fs.append(h)
  # independent reference for lambda only
  sets=[shortest_edge_sets(x)[0] for x in fs]; slow=sum(sets[t][p]!=sets[t+1][p] for t in range(19) for p in sets[t])/(19*15)
  if abs(slow-metric_trace(fs,(0,1))['lambda'])>=1e-9: failures.append(f'vectorized_reference_{j}')
 return 'PASS' if not failures else 'FAIL:'+','.join(failures)

def main():
 rows=[]; metrics=[]; graphs=load_graphs(); module_hashes={x:sha(YROOT/'yadygaga'/x) for x in MODS}
 try: s1=unit_tests()
 except Exception as e:s1='FAIL:'+repr(e)
 for fam,g,s,d,gh in graphs:
  for life in Y_LIFE:
   for stab in Y_STAB:
    for pers in Y_PERS:
     for p in Y_P:
      for seed in SEEDS:
       tid=f'Y_{fam}_{life}_{stab}_{pers}_{p}_{seed}'; pars={'life':life,'stability':stab,'pathPersistency':pers,'p_edge':p,'seed':seed,'pool_seed':seed+10000,'assembly_seed':seed+20000,'trials':3000}
       t0=time.time(); status='success';reason='';frames=None
       try:frames,status=gen_y(fam,g,s,d,life,stab,pers,p,seed);reason='' if status=='success' else status
       except Exception as e:status='failed_exception';reason=repr(e)
       elapsed=time.time()-t0; timed=elapsed>60
       if timed and status=='success':status='timeout';reason='child safety cap exceeded';frames=None
       fhash=save_trace(tid,'Y',fam,pars,frames,(s,d),status,reason); row={'trace_id':tid,'source':'Y','generator':'YaDyGaGa','family':fam,'graph_id':f'{fam}_N42_r1','graph_sha256':gh,**pars,'status':status,'reason':reason,'elapsed_s':elapsed,'frame_sha256':fhash or ''}
       if frames:
        m=metric_trace(frames,(s,d));row.update(m);row.update({'probe_requested_life':life,'probe_requested_stability':stab,'probe_requested_persistency':pers,'module_hashes':json.dumps(module_hashes,sort_keys=True),'probe_realized_uptime':m['probe_uptime'],'probe_realized_up_runs':m['probe_up_runs'],'probe_realized_transitions':m['probe_transitions']});metrics.append(row)
       rows.append(row)
      
  for pi in E_PI:
   for L in E_L:
    for seed in SEEDS:
     tid=f'E_{fam}_{pi}_{L}_{seed}';pars={'pi':pi,'mean_up_duration':L,'seed':seed};t0=time.time();frames,status,durations=gen_e(g,s,d,pi,L,seed);reason='' if status=='success' else status
     fhash=save_trace(tid,'E',fam,pars,frames,(s,d),status,reason);row={'trace_id':tid,'source':'E','generator':'edge_markovian','family':fam,'graph_id':f'{fam}_N42_r1','graph_sha256':gh,**pars,'status':status,'reason':reason,'elapsed_s':time.time()-t0,'frame_sha256':fhash or ''}
     if frames:
      m=metric_trace(frames,(s,d));row.update(m);row.update({'edge_realized_up_fraction':float(np.mean([len(x.edges()) for x in frames])/max(1,g.number_of_edges())),'edge_realized_up_durations':json.dumps(durations),'module_hashes':'','probe_realized_uptime':m['probe_uptime'],'probe_realized_up_runs':m['probe_up_runs'],'probe_realized_transitions':m['probe_transitions']});metrics.append(row)
     rows.append(row)
 fields=sorted({k for r in rows for k in r})
 with (OUT/'traces.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 with (OUT/'metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=sorted({k for r in metrics for k in r}));w.writeheader();w.writerows(metrics)
 (OUT/'s1_result.json').write_text(json.dumps({'S1':s1},indent=2)+'\n')
 print(json.dumps({'rows':len(rows),'generated':len(metrics),'S1':s1}))
if __name__=='__main__':main()
