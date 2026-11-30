#!/usr/bin/env python3
import csv
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NS3 = Path('/home/hledirach/Documents/sp1-sp2')
FRAMES = ROOT / 'simple-graph-experiments-v2/alpha/A4/A4.5/inputs/geodesic_N42_r1__F420.csv'
PROBE = 'Node_0:Node_16'
FLOW_SEED = '2854691897'
BASE = [
    './ns3', 'run', 'scratch/graph-run',
    f'--framesCsv={FRAMES}',
    '--routing={protocol}', '--outDir={out}', f'--flows={PROBE}',
    '--dataRate=50kbps', '--packetSize=1024', '--lossThresholdDb=150',
    '--interpolate=false', '--defaultLossDb=1000000', '--txPowerDbm=20',
    '--linkUpLossDb=10', '--linkDownLossDb=125', '--fps=1', '--seed=42',
    '--warmup=0', '--warmupMode=first', '--instrumentation=true',
    '--flowFraction=0.05', f'--flowSeed={FLOW_SEED}',
    '--a3bForwardLog=false', '--dumpRoutes=true',
]

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def one(protocol):
    out = HERE / 'runs' / protocol
    out.mkdir(parents=True, exist_ok=False)
    cmd = [x.format(protocol=protocol, out=out) for x in BASE]
    (out / 'command.txt').write_text(' '.join(cmd) + '\n')
    with (out / 'process.log').open('w') as log:
        code = subprocess.call(cmd, cwd=NS3, stdout=log, stderr=subprocess.STDOUT)
    flows = [r for r in rows(out / 'flows.csv') if r.get('protocol') == protocol]
    probe = next(r for r in flows if r.get('is_probe') == '1')
    background = [r for r in flows if r.get('is_probe') != '1']
    replay = rows(out / 'trace_replay_results.csv')[0]
    result = {
        'protocol': protocol,
        'exit_code': code,
        'probe_tx': int(probe['offered_packets']),
        'probe_rx': int(probe['delivered_unique_packets']),
        'background_tx': sum(int(r['offered_packets']) for r in background),
        'background_rx': sum(int(r['delivered_unique_packets']) for r in background),
        'ip_tx': int(replay['ip_tx_cb_calls']),
        'ip_rx': int(replay['ip_rx_cb_calls']),
        'control_packets': int(replay['control_packets']),
        'control_bytes': int(replay['control_bytes']),
        'flow_count': len(flows),
        'phi': '0.05',
        'frames': int(replay['frame_apply_calls']),
        'command': ' '.join(cmd),
    }
    (out / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    return result

def main():
    if not FRAMES.is_file():
        raise SystemExit(f'missing read-only A4.5 frame input: {FRAMES}')
    results = [one('aodv'), one('olsr')]
    fields = list(results[0])
    with (HERE / 'p0_results.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(results)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
