import collections,hashlib,json,pathlib,subprocess,time
import numpy as np
from PIL import Image,ImageDraw
import cv2
P=pathlib.Path
N=256
S=('F0.png','F1.png','F2.png')
def ph(im):
    d=cv2.dct(cv2.resize(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),(32,32),interpolation=cv2.INTER_AREA).astype('float32'))[:8,:8].flatten()[1:]
    return d>np.median(d)
def main():
    cv2.setNumThreads(1);t0=time.perf_counter()
    for s in json.loads(P('raw/sources.json').read_text()):
        start=time.perf_counter(); k=s['id']; work=P('candidates')/k;work.mkdir(parents=True,exist_ok=True)
        path=P('raw')/(k+'.webm')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==s['original_sha256']
        crop={'wind_0':(600,948,85),'wind_1':(600,30,105),'wind_2':(400,200,0),'wind_3':(400,145,0)}[k]
        s['changes']=f'fixed crop {crop}, 256x256 resized, fps=20, audio dropped'
        size,x,y=crop
        b=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(path),'-an','-vf',f'fps=20,crop={size}:{size}:{x}:{y},scale=256:256:flags=area','-frames:v','460','-pix_fmt','rgb24','-f','rawvideo','-'])
        arr=np.frombuffer(b,dtype=np.uint8).reshape(-1,N,N,3)
        stats=collections.Counter();seen=[];rows=[]
        for i in range(0,len(arr)-4,12):
            ims=arr[[i,i+2,i+4]];vals=ims.astype('int16')
            motion=float((np.abs(vals[0]-vals[2]).max(axis=2)>22).mean())
            cut=float(max(np.abs(vals[0]-vals[1]).mean(),np.abs(vals[1]-vals[2]).mean()))
            edges=[cv2.Laplacian(cv2.cvtColor(v,cv2.COLOR_RGB2GRAY),cv2.CV_32F).var() for v in ims]
            phs=np.stack([ph(v) for v in ims])
            if motion<.018:status='low_motion'
            elif motion>.72 or cut>32:status='cut_or_excess_motion'
            elif min(edges)<10:status='blur'
            elif any((phs!=p).sum()/phs.size<.085 for p in seen):status='near_duplicate'
            else:status='await_visual'
            stats[status]+=1
            row=dict(group=f'{i:04d}',frames=[i,i+2,i+4],status=status,motion=motion,cut=cut,edge_min=float(min(edges)))
            if status=='await_visual':
                seen.append(phs);d=work/row['group'];d.mkdir(exist_ok=True);hh={}
                for n,v in zip(S,ims):
                    f=d/n;Image.fromarray(v).save(f,compress_level=2);hh[n]=hashlib.sha256(f.read_bytes()).hexdigest()
                row['files']=hh
            rows.append(row)
        keep=[r for r in rows if r['status']=='await_visual']
        if keep:
            canvas=Image.new('RGB',(75+3*144,150*len(keep)),'white');draw=ImageDraw.Draw(canvas)
            for j,r in enumerate(keep):
                draw.text((3,j*150+40),r['group'],fill='black')
                for q,n in enumerate(S):canvas.paste(Image.open(work/r['group']/n).resize((144,144)),(75+q*144,j*150))
            canvas.save(work/'review.jpg')
        s.update(decoded=len(arr),candidate_count=len(rows),screen=dict(stats),screen_s=time.perf_counter()-start,rows=rows)
        (work/'manifest.json').write_text(json.dumps(s,indent=2))
        print(k,len(arr),stats,s['screen_s'],flush=True)
    print('screen_wall_s',time.perf_counter()-t0,flush=True)
if __name__=='__main__':main()
