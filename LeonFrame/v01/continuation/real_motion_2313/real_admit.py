"""Human review for source rights, adjacent-frame validity and distinct real motion."""
import hashlib,json
from pathlib import Path as P
import cv2,numpy as np
from PIL import Image
from screen import ph
hold={r['sha256'] for r in json.loads(P('old/holdout/sources.json').read_text())}
old=json.loads(P('previous/out/continued_dataset.json').read_text())['rows']+json.loads(P('rigid/admitted/manifest.json').read_text())['rows']+json.loads(P('supplementary/real_verified.json').read_text())
assert len(old)==34
previous={r['source_sha256'] for r in old}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dec=json.loads(P('real_review.json').read_text()); scans=[]; kept=[]; seen=[]; used=set()
for mf in sorted(P('candidates').glob('*/manifest.json')):
 d=json.loads(mf.read_text()); k=d['id']
 if d['original_sha256'] in previous|hold:
    for w in d['rows']:
       w['screen_status']=w['status'];w.update(status='already_known_source',reason='file SHA256 already registered as gear; entire source excluded')
    scans.append(d);continue
 for w in d['rows']:
    if w['status']!='await_visual':continue
    id=k+'/'+w['group'];group=mf.parent/w['group']
    if id not in dec['keep']:
        w.update(status='visual_rejected',reason=dec['reject_source'][k]);continue
    used.add(id)
    z=[]
    for fn,h in w['files'].items():assert sha(group/fn)==h;z.append(ph(np.array(Image.open(group/fn).convert('RGB'))))
    z=np.stack(z)
    if len(set(w['files'].values()))!=3 or any((z!=p).sum()/z.size<.085 for p in seen):
        w.update(status='perceptual_or_frame_duplicate',reason='cross-source pHash or repeated frame');continue
    seen.append(z);w.update(status='admitted',reason=dec['keep'][id])
    kept.append(dict(id=id,input_dir=str(group),source_sha256=d['original_sha256'],source_sha1=d['original_sha1'],source_url=d['source'],author=d['author'],license=d['license'],files=w['files'],frames_time=w['frames'],source_kind='real_video',changes=d['changes']))
 scans.append(d)
assert used==set(dec['keep']),set(dec['keep'])-used
P('real_verified.json').write_text(json.dumps(kept,indent=2))
P('screen_review.json').write_text(json.dumps(scans,indent=2))
print('true real groups',len(kept))
