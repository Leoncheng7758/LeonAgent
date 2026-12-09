import json,hashlib,os
from pathlib import Path as P
import numpy as np
from PIL import Image
from screen import ph
m=json.loads(P('review.json').read_text());keep=m['keep'];rows=[];srcs=[];seen=[];used=set()
# Supplement source-level blocking with perceptual checks against prior nearby rounds.
for old in map(P,filter(None,os.environ.get('LEONFRAME_PRIOR_FRAME_DIRS','').split(os.pathsep))):
 if old.is_dir():
  for f0 in old.rglob('F0.png'):
   p0=f0.parent
   if all((p0/n).exists() for n in ('F1.png','F2.png')):
    seen.append(np.stack([ph(np.asarray(Image.open(p0/n).convert('RGB'))) for n in ('F0.png','F1.png','F2.png')]))
for f in sorted(P('candidates').glob('*/manifest.json')):
 d=json.loads(f.read_text());k=d['id'];srcs.append(d)
 for r in d['rows']:
  if r['status']!='await_visual':continue
  p=f.parent/r['group'];i=k+'/'+r['group']
  if i not in keep:r.update(status='visual_rejected',reason=m['reject'][k]);continue
  used.add(i)
  z=np.stack([ph(np.asarray(Image.open(p/n).convert('RGB'))) for n in ('F0.png','F1.png','F2.png')])
  if len(set(r['files'].values()))!=3 or any((z!=q).sum()/z.size<.085 for q in seen):
   r.update(status='perceptual_or_frame_duplicate',reason='cross-source or frame duplicate');continue
  seen.append(z);r.update(status='admitted',reason=keep[i])
  rows.append(dict(id=i,input_dir=str(p),source_sha256=d['original_sha256'],source_sha1=d['original_sha1'],source_url=d['source'],author=d['author'],license=d['license'],files=r['files'],frames_time=r['frames'],source_kind='real_video',changes=d['changes']))
assert used==set(keep),set(keep)-used
P('real_verified.json').write_text(json.dumps(rows,indent=2));P('screen_review.json').write_text(json.dumps(srcs,indent=2));print('admitted real frames:',len(rows))
