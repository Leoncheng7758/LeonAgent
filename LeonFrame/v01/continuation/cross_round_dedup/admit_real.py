import json,hashlib
from pathlib import Path as P
import numpy as np
from PIL import Image
from screen import ph
m=json.loads(P('review.json').read_text());keep=m['keep'];rows=[];srcs=[];seen=[];used=set()
past=json.loads(P('git_v01/reports/dataset_stats.json').read_text())
public_fingerprints=[]
exact=set()
def walk(x):
 if isinstance(x,dict):
  for k,v in x.items():
   if k in ('files','frame_hashes') and isinstance(v,dict):exact.update(h for h in v.values() if isinstance(h,str) and len(h)==64)
   if k=='dct63bits' and isinstance(v,dict) and all(n in v for n in ('F0.png','F1.png','F2.png')):
    q=np.stack([np.unpackbits(np.frombuffer(bytes.fromhex(v[n]),dtype=np.uint8))[:63].astype(bool) for n in ('F0.png','F1.png','F2.png')])
    if not any(np.array_equal(q,t) for t in public_fingerprints): public_fingerprints.append(q)
   walk(v)
 if isinstance(x,list):
  for v in x: walk(v)
walk(past)
print('Prior durable signatures:',len(public_fingerprints),'exact frame digests:',len(exact),flush=True)
seen.extend(public_fingerprints)

for f in sorted(P('candidates').glob('*/manifest.json')):
 d=json.loads(f.read_text());k=d['id'];srcs.append(d)
 for r in d['rows']:
  if r['status']!='await_visual':continue
  p=f.parent/r['group'];i=k+'/'+r['group']
  if i not in keep:r.update(status='visual_rejected',reason=m['reject'][k]);continue
  used.add(i)
  z=np.stack([ph(np.asarray(Image.open(p/n).convert('RGB'))) for n in ('F0.png','F1.png','F2.png')])
  if len(set(r['files'].values()))!=3 or any(h in exact for h in r['files'].values()) or any((z!=q).sum()/z.size<.085 for q in seen):
   r.update(status='perceptual_or_frame_duplicate',reason='cross-source or frame duplicate');continue
  seen.append(z);r.update(status='admitted',reason=keep[i])
  rows.append(dict(id=i,input_dir=str(p),source_sha256=d['original_sha256'],source_sha1=d['original_sha1'],source_url=d['source'],author=d['author'],license=d['license'],files=r['files'],frames_time=r['frames'],source_kind='real_video',changes=d['changes']))
assert used==set(keep),set(keep)-used
P('real_verified.json').write_text(json.dumps(rows,indent=2));P('screen_review.json').write_text(json.dumps(srcs,indent=2));print('admitted real frames:',len(rows))
