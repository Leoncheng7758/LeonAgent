"""Original geometric motion studies; no external texture, asset or teacher used as ground truth."""
import hashlib,json,math,pathlib,time
import numpy as np
from PIL import Image,ImageDraw
P=pathlib.Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate(i):
    rng=np.random.default_rng(340211+i*701); mode=('rigid-slide','rotation','pan-with-occluder','counter-motion')[i%4]
    colors=rng.integers(28,226,(10,3)); color=lambda j:tuple(map(int,colors[j]))
    dx,dy=(26+int(rng.integers(0,19)),int(rng.integers(-23,24))); dx*=(-1)**i
    coords=rng.integers(-20,275,(18,2)); widths=rng.integers(4,22,18)
    S=2;w=256*S
    def scene(t):
        canvas=Image.new('RGB',(w,w),color(0));dr=ImageDraw.Draw(canvas)
        def box(l):return [round(S*x) for x in l]
        pan=t*dx*(.65 if mode=='pan-with-occluder' else .08)
        for k,(x,y) in enumerate(coords):
            x=x+pan; s=int(widths[k]);dr.rounded_rectangle(box((x,y,x+s*2,y+s)),radius=7,fill=color(1+k%4))
        def sprite(x,y,angle,size,j,shape):
            b=Image.new('RGBA',(S*size*2,S*size*2));d=ImageDraw.Draw(b);n=size*S
            if shape=='rotor':
                d.ellipse((n*.20,n*.20,n*1.8,n*1.8),fill=color(j)+(255,),outline=(29,35,45,255),width=3)
                for a in (0,120,240):
                    d.pieslice((n*.22,n*.22,n*1.78,n*1.78),start=a,end=a+39,fill=color(j+1)+(255,))
                d.ellipse((n*.92,n*.92,n*1.08,n*1.08),fill=(31,41,50,255))
            else:
                d.rounded_rectangle((n*.2,n*.50,n*1.8,n*1.50),radius=round(.20*n),fill=color(j)+(255,),outline=(37,43,50,255),width=3)
                for f in range(3):
                    a=.45+.37*f; d.rectangle((n*a,n*.67,n*(a+.22),n*1.32),fill=color(j+1)+(255,))
            b=b.rotate(angle,resample=Image.Resampling.BICUBIC);canvas.paste(b,(round(x*S-n),round(y*S-n)),b)
        rotor=mode=='rotation'; move=dx*(.36 if rotor else 1)
        x,y=105+(i%3)*10+t*move,111+(i%5)*8+t*dy
        ang=i*17+(t*(44 if rotor else 6))
        sprite(x,y,ang,48+(i%6)*3,5,'rotor' if rotor else 'slider')
        if mode=='counter-motion':sprite(178-t*dx*.5,170-t*dy*.65,-12-t*29,41,7,'rotor')
        if mode=='pan-with-occluder':
            dr.rounded_rectangle(box((132,42,149,225)),radius=6,fill=color(8));dr.line(box((147,50,147,210)),fill=color(9),width=2)
        return canvas.resize((256,256),Image.Resampling.LANCZOS)
    return mode,[scene(t) for t in (0.,.5,1.)]
def main():
    t=time.perf_counter();p=P('procedural');p.mkdir(exist_ok=True);rows=[];gen_hash=sha(P(__file__))
    for i in range(12):
        mode,ims=generate(i);rid=f'original_340211/{i:04d}';p1=p/rid;p1.mkdir(parents=True,exist_ok=True); f={}
        for name,im in zip(('F0.png','F1.png','F2.png'),ims):im.save(p1/name);f[name]=sha(p1/name)
        src=hashlib.sha256(json.dumps(dict(generator_sha256=gen_hash,scene=i,seed=340211+i*701,mode=mode,script='procedural_triplets.py'),sort_keys=True).encode()).hexdigest()
        rows.append(dict(id=rid,input_dir=str(p1),source_sha256=src,source_url=None,author='LeonFrame original procedural lab asset',license='project-original-synthetic',files=f,source_kind='synthetic',recipe_sha256=gen_hash,seed=340211+i*701,motion_family=mode,frames_time=[0,.5,1]))
    (p/'sources.json').write_text(json.dumps(rows,indent=2))
    print('rendered',len(rows),'elapsed',time.perf_counter()-t)
if __name__=='__main__':main()
