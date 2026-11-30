#!/usr/bin/env python3
from __future__ import annotations
import csv, gzip, hashlib, itertools, json, math, shutil, time
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parent
A1=REPO/'simple-graph-experiments-v2/alpha/A1/results'
YROOT=REPO/'simple-graph-experiments-v2/alpha/A0R2/YaDyGaGa'
B5=REPO/'simple-graph-experiments-v2/beta/B5'
SNAP=HERE/'scratch_snapshot'
EXPECTED={
 'timelineBlockGenerator.py':'c10fa53afaf4ce323835ed0ffd87de0322b6df7ccc63918c22736b409c13a8a4',
 'frameGenerator.py':'e84971f89cb966a574bf447ce8135c0c241b407be14e5066db2f82f3c2ec6b4b',
 'dynaGraph.py':'8e75cb59139516bfcc6ccfe672281575c4e8490fdf03d5d5bbcbef8a8b203c42',
 'toolbox.py':'a5b977aaff8aa132d3b7c53b6609863fb6393e94a03bee239a12399ce144e485'}
F=300; LEVELS=tuple(round(i/10,1) for i in range(1,11))

def sha(p):
 h=hashlib.sha256();
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()

def quota(frames,life,stability):
 u=round(frames*life); d=frames-u
 k=0 if u==0 else 1 if d==0 else max(1,min(u,round(1+(1-stability)*(u-1))))
 return u,d,k

def cats(u,d,k):
 if u==0 or d==0:return {0:1}
 out={}
 for j in range(max(1,k-1),min(d,k+1)+1):
  b=2 if j==k else 1 if abs(j-k)==1 else 0
  if b: out[j]=b*math.comb(u-1,k-1)*math.comb(d-1,j-1)
 return out

def support(u,d,k):
 return 1 if u==0 or d==0 else 0 if k>d+1 else sum(cats(u,d,k).values())

def brute(frames,life,stability):
 u,d,k=quota(frames,life,stability); n=0
 for mask in range(1<<frames):
  bits=[(mask>>i)&1 for i in range(frames)]
  if sum(bits)!=u:continue
  runs=sum(bits[i] and (i==0 or not bits[i-1]) for i in range(frames))
  if runs==k:n+=1
 return n

def source_check():
 got={p.name:sha(p) for p in (YROOT/'yadygaga').glob('*.py') if p.name in EXPECTED}
 return {'expected':EXPECTED,'actual':got,'pass':got==EXPECTED}

def grid_audit():
 rows=[]
 for life,stab in itertools.product(LEVELS,LEVELS):
  u,d,k=quota(F,life,stab); rows.append({'life':life,'stability':stab,'U':u,'D':d,'K':k,'feasible':k<=d+1,'support':support(u,d,k)})
 return rows

def integrity_snapshot():
 source=B5/'candidate_inputs_reduced'
 SNAP.mkdir(exist_ok=True)
 copied=[]; invalid=[]
 # Only copy files whose size and mtime are unchanged across immediate stat checks.
 for p in sorted(source.rglob('*')) if source.exists() else []:
  if not p.is_file():continue
  s1=p.stat(); s2=p.stat()
  if (s1.st_size,s1.st_mtime_ns)!=(s2.st_size,s2.st_mtime_ns): invalid.append(str(p)); continue
  dest=SNAP/p.relative_to(B5); dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dest)
  try:
   with gzip.open(dest,'rt',encoding='utf-8') as f:
    for i,line in enumerate(f):
     obj=json.loads(line)
     if obj.get('frame')!=i:raise ValueError('frame index')
   copied.append(str(dest.relative_to(HERE)))
  except Exception as e: invalid.append(f'{p}:{e}')
 return {'copied':len(copied),'invalid':invalid,'metrics_in_frames':False,'note':'Frame JSONL contains frame/nodes/edges only; metric fields are not serialized.'}

def cost_profile():
 import sys
 sys.path.insert(0,str(YROOT))
 import networkx as nx
 from yadygaga.frameGenerator import FrameGenerator
 from yadygaga.timelineBlockGenerator import SPCTimelineBlockGenerator
 from yadygaga.dynaGraph import SPCDynamicGraph
 samples={42:('geodesic',42),92:('geodesic',92),162:('geodesic',162)}
 out=[]
 for n,(fam,size) in samples.items():
  ep=A1/'edge_lists'/f'{fam}_N{size}_r1.csv'; g=nx.Graph();g.add_nodes_from(range(size))
  with ep.open(newline='') as f:
   for r in csv.DictReader(f):g.add_edge(int(r['u']),int(r['v']))
  rows=[]
  for idx,(life,stab,pers) in enumerate(((.3,.3,.3),(.3,.6,.6),(.5,.5,.5),(.7,.7,.7),(.8,.8,.8))):
   t=time.perf_counter(); fg=FrameGenerator(); load=time.perf_counter()-t
   t=time.perf_counter(); fg.generateSPCFrames(g,0,1,trials=3000,p_edge=.5,seed=42+idx+10000,pathPersistency=pers); pool=time.perf_counter()-t
   t=time.perf_counter(); tl=SPCTimelineBlockGenerator(F,life,stab,seed=42+idx,pathPersistency=pers,behavior='patched').generate_blocks(); frames=SPCDynamicGraph().buildDynaGraph(tl,fg.path_up_frames,fg.path_down_frames,seed=20042+idx); assembly=time.perf_counter()-t
   t=time.perf_counter();
   # Use the registered reference implementation through the BP0 runner.
   import importlib.util
   spec=importlib.util.spec_from_file_location('bp0',REPO/'alpha/BP0/run_bp0.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); mod.YROOT=YROOT; mod.F=F
   metric=mod.metric_trace(frames,(0,1)); metric_time=time.perf_counter()-t
   t=time.perf_counter(); path=HERE/'scratch_profile.jsonl.gz';
   with gzip.open(path,'wt') as f:
    for j,h in enumerate(frames):f.write(json.dumps({'frame':j,'edges':sorted([min(a,b),max(a,b)] for a,b in h.edges())})+'\n')
   serial=time.perf_counter()-t
   rows.append({'candidate':idx,'load_s':load,'pool_s':pool,'assembly_s':assembly,'metric_s':metric_time,'serialization_s':serial,'total_s':load+pool+assembly+metric_time+serial})
  out.append({'N':n,'rows':rows})
 return out

def main():
 result={'source_check':source_check(),'grid':grid_audit(),'integrity':integrity_snapshot(),'brute':{},'cost_profile':None}
 for f in (12,20):
  checks=[]
  for life,stab in itertools.product(LEVELS,LEVELS):
   expected=support(*quota(f,life,stab)); observed=brute(f,life,stab); checks.append({'frames':f,'life':life,'stability':stab,'expected':expected,'observed':observed,'match':expected==observed})
  result['brute'][str(f)]={'checks':checks,'pass':all(x['match'] for x in checks)}
 result['cost_profile']=cost_profile()
 (HERE/'t0_result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'source_pass':result['source_check']['pass'],'feasible_y_cells':sum(x['feasible'] for x in result['grid']),'y_cells':len(result['grid']),'brute_pass':{k:v['pass'] for k,v in result['brute'].items()},'snapshot_files':result['integrity']['copied']},indent=2))

if __name__=='__main__':main()
