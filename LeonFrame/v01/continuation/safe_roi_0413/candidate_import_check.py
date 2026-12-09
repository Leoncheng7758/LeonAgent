"""Read-only checks for pending public manifests, no checkpoint or training access required."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('dataset_stats',type=Path);p.add_argument('--key',required=True)
a=p.parse_args()
b=json.loads(a.dataset_stats.read_text())[a.key]
seen=set()
for r in b['teacher_candidates']:
 v=r.get('visual_review')
 if not v or not v.get('pass'):continue
 assert r['id'] not in seen;seen.add(r['id'])
 f=r['frames_time']
 assert len(f)==3 and f[0]+f[-1]==2*f[1]
 assert (f[-1]-f[0])/20==r['span_s']
 assert r['psnr']>=28 and r['ssim']>=.90 and r['roi']>=21
 assert len(r['files'])==len(r['dct63bits'])==3
 assert all(len(h)==64 for h in r['files'].values())
 assert all(len(h)==16 and not (int(h,16)&1) for h in r['dct63bits'].values())
 assert len(r['source_sha256'])==64 and len(r['prediction_sha256'])==64
print('Verified pending metadata only:',len(seen),'distinct candidate rows. No disk model, inference, admission, or training claimed.')
