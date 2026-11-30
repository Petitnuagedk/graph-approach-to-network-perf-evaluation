#!/usr/bin/env python3
from __future__ import annotations
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; IN=HERE/'amendment_3'; OUT=HERE/'amendment_4'; OUT.mkdir(exist_ok=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rho(x,y):
 x=np.asarray(x,float); y=np.asarray(y,float); ok=np.isfinite(x)&np.isfinite(y)
 if ok.sum()<3 or len(np.unique(x[ok]))<2 or len(np.unique(y[ok]))<2:return ''
 return float(spearmanr(x[ok],y[ok]).statistic)
def write(path,rows):
 fs=sorted({k for r in rows for k in r})
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fs);w.writeheader();w.writerows(rows)
def nums(rows,key):return [float(r[key]) for r in rows if r.get(key,'')!='']
def r2(y,xs):
 y=np.asarray(y,float); X=np.column_stack([np.ones(len(y)),*map(lambda z:np.asarray(z,float),xs)])
 return float(1-np.sum((y-X@np.linalg.lstsq(X,y,rcond=None)[0])**2)/np.sum((y-y.mean())**2)) if len(y)>2 and np.var(y)>0 else ''
def main():
 with (IN/'metrics_amendment_3.csv').open(newline='') as f: rows=list(csv.DictReader(f))
 for r in rows: r['health_deficit']=str(1-float(r['H_bar']))
 corr=[]; strata=[]; var=[]; summary=[]
 metrics=['A','lambda','health_deficit','mean_E_glob','mean_C_D']
 targets=['mean_edge_up_fraction','mean_edge_flip_rate','Dbar','probe_uptime']
 for source in ['Y','E']:
  for fam in ['geodesic','rgg','ws','er','ba']:
   rr=[r for r in rows if r['source']==source and r['family']==fam]
   if not rr:continue
   d=[float(r['Dbar']) for r in rr]; zero=sum(x==0 for x in d)/len(d); near=sum(abs(x)<=1e-12 for x in d); q=np.quantile(d,[0,.25,.5,.75,1]); ties=len(d)-len(set(d))
   summary.append({'source':source,'family':fam,'n':len(rr),'Dbar_zero_fraction':zero,'Dbar_near_zero_count':near,'Dbar_q0':q[0],'Dbar_q25':q[1],'Dbar_q50':q[2],'Dbar_q75':q[3],'Dbar_q100':q[4],'Dbar_tie_count':ties})
   for metric in metrics:
    for target in targets+(['p_edge','life','stability','pathPersistency'] if source=='Y' else ['pi','mean_up_duration']):
     corr.append({'source':source,'family':fam,'metric':metric,'target':target,'rho':rho(nums(rr,metric if metric!='health_deficit' else 'health_deficit'),nums(rr,target))})
   if source=='Y':
    groups=sorted(set(r['p_edge'] for r in rr)); dynamics=['life','stability','pathPersistency']
    for g in groups:
     x=[r for r in rr if r['p_edge']==g]
     for m in ['A','lambda','health_deficit']:
      z=nums(x,m); total=nums(rr,m); strata.append({'source':source,'family':fam,'stratum':'p_edge','value':g,'metric':m,'n':len(z),'range':max(z)-min(z),'sd_ddof1':float(np.std(z,ddof=1)) if len(z)>1 else '','total_range':max(total)-min(total),'within_total_ratio':(max(z)-min(z))/(max(total)-min(total)) if max(total)>min(total) else '','density_dominated':(max(z)-min(z))/(max(total)-min(total))<.25 if max(total)>min(total) else False})
    density=nums(rr,'mean_edge_up_fraction'); dyn=[nums(rr,x) for x in dynamics]
   else:
    groups=sorted(set((r['pi'],r['mean_up_duration']) for r in rr)); dynamics=['pi','mean_up_duration']
    for g in groups:
     x=[r for r in rr if (r['pi'],r['mean_up_duration'])==g]
     for m in ['A','lambda','health_deficit']:
      z=nums(x,m); total=nums(rr,m); strata.append({'source':source,'family':fam,'stratum':'pi_L','value':f'{g[0]}_{g[1]}','metric':m,'n':len(z),'range':max(z)-min(z),'sd_ddof1':float(np.std(z,ddof=1)) if len(z)>1 else '','total_range':max(total)-min(total),'within_total_ratio':(max(z)-min(z))/(max(total)-min(total)) if max(total)>min(total) else '','density_dominated':(max(z)-min(z))/(max(total)-min(total))<.25 if max(total)>min(total) else False})
    density=nums(rr,'mean_edge_up_fraction'); dyn=[nums(rr,x) for x in dynamics]
   var.append({'source':source,'family':fam,'n':len(rr),'A_R2_edge_fraction_alone':r2(nums(rr,'A'),[density]),'A_R2_dynamics_parameters':r2(nums(rr,'A'),dyn),'dynamics_parameters':','.join(dynamics),'interpretation':'descriptive, not causal'})
   # Per-term plots: Y colored by stability; E colored by L.
   color_key='stability' if source=='Y' else 'mean_up_duration'; cmap=plt.get_cmap('viridis'); cats=sorted(set(r[color_key] for r in rr)); colors={c:cmap(i/max(1,len(cats)-1)) for i,c in enumerate(cats)}
   fig,axs=plt.subplots(1,2,figsize=(10,4));
   for c in cats:
    x=[float(r['mean_edge_up_fraction']) for r in rr if r[color_key]==c];
    axs[0].scatter(x,nums([r for r in rr if r[color_key]==c],'lambda'),label=f'{color_key}={c}',alpha=.75)
    axs[1].scatter(x,nums([r for r in rr if r[color_key]==c],'health_deficit'),label=f'{color_key}={c}',alpha=.75)
   axs[0].set(xlabel='mean edge-up fraction',ylabel='lambda'); axs[1].set(xlabel='mean edge-up fraction',ylabel='1 - H_bar')
   for ax in axs: ax.legend(title=f'{source} {fam}',fontsize=7); ax.grid(alpha=.2)
   fig.tight_layout(); fig.savefig(OUT/f'per_term_{source}_{fam}.png',dpi=150); plt.close(fig)
 write(OUT/'dbar_distribution.csv',summary); write(OUT/'rank_correlations.csv',corr); write(OUT/'within_strata.csv',strata); write(OUT/'variance_partition.csv',var)
 prov=OUT/'PROVENANCE.md'; prov.write_text('Amendment 4 is descriptive and written after BP0 results; existing outputs are read-only.\nS3 FAIL remains on record; no gate was rescued or relaxed.\npostprocess_amendment_4.py SHA-256: '+sha(HERE/'postprocess_amendment_4.py')+'\nInput: amendment_3/metrics_amendment_3.csv. New CSVs and PNGs are produced by postprocess_amendment_4.py; final hashes are in MANIFEST.sha256.\n')
 geo=[x for x in summary if x['family']=='geodesic'];
 report=['# BP0 Amendment 4 post-mortem','', '| Gate decision | Status |','|---|---|','| S2 | PASS |','| S3 | FAIL; unchanged | geodesic rho(A,Dbar) Y=0.1046, E=0.1766 |','', 'Written after BP0 results; descriptive only. Existing outputs were read-only; no generation, P0, or ns-3 run. S3 was not rescued or relaxed.', 'Geodesic Dbar: see dbar_distribution.csv for zero fractions, quantiles, and tie counts; ties/near-zero values are assessed there.', 'Rank correlations: rank_correlations.csv. Y and E are never pooled.', 'Within-stratum ranges/SDs and density-dominated flags: within_strata.csv.', 'Variance partition (descriptive R2): variance_partition.csv.', 'Per-term plots with legends: per_term_Y_geodesic.png and per_term_E_geodesic.png; analogous plots exist for all families.', 'Proposal, post hoc: future tracking covariates mean E_glob and probe uptime; proposal thresholds rho>=0.6 for tracking and |rho|<0.3 for flatness.', 'Proposal, post hoc: report lambda and 1-H_bar as a two-axis diagnostic alongside scalar A; no adoption.', 'PROVENANCE: see PROVENANCE.md.', 'Beta pilot variants: 0/40','Protocol variants (Alpha ledger): 0','', 'Stop: no P0 and no ns-3.', 'Decisions needed: waive S3 for the pilot as an explicit deviation or amend the gate; two-axis plot versus scalar A; A versus A_rel; G0; Beta cap.']
 (OUT/'report_amendment_4.md').write_text('\n'.join(report)+'\n')
 files=[p for p in OUT.iterdir() if p.is_file() and p.name not in {'MANIFEST.sha256','manifest_verification.txt'}]; man=OUT/'MANIFEST.sha256'; man.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(files))); ok=all({z.split()[1]:z.split()[0] for z in man.read_text().splitlines()}.get(p.name)==sha(p) for p in files); (OUT/'manifest_verification.txt').write_text(f'files={len(files)} verified={ok}\n')
 print(json.dumps({'geodesic_summary':geo,'manifest_verified':ok,'report_lines':len(report)},indent=2))
if __name__=='__main__':main()
