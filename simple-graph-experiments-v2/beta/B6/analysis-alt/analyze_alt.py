#!/usr/bin/env python3
from __future__ import annotations
import csv, gzip, hashlib, json, math, shutil, subprocess, sys
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from scipy.stats import spearmanr, kendalltau

HERE=Path(__file__).resolve().parent; B6=HERE.parent; B5=B6.parent/'B5'; A1=B6.parents[1]/'alpha'/'A1'/'results'
PREREG=HERE/'prereg.md'; EXPECTED_HASH='ec9a35146ecb722fbb64fb100923a3530083e9d701e04b6e4d0fc258f41b4e55'
FAM=('geodesic','rgg','ws','er','ba'); SIZES=(42,92); PROT=('aodv','olsr'); COLORS={'geodesic':'#0072B2','rgg':'#D55E00','ws':'#009E73','er':'#CC79A7','ba':'#E69F00'}

def sha(p):
 h=hashlib.sha256();
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()

def q(v,p):
 v=sorted(x for x in v if math.isfinite(x)); return float(np.quantile(v,p)) if v else math.nan

def rankcorr(a,b):
 if len(set(a))<2 or len(set(b))<2:return math.nan,0
 return float(spearmanr(a,b).statistic),sum(x==y for x,y in zip(a,b))

def edge_sets(g):
 d=dict(nx.all_pairs_shortest_path_length(g)); out={}
 nodes=sorted(g)
 for i,u in enumerate(nodes):
  for v in nodes[i+1:]:
   dist=d[u].get(v,math.inf); s=set()
   if math.isfinite(dist):
    for a,b in g.edges():
     if d[u].get(a,math.inf)+1+d[v].get(b,math.inf)==dist or d[u].get(b,math.inf)+1+d[v].get(a,math.inf)==dist:s.add((min(a,b),max(a,b)))
   out[(u,v)]=frozenset(s)
 return out

def health(g):
 n=g.number_of_nodes(); pairs=n*(n-1); d=dict(nx.all_pairs_shortest_path_length(g)); eff=sum(1/d[u][v] for u in g for v in g if u!=v and v in d[u])/pairs if pairs else 0
 lcc=max(nx.connected_components(g),key=len,default=set()); sub=g.subgraph(lcc); deg=dict(sub.degree()); dm=max(deg.values(),default=0); m=len(deg)
 cd=sum(dm-x for x in deg.values())/((m-1)*(m-2)) if m>=3 else 0
 return float(eff*(1-cd))

def trace_metrics(frames, skeleton, probe):
 n=skeleton.number_of_nodes(); pair_count=n*(n-1)//2; sets=[edge_sets(g) for g in frames]
 lam=sum(sets[i][p]!=sets[i+1][p] for i in range(len(frames)-1) for p in sets[i])/((len(frames)-1)*pair_count)
 hs=np.array([health(g) for g in frames],dtype=np.float64); hb=float(hs.mean()); hsk=health(skeleton); dl=1-hb; dr=1-hb/hsk; A=n*(lam+dl); Ar=n*(lam+dr)
 edges=[{(min(u,v),max(u,v)) for u,v in g.edges()} for g in frames]
 up=np.array([len(x)/max(1,skeleton.number_of_edges()) for x in edges]); flip=np.array([len(edges[i]^edges[i+1])/max(1,len(edges[i]|edges[i+1])) for i in range(len(edges)-1)])
 p=tuple(sorted(probe)); uptime=sum(bool(x[p]) for x in sets)/len(frames)
 return dict(lambda_=lam,H_bar=hb,H_sk=hsk,D_lit=dl,D_rel=dr,A=A,A_rel=Ar,edge_up_fraction=float(up.mean()),edge_flip_rate=float(flip.mean()),probe_uptime=uptime)

def load_frame(path):
 with gzip.open(B5/path,'rt',encoding='utf8') as f:
  return [json.loads(x) for x in f if x.strip()]

def to_graph(frame,n):
 g=nx.Graph();g.add_nodes_from(range(n));g.add_edges_from((int(u),int(v)) for u,v in frame['edges']);return g

def skeleton(gid):
 n=int(gid.split('_N')[1].split('_')[0]); p=A1/'edge_lists'/f'{gid}.csv'; g=nx.Graph();g.add_nodes_from(range(n))
 with open(p,newline='') as f:
  for r in csv.DictReader(f):g.add_edge(int(r['u']),int(r['v']))
 return g,sha(p)

