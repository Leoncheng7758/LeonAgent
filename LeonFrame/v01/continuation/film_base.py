"""FILM CPU diagnostics on admitted sources; outputs never enter any training data."""
import hashlib,json,os,statistics,time
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import tensorflow as tf
ROOT=Path('film_cpu');OUT=ROOT/'research_cache';F=('F0.png','F1.png','F2.png')
REV='google/film/TensorFlow2/film/1;Kaggle:1049'
WEIGHT='f1d044762913d2dba32a927c12b8b03384c04efe9bc9dd4cf6cbc13f98c3ded2'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def metric(x,y):
    x=x.astype('float32')/255;y=y.astype('float32')/255
    g=lambda z:gaussian_filter(z,(1.5,1.5,0))
    a,b=g(x),g(y)
    u,v,c=g(x*x)-a*a,g(y*y)-b*b,g(x*y)-a*b
    q=((2*a*b+.0001)*(2*c+.0009)/((a*a+b*b+.0001)*(u+v+.0009)))[5:-5,5:-5]
    return float(-10*np.log10(max(1e-12,np.square(x-y).mean()))),float(q.mean())
def main():
    assert sha(ROOT/'film.tgz')==WEIGHT
    assert not tf.config.list_physical_devices('GPU')
    tf.config.threading.set_inter_op_parallelism_threads(1)
    tf.config.threading.set_intra_op_parallelism_threads(2)
    start=time.perf_counter()
    with tf.device('/CPU:0'): net=tf.saved_model.load(str(ROOT/'model'))
    OUT.mkdir(parents=True,exist_ok=True)
    d=json.loads(Path('out/dataset_step20.json').read_text())
    assert d['split']=='train_supervision_only' and d['teacher_outputs'] is False and len(d['rows'])==12
    rows=[];checks=set()
    for r in d['rows']:
        assert r['status']=='admitted' and r['license'] in ('CC0-1.0','CC-BY-4.0')
        paths=[Path(x)/r['id'] for x in ('old/train','clock','flip','newbatch')]
        exist=[p for p in paths if p.is_dir()];assert len(exist)==1
        p=exist[0]
        for n in F:assert sha(p/n)==r['files'][n]
        key=hashlib.sha256(json.dumps([WEIGHT,r['source_sha256'],r['files'][F[0]],r['files'][F[2]],'.5','tensorflow-2.19.1','uint8-rgb-256x256'],separators=(',',':')).encode()).hexdigest()
        assert key not in checks;checks.add(key)
        a,y,b=[np.array(Image.open(p/n).convert('RGB')) for n in F]
        run=time.perf_counter()
        with tf.device('/CPU:0'):
            z=net({'x0':tf.convert_to_tensor(a[None].astype('float32')/255),'x1':tf.convert_to_tensor(b[None].astype('float32')/255),'time':tf.constant([[0.5]],tf.float32)})['image']
            assert '/device:CPU:' in z.device
            z=z.numpy()[0]
        inference=time.perf_counter()-run
        assert z.shape==(256,256,3) and np.isfinite(z).all()
        val=(np.clip(z,0,1)*255).round().astype('uint8');path=OUT/(key+'.png');Image.fromarray(val).save(path)
        psnr,ssim=metric(val,y)
        mask=np.max(np.abs(a.astype('int16')-b.astype('int16')),axis=2)>22
        roi=float(-10*np.log10(max(1e-12,np.square((val[mask].astype('float32')-y[mask])/255).mean()))) if mask.any() else None
        numeric=psnr>=28 and ssim>=.9
        motion=.018<=mask.mean()<=.72 and max(np.abs(a.astype('int16')-y).mean(),np.abs(y.astype('int16')-b).mean())<=32
        row=dict(id=r['id'],source_sha256=r['source_sha256'],source_license=r['license'],input_hashes=r['files'],cache_key=key,prediction_sha256=sha(path),seconds=inference,validation_and_cache_seconds=time.perf_counter()-run-inference,psnr=psnr,ssim=ssim,motion_gate=bool(motion),roi=roi,numeric_pass=numeric,screen_pass=bool(numeric and motion and roi is not None and roi>=21),split='research_only_no_training')
        rows.append(row);print(json.dumps(row),flush=True)
    total=dict(teacher=REV,archive_sha256=WEIGHT,device='CPU',tf_version=tf.__version__,actual_calls=len(rows),source_count=len({r['source_sha256'] for r in rows}),numeric_pass_count=sum(r['numeric_pass'] for r in rows),screen_pass_count=sum(r['screen_pass'] for r in rows),subjective_review='pending',formal_kd_admissions=0,mean_inference_s=statistics.mean(r['seconds'] for r in rows),mean_validation_and_cache_s=statistics.mean(r['validation_and_cache_seconds'] for r in rows),wall_s=time.perf_counter()-start,rows=rows)
    f=ROOT/'audit.json';tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(total,indent=2));tmp.replace(f)
if __name__=='__main__':main()
