"""After 10 failed 0.2s windows, recenter to 0.1s without changing acceptance thresholds."""
import json,hashlib,subprocess,cv2,numpy as np
from PIL import Image
from pathlib import Path as P
from screen import ph
rows=json.loads(P('real_verified.json').read_text());out=[];report=[];seen=[];arr={}
for r in rows:
 k,_=r['id'].split('/')
 if k not in arr:
    b=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',f'raw/{k}.webm','-an','-vf','fps=20,crop=min(iw\\,ih):min(iw\\,ih),scale=256:256:flags=area','-frames:v','460','-pix_fmt','rgb24','-f','rawvideo','-'])
    arr[k]=np.frombuffer(b,dtype=np.uint8).reshape(-1,256,256,3)
 t=r['frames_time'][1];im=arr[k][[t-1,t,t+1]];vals=im.astype('int16');m=float((np.abs(vals[0]-vals[2]).max(axis=2)>22).mean())
 cuts=float(max(np.abs(vals[0]-vals[1]).mean(),np.abs(vals[1]-vals[2]).mean()))
 p=P('short_real')/r['id'];p.mkdir(parents=True,exist_ok=True);hh={}
 for n,i in zip(('F0.png','F1.png','F2.png'),im):
    file=p/n;Image.fromarray(i).save(file,compress_level=2);hh[n]=hashlib.sha256(file.read_bytes()).hexdigest()
 z=np.stack([ph(x) for x in im])
 reason=[]
 if not .018<=m<=.72 or cuts>32:reason.append('motion_or_cut')
 if len(set(hh.values()))!=3:reason.append('duplicate_frame')
 if any((z!=q).sum()/z.size<.085 for q in seen):reason.append('near_duplicate_group')
 report.append(dict(id=r['id'],frames=[t-1,t,t+1],motion=m,cut=cuts,reasons=reason))
 if reason:continue
 seen.append(z);out.append(dict(**{k:v for k,v in r.items() if k not in ('id','frames_time','files','input_dir')},id=r['id']+'_tight',candidate_family=r['id'],frames_time=[t-1,t,t+1],files=hh,input_dir=str(p)))
P('short_real_verified.json').write_text(json.dumps(out,indent=2));P('out/short_screen.json').write_text(json.dumps(report,indent=2))
print(len(out),len(rows))
