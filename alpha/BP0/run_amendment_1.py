#!/usr/bin/env python3
from __future__ import annotations
import json, sys
from pathlib import Path
import networkx as nx
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import run_bp0

def check(name, observed, expected, tol=1e-9):
 return {'test':name,'observed':observed,'expected':expected,'pass':abs(observed-expected)<=tol}

def main():
 k4=nx.complete_graph(4); p4=nx.path_graph(4); c4=nx.cycle_graph(4)
 out=[]
 for name,g,pair,expected_h,expected_a in [('K4',k4,(0,1),1.0,0.0),('P4',p4,(0,3),13/27,56/27),('C4',c4,(0,1),5/12,7/3)]:
  m=run_bp0.metric_trace([g]*20,pair)
  out += [check(name+'_lambda',m['lambda'],0.0),check(name+'_H_bar',m['H_bar'],expected_h),check(name+'_A',m['A'],expected_a)]
 d=p4.copy();d.remove_edge(1,2); restored=run_bp0.metric_trace([p4]*20,(0,3))['A']; disconnected=run_bp0.metric_trace([d]*20,(0,3))['A'];out += [{'test':'disconnected_A_positive','observed':disconnected,'expected':'>0','pass':disconnected>0},{'test':'restored_edge_reduces_A','observed':{'disconnected':disconnected,'restored':restored},'expected':'disconnected > restored','pass':disconnected>restored}]
 relabeled=nx.relabel_nodes(p4,{0:3,1:2,2:1,3:0})
 out.append({'test':'lambda_relabel_invariance','observed':run_bp0.metric_trace([p4,relabeled]*10,(0,3))['lambda'],'expected':run_bp0.metric_trace([p4,relabeled]*10,(3,0))['lambda'],'pass':abs(run_bp0.metric_trace([p4,relabeled]*10,(0,3))['lambda']-run_bp0.metric_trace([p4,relabeled]*10,(3,0))['lambda'])<=1e-12})
 scaled=nx.complete_graph(8); scaled_m=run_bp0.metric_trace([scaled]*20,(0,7)); out.append({'test':'N_scaling_fixed_intensive_terms','observed':scaled_m['A'],'expected':0.0,'pass':abs(scaled_m['A'])<=1e-9})
 rng=__import__('numpy').random.default_rng(42)
 for j in range(5):
  fs=[]
  for _ in range(20):
   h=nx.gnp_random_graph(6,.5,seed=int(rng.integers(1<<30)));h.add_nodes_from(range(6));fs.append(h)
  sets=[run_bp0.shortest_edge_sets(x)[0] for x in fs]; slow=sum(sets[t][p]!=sets[t+1][p] for t in range(19) for p in sets[t])/(19*15)
  out.append({'test':f'vectorised_reference_{j}','observed':run_bp0.metric_trace(fs,(0,1))['lambda'],'expected':slow,'pass':abs(slow-run_bp0.metric_trace(fs,(0,1))['lambda'])<=1e-9})
 result={'tests':out,'pass':all(x['pass'] for x in out)}
 (HERE/'s1_amendment_1_result.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2)); return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
