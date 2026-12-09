"""Revisit failed windows once at half span without easing quality or duplicating teacher groups."""
from pathlib import Path as P
import collections,json,subprocess,hashlib
import cv2,numpy as np
from PIL import Image
from screen import ph
def read(p):return json.loads(P(p).read_text())
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
old=read('film_original/run.json')
eligible=[r for r in old['rows'] if r['decision']=='auto_reject']
fam=collections.defaultdict(list)
for row in eligible:fam[row['id'].split('/')[0]].append(row)
out=[];results=[];seen=[]
for source,group in fam.items():
 f=P('raw')/(source+'.webm')
 assert all(r['source_sha256']==sha(f) for r in group)
 fx='fps=20,crop=288:288:224:148,scale=256:256:flags=area' if source=='walksignal' else r'fps=20,crop=min(iw\,ih):min(iw\,ih),scale=256:256:flags=area'
 b=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(f),'-an','-vf',fx,'-frames:v','460','-pix_fmt','rgb24','-f','rawvideo','-'])
 A=np.frombuffer(b,dtype=np.uint8).reshape(-1,256,256,3)
 for r in group:
  i=r['frames_time'][1]
  indices=[i-1,i,i+1]; ims=A[indices];aa=ims.astype('int16')
  d=P('candidates_short')/(r['id']+'_half');d.mkdir(parents=True,exist_ok=True)
  files={}
  for n,v in zip(('F0.png','F1.png','F2.png'),ims):
   dest=d/n;Image.fromarray(v).save(dest,compress_level=2);files[n]=sha(dest)
  assert files['F1.png']==r['files']['F1.png'], r['id']
  motion=(np.abs(aa[0]-aa[2]).max(2)>22).mean()
  cut=max(np.abs(aa[0]-aa[1]).mean(),np.abs(aa[1]-aa[2]).mean())
  edge=min(cv2.Laplacian(cv2.cvtColor(v,cv2.COLOR_RGB2GRAY),cv2.CV_32F).var() for v in ims)
  z=np.stack([ph(v) for v in ims])
  if motion<.018:decision='low_motion'
  elif motion>.72 or cut>32:decision='cut_or_excess_motion'
  elif edge<10:decision='blur'
  elif len(set(files.values()))<3 or any((z!=o).sum()/z.size<.085 for o in seen):decision='duplicate'
  else:decision='teacher_candidate'
  row=dict(**{k:r[k] for k in ('source_sha256','source_sha1','source_url','author','license','source_kind','changes')},id=r['id']+'_half',input_dir=str(d),files=files,frames_time=indices,parent_window_id=r['id'])
  results.append(dict(id=row['id'],decision=decision,motion=float(motion)))
  if decision=='teacher_candidate':seen.append(z);out.append(row)
P('out/retime_prefilter.json').write_text(json.dumps(results,indent=2))
P('real_verified.json').write_text(json.dumps(out,indent=2))
print(results)
