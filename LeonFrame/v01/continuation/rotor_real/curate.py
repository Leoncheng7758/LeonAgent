import json,collections,hashlib, numpy as np
from PIL import Image
from screen import ph
from pathlib import Path as P
keep={'wind_0':['0000','0024','0096'],'wind_1':['0000','0024','0048'],'wind_2':['0000','0012','0072'],'wind_3':['0000','0012','0024']}
prior=[]
for f in ['prior/film_admitted/manifest_step36.json','previous/out/continued_dataset.json','last/real_verified.json','old/holdout/sources.json']:
 d=json.loads(P(f).read_text());prior+=d if isinstance(d,list) else d['rows']
ban={k.get('source_sha256',k.get('sha256')) for k in prior}
sources=[];rows=[];known=[]
for k,ids in keep.items():
 mf=P('candidates',k,'manifest.json'); d=json.loads(mf.read_text()); assert d['original_sha256'] not in ban
 for r in d['rows']:
  if r['status']!='await_visual':continue
  n=r['group']; x=mf.parent/n
  if n not in ids:r.update(status='visual_rejected',reason='repeated orientation / scene content; retain distinct rotor phases only');continue
  z=np.stack([ph(np.asarray(Image.open(x/f).convert('RGB'))) for f in ('F0.png','F1.png','F2.png')])
  if any((z!=p).sum()/z.size<.085 for p in known) or len(set(r['files'].values()))!=3:
    r.update(status='duplicate_across_sources_or_frames',reason='pHash or exact RGB collision');continue
  known.append(z); r.update(status='admitted',reason='visible uninterrupted rotating rotor, distinct orientation, no people or third-party identifiers')
  rows.append(dict(id=k+'/'+n,input_dir=str(x),source_sha256=d['original_sha256'],source_sha1=d['original_sha1'],source_url=d['source'],author=d['author'],license=d['license'],files=r['files'],frames_time=r['frames'],source_kind='real_video',changes=d['changes']))
 sources.append(d)
P('real_verified.json').write_text(json.dumps(rows,indent=2));P('screen_review.json').write_text(json.dumps(sources,indent=2));print('real groups',len(rows))
