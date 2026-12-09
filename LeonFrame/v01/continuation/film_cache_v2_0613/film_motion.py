"""Pinned CPU FILM black-box output generation and immutable candidate cache."""
import json,hashlib,statistics,time,os,platform,importlib.metadata,zlib
from cache_repro import MODEL_FILES,hardware_signature,canonical
from film_base import tf,sha,metric,WEIGHT,REV,F,np,Image
from pathlib import Path as P
tf.config.set_visible_devices([], 'GPU')
assert os.environ.get('TF_ENABLE_ONEDNN_OPTS')=='1'
assert os.environ.get('TF_DETERMINISTIC_OPS')=='1'
tf.config.experimental.enable_op_determinism()
tf.config.threading.set_inter_op_parallelism_threads(1)
tf.config.threading.set_intra_op_parallelism_threads(3)
assert sha(P('film_cpu/film.tgz'))==WEIGHT
model=P('film_cpu/model')
assert {p.relative_to(model).as_posix() for p in model.rglob('*') if p.is_file()}==set(MODEL_FILES)
assert all(sha(model/name)==digest for name,digest in MODEL_FILES.items())
env={"schema":"leonvideo.film.cpu.cache.v2.batch","teacher_archive_sha256":WEIGHT,"model_files_sha256":MODEL_FILES,"batch_script_sha256":sha(P(__file__)),"hardware_signature":hardware_signature(),"onednn":1,"deterministic_ops":True,"interop":1,"intraop":3,"python":platform.python_version(),"png_compress":6,"zlib":zlib.ZLIB_RUNTIME_VERSION,"versions":{name:importlib.metadata.version(name) for name in ("tensorflow-cpu","keras","numpy","scipy","Pillow")}}
P('out/film_cache_version.json').write_text(json.dumps(env,indent=2))
ROOT=P('film_real');OUT=ROOT/'cache';OUT.mkdir(parents=True,exist_ok=True)
d=json.loads(P('real_verified.json').read_text())
hold={r['sha256'] for r in json.loads(P('old/holdout/sources.json').read_text())}
prior=json.loads(P('out/source_isolation.json').read_text())['sources']
assert {r['source_sha256'] for r in d}<={r['original_sha256'] for r in prior}
assert len(d)==len({r['id'] for r in d}) and d
items={}
from screen import ph
seen_ph=[]
seen_hash=set()
for r in d:
    assert r['source_sha256'] not in hold and r['license'] in ('CC0-1.0','CC-BY-4.0')
    path=P(r.pop('input_dir'))
    ims=[]
    for n in F:
        assert sha(path/n)==r['files'][n]
        ims.append(np.array(Image.open(path/n).convert('RGB')))
    assert len(set(r['files'].values()))==3
    z=np.stack([ph(im) for im in ims])
    assert not any((z!=other).sum()/z.size<.085 for other in seen_ph),r['id']
    f=tuple(r['files'][n] for n in F);assert f not in seen_hash
    seen_hash.add(f);seen_ph.append(z)
    items[r['id']]=(r,path)
start=time.perf_counter()
with tf.device('/CPU:0'): net=tf.saved_model.load('film_cpu/model')
ledger=ROOT/'ledger.jsonl'
rows=[json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else []
keys={r['key'] for r in rows}
with ledger.open('a') as f:
 fail_streak=0
 families={k.split('/')[0] for k in items}; queues=[[k for k in items if k.split('/')[0]==g] for g in sorted(families)]
 ids=[q[i] for i in range(max(map(len,queues))) for q in queues if len(q)>i]
 for rid in ids:
    r,p=items[rid]
    key=hashlib.sha256(canonical({'environment':env,'source':r['source_sha256'],'endpoints':[r['files'][F[0]],r['files'][F[2]]],'time':0.5,'format':'uint8-rgb-256x256'})).hexdigest()
    if key in keys:
        assert sha(OUT/(key+'.png'))==next(r['prediction_sha256'] for r in rows if r['key']==key)
        continue
    keys.add(key)
    a,y,b=[np.array(Image.open(p/n).convert('RGB')) for n in F]
    then=time.perf_counter()
    with tf.device('/CPU:0'):
        im=net({'x0':tf.convert_to_tensor(a[None].astype('float32')/255),'x1':tf.convert_to_tensor(b[None].astype('float32')/255),'time':tf.constant([[0.5]],tf.float32)})['image']
        assert '/device:CPU:' in im.device
        z=im.numpy()[0]
    elapsed=time.perf_counter()-then; assert z.shape==(256,256,3) and np.isfinite(z).all()
    v=(np.clip(z,0,1)*255).round().astype('uint8');dest=OUT/(key+'.png');
    with dest.open('xb') as dest_file: Image.fromarray(v).save(dest_file,format='PNG',compress_level=6)
    psnr,ssim=metric(v,y);mask=(np.abs(a.astype('int16')-b.astype('int16')).max(2)>22)
    roi=float(-10*np.log10(max(1e-12,np.square((v[mask].astype('float32')-y[mask])/255).mean()))) if mask.any() else None
    motion=.018<=mask.mean()<=.72 and max(np.abs(a.astype('int16')-y).mean(),np.abs(y.astype('int16')-b).mean())<=32
    misses=[]
    if psnr<28:misses.append('psnr_below_28')
    if ssim<.90:misses.append('ssim_below_0.90')
    if roi is None or roi<21:misses.append('motion_roi_psnr_below_21')
    if not motion:misses.append('motion_or_cut_gate')
    from cv2 import Laplacian, cvtColor, COLOR_RGB2GRAY, CV_32F
    if min(Laplacian(cvtColor(x,COLOR_RGB2GRAY),CV_32F).var() for x in (a,y,b))<10:misses.append('blur') 
    row=dict(**r,input_dir=str(p),key=key,prediction_sha256=sha(dest),inference_s=elapsed,psnr=psnr,ssim=ssim,roi=roi,motion=float(mask.mean()),motion_gate=bool(motion),reasons=misses,decision='await_visual' if not misses else 'auto_reject')
    if not misses:
        panels=Image.new('RGB',(1024,256))
        for i,n in enumerate((a,y,v,b)):panels.paste(Image.fromarray(n),(i*256,0))
        (ROOT/'review').mkdir(exist_ok=True)
        panels.save(ROOT/'review'/(rid.replace('/','_')+'.jpg'),quality=91)
    row['validation_cache_s']=time.perf_counter()-then-elapsed
    f.write(json.dumps(row)+'\n');f.flush();rows.append(row); print(rid,psnr,ssim,roi,misses,flush=True)
    fail_streak=fail_streak+1 if misses else 0
    if fail_streak>=10:
        print('Stopped current sampling after 10 automatic rejects in sequence',flush=True);break
(ROOT/'run.json').write_text(json.dumps(dict(teacher=REV,archive_sha256=WEIGHT,tf_version=tf.__version__,device='CPU',calls=len(rows),sources=len({r['source_sha256'] for r in rows}),mean_inference_s=statistics.mean(r['inference_s'] for r in rows),mean_validation_cache_s=statistics.mean(r['validation_cache_s'] for r in rows),wall_s=time.perf_counter()-start,rows=rows),indent=2))
