#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,subprocess,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
HERE=Path(__file__).resolve().parent; REPO=HERE.parents[3]
B5=REPO/'simple-graph-experiments-v2/beta/B5'; B6=REPO/'simple-graph-experiments-v2/beta/B6'; A1=REPO/'simple-graph-experiments-v2/alpha/A1/results'; NS3_HASH='7a2ecf7ceaa98da97e23f6b9730dada01e3548458617d8ba454d57d15d0dfa7e'; PREREG_HASH='ea1369f0e1138678990f3c740e4bc9b973935f7d763a1d259427afcf1f493565'; F=300; WARMUP={42:120,92:180}; PHI={42:.05,92:.015}; PROTOCOLS=('aodv','olsr'); SEEDS=(42,43,44)
OUT=HERE/'b7_1_runs'; INPUTS=OUT/'inputs'; RESULTS=OUT/'ns3-results'
def sha(p):
 h=hashlib.sha256();
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def rows(p):
 with open(p,newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def guard():
 m={x.split(':',1)[0]:int(x.split()[1]) for x in Path('/proc/meminfo').read_text().splitlines()}; used=m.get('SwapTotal',0)-m.get('SwapFree',0)
 if m.get('MemAvailable',0)<8*1024*1024 or used:raise RuntimeError(f'resource guard failed: available={m.get("MemAvailable")} swap={used}')
def selected():
 x=[r for r in rows(B6/'runs_e_only/selected_cells.csv') if r['candidate_rank']=='0']
 if len(x)!=10 or len({r['graph_id'] for r in x})!=10:raise RuntimeError('expected ten rank-0 family-size cells')
 return x
def graph_edges(gid):
 p=A1/'edge_lists'/f'{gid}.csv'; es={(min(int(r['u']),int(r['v'])),max(int(r['u']),int(r['v']))) for r in rows(p)}; return int(gid.split('_N')[1].split('_')[0]),es,sha(p)
def write_input(cell):
 n,static,gh=graph_edges(cell['graph_id']);
 if gh!=cell['graph_sha256']:raise RuntimeError('graph hash mismatch')
 fp=B5/cell['frame_path']
 if sha(fp)!=cell['frame_sha256']:raise RuntimeError('frame hash mismatch')
 with gzip.open(fp,'rt',encoding='utf8') as f: frames=[json.loads(x) for x in f if x.strip()]
 if len(frames)!=F:raise RuntimeError('wrong frame count')
 p=INPUTS/f"{cell['row_id']}.csv"; labels=[f'Node_{i}' for i in range(n)]
 with open(p,'w',encoding='utf8') as f:
  f.write(','.join(labels)+'\n')
  for block in range(WARMUP[n]+F):
   es=static if block<WARMUP[n] else {(min(int(u),int(v)),max(int(u),int(v))) for u,v in frames[block-WARMUP[n]]['edges']}
   for i in range(n):f.write(','.join('1' if i!=j and (min(i,j),max(i,j)) in es else '0' for j in range(n))+'\n')
   if block<WARMUP[n]+F-1:f.write('\n')
 return p
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');ap.add_argument('--ns3-dir',type=Path);ap.add_argument('--workers',type=int,choices=(1,2),default=2);a=ap.parse_args()
 if sha(HERE/'b7_1_prereg.md')!=PREREG_HASH:raise RuntimeError('B7-1 preregistration hash changed')
 if a.execute and (a.ns3_dir is None or not (a.ns3_dir/'ns3').is_file()):raise RuntimeError('valid ns3 directory required')
 if a.execute and sha(a.ns3_dir/'ns3')!=NS3_HASH:raise RuntimeError('ns3 hash differs from frozen B7-1 identity')
 chosen=selected();OUT.mkdir(exist_ok=True);INPUTS.mkdir(exist_ok=True);RESULTS.mkdir(exist_ok=True); plan=[]
 for i,c in enumerate(chosen,1):
  inp=INPUTS/f"{c['row_id']}.csv"
  if not inp.is_file():inp=write_input(c)
  for proto in PROTOCOLS:
   for seed in SEEDS:
    rid=f"B7_1_{c['graph_id']}_r0_{proto}_s{seed}";plan.append({**c,'protocol':proto,'seed':seed,'run_id':rid,'frames_csv':str(inp),'output_dir':str(RESULTS/rid)})
  print(f'prepared {i}/10 cells',flush=True)
 with open(OUT/'plan.csv','w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(plan[0]));w.writeheader();w.writerows(plan)
 existing={x.name for x in RESULTS.iterdir() if x.is_dir()}
 continuation=[r for r in plan if r['run_id'] not in existing]
 if not a.execute:print(json.dumps({'mode':'plan-only','variants':len(plan),'continuation_variants':len(continuation)},indent=2));return
 guard()
 def run_one(r):
  guard();out=Path(r['output_dir']);out.mkdir(exist_ok=True); flow=int(hashlib.sha256(f"B6|E|{r['graph_id']}|{r['candidate_rank']}".encode()).hexdigest()[:8],16)
  arg=f"scratch/graph-run --framesCsv={r['frames_csv']} --outDir={out} --routing={r['protocol']} --flows=Node_{r['probe_S']}:Node_{r['probe_R']} --dataRate=50kbps --packetSize=1024 --lossThresholdDb=150 --interpolate=false --defaultLossDb=1000000 --txPowerDbm=20 --linkUpLossDb=10 --linkDownLossDb=125 --fps=1 --seed={r['seed']} --warmup=0 --warmupMode=first --instrumentation=true --flowFraction={PHI[int(r['N'])]:.17g} --flowSeed={flow} --a3bForwardLog=false --dumpRoutes=true"
  t=time.time()
  with open(out/'process.log','w') as log:code=subprocess.call([str(a.ns3_dir/'ns3'),'run',arg],stdout=log,stderr=subprocess.STDOUT)
  return {**r,'exit_code':code,'status':'success' if code==0 else 'failed','elapsed_s':time.time()-t,'command':f"{a.ns3_dir/'ns3'} run {arg}"}
 ledger=[]
 with ThreadPoolExecutor(max_workers=a.workers) as pool:
  fs=[pool.submit(run_one,r) for r in continuation]
  for i,f in enumerate(as_completed(fs),1):ledger.append(f.result());print(f"B7-1 continuation progress: {i}/{len(continuation)} {ledger[-1]['run_id']} {ledger[-1]['status']}",flush=True)
 ledger.sort(key=lambda r:r['run_id'])
 with open(OUT/'protocol_ledger_continuation.jsonl','w') as f:
  for r in ledger:f.write(json.dumps(r,sort_keys=True)+'\n')
 print(json.dumps({'mode':'executed-continuation','variants':len(ledger),'success':sum(r['status']=='success' for r in ledger),'failed':sum(r['status']=='failed' for r in ledger)},indent=2))
if __name__=='__main__':main()
