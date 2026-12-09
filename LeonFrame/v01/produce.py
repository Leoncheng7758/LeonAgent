"""CPU-only pilot. Proposals are not admitted absent review. SQLite audit/queue."""
import argparse, hashlib, io, json, sqlite3, subprocess, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import laplace
SIZE=96
VERSION='lf-scale-pilot-v1'
def digest(b):return hashlib.sha256(b).hexdigest()
def blob(f):
    s=io.BytesIO();Image.fromarray(f).save(s,format='PNG');return s.getvalue()
def read(path):
    cmd=['ffmpeg','-v','error','-threads','2','-i',str(path),'-t','180','-an','-filter_threads','1','-vf','fps=12,scale=96:96:force_original_aspect_ratio=decrease,pad=96:96:(ow-iw)/2:(oh-ih)/2','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    b=subprocess.check_output(cmd,timeout=150);return np.frombuffer(b,np.uint8).reshape(-1,SIZE,SIZE,3)
def synthetic(seed):
    r=np.random.default_rng(seed); style=seed%5
    x,y=r.integers(34,63,2); w,h=r.integers(12,22,2)
    fg=tuple(map(int,r.integers(42,237,3))); bg=tuple(map(int,r.integers(4,42,3)))
    obj=Image.new('RGBA',(64,64));d=ImageDraw.Draw(obj)
    d.rectangle((32-w,32-h,32+w,32+h),fill=fg,outline='white',width=2)
    d.ellipse((28,23,38,33),fill='white')
    frames=[]
    for i in range(17):
        t=i/16; p=obj
        if style==1:p=p.rotate(100*t-50,resample=Image.Resampling.BICUBIC)
        if style==2:
            z=round(64*(.66+.50*t));p=p.resize((z,z),Image.Resampling.BICUBIC)
        cx=x+round(26*(t-.5)) if style in (0,3) else x
        cx+=round(20*(.5-t)) if style==4 else 0
        im=Image.new('RGB',(SIZE,SIZE),bg); d=ImageDraw.Draw(im)
        for k in range(7,96,17): d.line((k+round(20*(.5-t)) if style==4 else k,0,k+round(20*(.5-t)) if style==4 else k,96),fill=(55,50,49))
        im.paste(p,(cx-p.width//2,y-p.height//2),p)
        if style==3:d.rectangle((44,8,53,88),fill=(86,80,74))
        frames.append(np.asarray(im))
    return np.stack(frames),['translation','rotation','zoom','occlusion','camera_pan'][style]
def inspect(f):
    g=f.astype(np.float32).mean(axis=-1);dif=np.abs(np.diff(g,axis=0))
    endpoint=float(np.max([np.mean(np.abs(g[j]-g[0])>12) for j in (len(g)//2,len(g)-1)]))
    adj=dif.mean(axis=(1,2)); sharp=float(np.median([laplace(x).var() for x in g]))
    move=float(np.max(adj)); flat=float(np.mean(g.std(axis=(1,2))<9))
    reason='motion_too_small' if endpoint < .028 or move < .6 else 'temporal_jump' if move>15 else 'low_detail_or_blank' if flat>.15 or sharp<22 else 'requires_visual_or_calibrated_QA'
    a=f[[0,len(f)//2,-1]]
    return reason,dict(motion_area=endpoint,peak_step=move,sharpness=sharp),a
def group_split(s):return 'validation' if int(digest(s.encode())[:8],16)%10==0 else 'train'
def atomic(path,b):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_bytes(b);tmp.replace(path)
def run(root,manifest,synth_n):
    t=time.perf_counter();root.mkdir(parents=True,exist_ok=True);(root/'proposals').mkdir(exist_ok=True)
    db=sqlite3.connect(root/'production.sqlite3')
    db.executescript('PRAGMA journal_mode=WAL; CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, kind TEXT, state TEXT, tries INT, note TEXT); CREATE TABLE IF NOT EXISTS samples(id TEXT PRIMARY KEY, job TEXT, kind TEXT, split TEXT, status TEXT, reason TEXT, fingerprint TEXT, meta TEXT); CREATE UNIQUE INDEX IF NOT EXISTS admitted_fingerprint ON samples(fingerprint) WHERE status="admitted";')
    submitted=json.loads(manifest.read_text()); mh=digest(manifest.read_bytes())
    jobs=[(s['group'],'real',s) for s in submitted]+[(f'synthetic:{i}','synthetic',i) for i in range(synth_n)]
    for name,kind,item in jobs:
        key=digest((VERSION+':'+name+':'+(json.dumps(item,sort_keys=True) if kind=='real' else str(item))).encode())
        db.execute("INSERT OR IGNORE INTO jobs VALUES(?,?,'pending',0,'')",(key,kind))
        state,tries=db.execute('SELECT state,tries FROM jobs WHERE id=?',(key,)).fetchone()
        if state in ('complete','blocked') or tries>=3:continue
        db.execute("UPDATE jobs SET state='running',tries=tries+1 WHERE id=?",(key,));db.commit()
        try:
            if kind=='real':
                if item['rights']!='vetted' or item['license'] not in ('CC0-1.0','CC-BY-4.0') or not item.get('source_url') or not item.get('credit'):
                    db.execute("UPDATE jobs SET state='blocked',note='rights_not_verified' WHERE id=?",(key,));db.commit();continue
                source=manifest.parent/item['file'];source_hash=digest(source.read_bytes());f=read(source)
                windows=[(i,i+n) for i in range(0,max(0,len(f)-8),6) for n in (9,13,17) if i+n<=len(f)]
            else:f,style=synthetic(item);windows=[(0,len(f))];source_hash=None
            for lo,hi in windows:
                reason,metrics,triplet=inspect(f[lo:hi]);sid=digest(f'{key}:{lo}:{hi}'.encode())
                fp=digest(triplet.tobytes()); status='pending_review' if reason.startswith('requires_') else 'rejected'
                # Exact digest dedup is a lower bound. Don't auto-admit on these checks.
                if status=='pending_review':
                    another=db.execute("SELECT id FROM samples WHERE fingerprint=? AND status IN ('pending_review','admitted') AND id!=?",(fp,sid)).fetchone()
                    if another:status='duplicate';reason='exact_triplet'
                meta=dict(id=sid,source_group=name,source_hash=source_hash,frame_indices=[lo,(lo+hi)//2,hi-1],resampled_fps=(12 if kind=='real' else None),triplet_sha256=fp,dataset_version=VERSION,split=group_split(name),metrics=metrics)
                if kind=='real':meta.update(source_url=item['source_url'],license=item['license'],credit=item['credit'])
                else:meta.update(seed=item,motion=style)
                if status=='pending_review' and (kind=='real' or item<30):
                    p=root/'proposals'/sid;p.mkdir(exist_ok=True)
                    for role,f0 in zip(('first','middle','last'),triplet):atomic(p/(role+'.png'),blob(f0))
                db.execute("INSERT OR IGNORE INTO samples VALUES(?,?,?,?,?,?,?,?)",(sid,key,kind,meta['split'],status,reason,fp,json.dumps(meta,ensure_ascii=False)))
            db.execute("UPDATE jobs SET state='complete' WHERE id=?",(key,));db.commit()
        except (OSError,ValueError,subprocess.SubprocessError) as e:
            db.rollback();db.execute("UPDATE jobs SET state='retry',note=? WHERE id=?",(repr(e),key));db.commit()
    result=dict(version=VERSION,source_manifest_sha256=mh,seconds=round(time.perf_counter()-t,3),counts=db.execute('SELECT kind,status,reason,count(*) FROM samples GROUP BY 1,2,3').fetchall(),jobs=db.execute('SELECT kind,state,note,count(*) FROM jobs GROUP BY 1,2,3').fetchall(),real_provenance='file level',exact_dedup_only=True)
    atomic(root/('run_'+str(time.time_ns())+'.json'),json.dumps(result,indent=2).encode());print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('manifest',type=Path);p.add_argument('--synthetic',type=int,default=100);a=p.parse_args();run(a.root,a.manifest,a.synthetic)