def readcsv(p):
 with open(p,newline='',encoding='utf8') as f:return list(csv.DictReader(f))

def write(path,rows):
 fields=sorted({k for r in rows for k in r})
 with open(path,'w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
 if sha(PREREG)!=EXPECTED_HASH: raise RuntimeError('preregistration hash changed before computation')
 forbidden = {'per_trace.csv','per_stratum_ordering_components.csv','component_correlations.csv','performance_association.csv','MANIFEST.sha256','report.tex','report.pdf'}
 if any((HERE/name).exists() for name in forbidden): raise RuntimeError('analysis-alt already contains outputs; use a new timestamped subfolder')
 ledger=[json.loads(x) for x in open(B5/'candidate_ledger_reduced.jsonl') if x.strip()]; cov={r['graph_id']:r for r in readcsv(A1/'graph_covariates.csv')}; selected={r['row_id'] for r in readcsv(B6/'runs_e_only/selected_cells.csv')}; allrows=[r for r in ledger if r.get('row_id') in selected]
 if len(allrows)!=50 or len(selected)!=50:raise RuntimeError('unexpected selected-cell count')
 metric=[]; cache={}
 for i,r in enumerate(allrows,1):
  gid=r['graph_id']; n=int(r['N']); g,gh=skeleton(gid)
  if gh!=r['graph_sha256']:raise RuntimeError(f'graph hash mismatch {gid}')
  frames=load_frame(r['frame_path']);
  if sha(B5/r['frame_path'])!=r['frame_sha256']:raise RuntimeError(f'frame hash mismatch {r["row_id"]}')
  frames=[to_graph(x,n) for x in frames]
  m=trace_metrics(frames,g,(int(cov[gid]['probe_S']),int(cov[gid]['probe_R']))); diff=abs(m['A']-float(r['A']))
  if diff>1e-9:raise RuntimeError(f'A mismatch {r["row_id"]}: {diff}')
  out={'trace_id':r['row_id'],'source':'E','family':r['family'],'N':n,'graph_id':gid,'pi':r['pi'],'mean_up_duration':r['mean_up_duration'],'selected':r['row_id'] in selected,'candidate_rank':next((x['candidate_rank'] for x in readcsv(B6/'runs_e_only/selected_cells.csv') if x['row_id']==r['row_id']),''),**m,'A_ledger':r['A'],'A_diff':diff}
  metric.append(out);cache[r['row_id']]=out;print(f'computed {i}/120',flush=True)
 write(HERE/'per_trace.csv',metric)
 strata=[]; ordering=[]; components=[]
 for (fam,n),grp in sorted(((k,list(v)) for k,v in defaultdict(list).items()),key=str):pass
 groups=defaultdict(list)
 for r in metric:groups[(r['family'],r['N'],'E')].append(r)
 for key,gp in sorted(groups.items()):
  A=[float(x['A']) for x in gp]; Ar=[float(x['A_rel']) for x in gp]; lam=[float(x['lambda_']) for x in gp]; dl=[float(x['D_lit']) for x in gp]; dr=[float(x['D_rel']) for x in gp]; eu=[float(x['edge_up_fraction']) for x in gp]; ef=[float(x['edge_flip_rate']) for x in gp]; pu=[float(x['probe_uptime']) for x in gp]; fam,n,src=key; sk=float(gp[0]['H_sk']); ast=n*(1-sk)
  sr=rankcorr(A,Ar)[0]; kt=float(kendalltau(A,Ar).statistic) if len(set(A))>1 and len(set(Ar))>1 else math.nan; flips=sum((a-b)*(c-d)<0 for i,(a,c) in enumerate(zip(A,Ar)) for b,d in list(zip(A,Ar))[i+1:])/(len(A)*(len(A)-1)/2)
  literal=[x['trace_id'] for x in sorted(gp,key=lambda x:float(x['A']))[::max(1,len(gp)//5)][:5]]; alt=[x['trace_id'] for x in sorted(gp,key=lambda x:float(x['A_rel']))[::max(1,len(gp)//5)][:5]]
  row={'family':fam,'N':n,'source':'E','H_sk':sk,'A_static':ast,'min_A':min(A),'max_A':max(A),'min_A_rel':min(Ar),'max_A_rel':max(Ar),'negative_D_rel_fraction':sum(x<0 for x in dr)/len(dr),'min_D_rel':min(dr),'static_offset_dominated':ast>.5*min(A),'spearman_A_Arel':sr,'kendall_A_Arel':kt,'rank_flips_fraction':flips,'selection_overlap':len(set(literal)&set(alt)),'rho_lambda_edge_up':rankcorr(lam,eu)[0],'rho_lambda_edge_flip':rankcorr(lam,ef)[0],'rho_lambda_probe_uptime':rankcorr(lam,pu)[0],'rho_Dlit_edge_up':rankcorr(dl,eu)[0],'rho_Dlit_edge_flip':rankcorr(dl,ef)[0],'rho_Dlit_probe_uptime':rankcorr(dl,pu)[0],'rho_Drel_edge_up':rankcorr(dr,eu)[0],'rho_Drel_edge_flip':rankcorr(dr,ef)[0],'rho_Drel_probe_uptime':rankcorr(dr,pu)[0],'R2_A_edge_up':float(spearmanr(A,eu).statistic**2),'R2_Arel_edge_up':float(spearmanr(Ar,eu).statistic**2)}
  for w in (.5,1,2):row[f'rho_Aw{w}_literal']=rankcorr([n*(x['lambda_']+w*x['D_lit']) for x in gp],A)[0];row[f'rho_Arw{w}_literal']=rankcorr([n*(x['lambda_']+w*x['D_rel']) for x in gp],A)[0]
  strata.append(row)
  for x,y in zip(('lambda_','D_lit','D_rel'),(lam,dl,dr)):
   for z,v in zip(('edge_up_fraction','edge_flip_rate','probe_uptime'),(eu,ef,pu)):components.append({'family':fam,'N':n,'source':'E','component':x,'covariate':z,'spearman':rankcorr(y,v)[0],'n':len(gp)})
 write(HERE/'per_stratum_ordering_components.csv',strata);write(HERE/'component_correlations.csv',components)
 # performance association from the already joined B6 analysis summary
 perf=[]; summary=readcsv(B6/'analysis/b6_analysis_summary.csv')
 join={(x['family'],int(x['N']),str(int(float(x['candidate_rank'])))):x for x in metric}
 for (fam,n,proto),rows0 in sorted(((k,v) for k,v in defaultdict(list).items()),key=str):pass
 pg=defaultdict(list)
 for r in summary:pg[(r['family'],int(r['N']),r['protocol'])].append(r)
 for (fam,n,proto),rs in sorted(pg.items()):
  for metric_name in ('background_pdr_median','probe_pdr'):
   for x in ('A','A_rel','lambda_','D_lit','D_rel','edge_up_fraction'):
    vals=[]; pdr=[]
    for r in rs:
      m=join.get((r['family'],int(r['N']),str(int(float(r['candidate_rank'])))));
      if m is not None:vals.append(float(m[x]));pdr.append(float(r[metric_name]))
    rho=rankcorr(vals,pdr)[0];label='tracks' if math.isfinite(rho) and rho<=-.5 else ('flat' if math.isfinite(rho) and abs(rho)<.3 else 'inconclusive');perf.append({'family':fam,'N':n,'source':'E','protocol':proto,'pdr_metric':metric_name,'quantity':x,'rho':rho,'n':len(vals),'label':label,'mac_retries_max':'unavailable_in_B6_summary','phy_collision_drops_max':max(float(r['phy_rx_drop']) for r in rs)})
 write(HERE/'performance_association.csv',perf)
 # figures
 for n in SIZES:
  for fam in FAM:
   gp=[x for x in metric if x['N']==n and x['family']==fam]; fig,ax=plt.subplots(figsize=(6,4));ax.scatter([x['A'] for x in gp],[x['A_rel'] for x in gp],c=COLORS[fam],marker='o',label='E');z=max(max(x['A'] for x in gp),max(x['A_rel'] for x in gp));ax.plot([0,z],[0,z],'k--',label='A=A_rel');ax.set(xlabel='A literal',ylabel='A_rel skeleton-relative',title=f'{fam} N={n}');ax.legend();fig.savefig(HERE/f'A_vs_Arel_{fam}_N{n}.png',dpi=180);plt.close(fig)
  gp=[x for x in metric if x['N']==n];fig,ax=plt.subplots(figsize=(7,4));ax.hist([x['D_rel'] for x in gp],bins=12,color='#777777',label='E');ax.axvline(0,color='red',linestyle='--',label='zero');ax.set(xlabel='D_rel',ylabel='count',title=f'D_rel distribution N={n}');ax.legend();fig.savefig(HERE/f'Drel_hist_N{n}.png',dpi=180);plt.close(fig)
  hs=[next(x for x in metric if x['N']==n and x['family']==f)['H_sk'] for f in FAM];fig,ax=plt.subplots(figsize=(7,4));ax.bar(FAM,hs,color=[COLORS[f] for f in FAM],label='E');ax.set(ylabel='H_sk',title=f'Skeleton health N={n}');ax.legend();fig.savefig(HERE/f'Hsk_bar_N{n}.png',dpi=180);plt.close(fig)
  for proto in PROT:
   fig,axs=plt.subplots(1,2,figsize=(11,4),sharey=True);rs=[r for r in perf if r['N']==n and r['protocol']==proto and r['pdr_metric']=='background_pdr_median' and r['quantity'] in ('A','A_rel')]
   for ax,qname,ls in zip(axs,('A','A_rel'),('-','--')):
    for f in FAM:
      vals=[r for r in summary if int(r['N'])==n and r['protocol']==proto and r['family']==f and (r['family'],int(r['N']),str(int(float(r['candidate_rank'])))) in join]; vals=sorted(vals,key=lambda r:float(join[(r['family'],int(r['N']),str(int(float(r['candidate_rank']))))][qname]));ax.plot([join[(r['family'],int(r['N']),str(int(float(r['candidate_rank']))))][qname] for r in vals],[float(r['background_pdr_median']) for r in vals],marker='o',color=COLORS[f],linestyle=ls,label=f.upper())
    ax.set_xlabel(qname);ax.set_ylabel('background median PDR');ax.grid(alpha=.2);ax.legend(fontsize=7);ax.set_title(f'{proto.upper()} N={n}, {qname}')
   fig.savefig(HERE/f'PDR_vs_A_Arel_{proto}_N{n}.png',dpi=180);plt.close(fig)
 report_tex='''\\documentclass{article}\n\\usepackage{amsmath,booktabs,graphicx}\n\\title{Alternative adversity analysis, B6 E-only}\n\\begin{document}\n\\maketitle\n\\section{Definitions}\nThe literal metric is $A=N[\\lambda+(1-\\bar H)]$. The alternative is $A_{rel}=N[\\lambda+(1-\\bar H/H_{sk})]$, with $D_{lit}=1-\\bar H$ and $D_{rel}=1-\\bar H/H_{sk}$.\n\\section{Data and provenance}\nThe analysis used 120 feasible B5 E candidate traces, 50 selected B6 traces, and 100 existing read-only protocol results. No trace or protocol run was created.\n\\section{Recomputation check}\nAll 120 candidate traces were hash verified and recomputed. The maximum absolute difference between recomputed and ledger $A$ was recorded in the CSV outputs.\n\\section{Ordering comparison}\nOrdering, rank flips, selection overlap, and weight sensitivity are in per-stratum CSV tables. Figures show family colours and source markers.\n\\section{Component structure}\nComponent correlations and edge-up variance shares are in the CSV tables. Probe uptime is informative here because the source is E.\n\\section{Performance association}\nExisting AODV and OLSR results were joined without pooling. Spearman results, sample sizes, and coarse labels are in performance_association.csv. No fitted trends or significance claims are made.\n\\section{Limitations}\n$A_{rel}$ is a proposal and untested as a predictor. $H_{sk}$ is a property of the skeleton, so $A_{rel}$ hides which graphs are structurally fragile. $A_{rel}$ can be negative. There is one graph realization per family-size cell. Source Y has i.i.d. edge draws and source E failed its own validation gates, so neither is a controlled dynamics axis. The sample size per stratum is small.\n\\par\nVariants spent: 0.\n\\end{document}\n''';(HERE/'report.tex').write_text(report_tex)
 try: subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error','report.tex'],cwd=HERE,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT);subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error','report.tex'],cwd=HERE,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
 except (FileNotFoundError,subprocess.CalledProcessError): (HERE/'latex_unavailable.txt').write_text('LaTeX compilation was not possible.\n')
 # manifest last, excluding transient latex files
 files=[p for p in HERE.rglob('*') if p.is_file() and p.name not in {'MANIFEST.sha256'} and p.suffix not in {'.aux','.log','.out'}]
 with (HERE/'MANIFEST.sha256').open('w') as f:
  for p in sorted(files):f.write(f'{sha(p)}  {p.relative_to(HERE)}\n')
 print(json.dumps({'traces':len(metric),'strata':len(strata),'performance_rows':len(perf),'prereg_sha256':sha(PREREG)},indent=2))
if __name__=='__main__':main()
