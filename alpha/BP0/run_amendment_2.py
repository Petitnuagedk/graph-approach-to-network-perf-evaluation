#!/usr/bin/env python3
from __future__ import annotations
import json, math, sys
from pathlib import Path
import networkx as nx
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0, str(HERE))
import run_bp0

TOL=1e-12

def bfs_efficiency(g):
    nodes=list(g.nodes()); n=len(nodes); total=0.0
    for u in nodes:
        dist=nx.single_source_shortest_path_length(g,u)
        for v in nodes:
            if u != v and v in dist:
                total += 1.0/dist[v]
    return total/(n*(n-1)) if n > 1 else 0.0

def nx_efficiency(g):
    return nx.global_efficiency(g)

def degree_centralization(g):
    lcc=max(nx.connected_components(g), key=len, default=set())
    ds=dict(g.subgraph(lcc).degree()); n=len(lcc); dm=max(ds.values(), default=0)
    return sum(dm-d for d in ds.values())/((n-1)*(n-2)) if n >= 3 else 0.0

def slow_pair_edge_set(g,u,v):
    if not nx.has_path(g,u,v): return frozenset()
    edges=set()
    for path in nx.all_shortest_paths(g,u,v):
        edges.update((min(a,b),max(a,b)) for a,b in zip(path,path[1:]))
    return frozenset(edges)

def slow_lambda(frames):
    nodes=sorted(frames[0]); pairs=[(u,v) for i,u in enumerate(nodes) for v in nodes[i+1:]]
    sets=[[slow_pair_edge_set(g,u,v) for u,v in pairs] for g in frames]
    return sum(sets[t][j] != sets[t+1][j] for t in range(len(frames)-1) for j in range(len(pairs)))/((len(frames)-1)*len(pairs))

def hand_values(g):
    n=g.number_of_nodes(); e_un=sum(1/nx.shortest_path_length(g,u,v) for i,u in enumerate(g) for v in list(g)[i+1:] if nx.has_path(g,u,v))
    e_ordered=2*e_un/(n*(n-1)); cd=degree_centralization(g); h=e_ordered*(1-cd)
    return {'E_unordered':e_un/(n*(n-1)/2),'E_ordered':e_ordered,'C_D':cd,'H_bar':h,'A':n*(1-h)}

def main():
    graphs={'K4':nx.complete_graph(4),'P4':nx.path_graph(4),'C4':nx.cycle_graph(4)}
    expected={'K4':{'E':1.0,'H':1.0,'A':0.0},'P4':{'E':13/18,'H':13/27,'A':56/27},'C4':{'E':5/6,'H':5/6,'A':2/3}}
    preflight=[]
    for name,g in graphs.items():
        hand=hand_values(g); nxv=nx_efficiency(g); bfs=bfs_efficiency(g)
        preflight.append({'fixture':name,'hand':hand,'networkx_global_efficiency':nxv,'bruteforce_bfs_efficiency':bfs,'pass':max(abs(hand['E_ordered']-nxv),abs(hand['E_ordered']-bfs),abs(nxv-bfs))<=TOL})
    preflight_pass=all(x['pass'] for x in preflight)
    result={'preflight':preflight,'preflight_pass':preflight_pass,'tests':[],'pass':False}
    if not preflight_pass:
        (HERE/'s1_amendment_2_result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2)); return 1
    for name,g in graphs.items():
        m=run_bp0.metric_trace([g]*20,(0,1)); ex=expected[name]
        result['tests'] += [
            {'test':name+'_lambda','observed':m['lambda'],'expected':0.0,'pass':abs(m['lambda'])<=TOL},
            {'test':name+'_H_bar','observed':m['H_bar'],'expected':ex['H'],'pass':abs(m['H_bar']-ex['H'])<=TOL},
            {'test':name+'_A','observed':m['A'],'expected':ex['A'],'pass':abs(m['A']-ex['A'])<=TOL}]
    disconnected=graphs['P4'].copy(); disconnected.remove_edge(1,2)
    ad=run_bp0.metric_trace([disconnected]*20,(0,3))['A']; ar=run_bp0.metric_trace([graphs['P4']]*20,(0,3))['A']
    result['tests'] += [{'test':'disconnected_A_positive','observed':ad,'expected':'>0','pass':ad>0},{'test':'restored_edge_reduces_A','observed':{'disconnected':ad,'restored':ar},'expected':'disconnected > restored','pass':ad>ar}]
    relabeled=nx.relabel_nodes(graphs['P4'],{0:3,1:2,2:1,3:0})
    lm1=run_bp0.metric_trace([graphs['P4'],relabeled]*10,(0,3))['lambda']; lm2=run_bp0.metric_trace([graphs['P4'],relabeled]*10,(3,0))['lambda']
    result['tests'].append({'test':'lambda_relabel_invariance','observed':lm1,'expected':lm2,'pass':abs(lm1-lm2)<=TOL})
    k8=nx.complete_graph(8); a8=run_bp0.metric_trace([k8]*20,(0,1))['A']
    result['tests'].append({'test':'N_scaling_fixed_intensive_terms','observed':a8,'expected':0.0,'pass':abs(a8)<=TOL})
    rng=__import__('numpy').random.default_rng(42)
    for j in range(5):
        frames=[]
        for _ in range(20):
            h=nx.gnp_random_graph(6,.5,seed=int(rng.integers(1<<30))); h.add_nodes_from(range(6)); frames.append(h)
        observed=run_bp0.metric_trace(frames,(0,1))['lambda']; reference=slow_lambda(frames)
        result['tests'].append({'test':f'networkx_reference_{j}','observed':observed,'expected':reference,'pass':abs(observed-reference)<=1e-9})
    result['pass']=all(x['pass'] for x in result['tests'])
    (HERE/'s1_amendment_2_result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2)); return 0 if result['pass'] else 1

if __name__=='__main__': raise SystemExit(main())
