"""Exact 57M interpolation continuation over an audited, single-pass train manifest."""
import json,hashlib,math,os,random,resource,statistics,time,sys
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from train import LeonFrameExperimental,write_json,write_pt
from interpolate import forward,flow,rgb
from scipy.ndimage import gaussian_filter
import cv2
F=('F0.png','F1.png','F2.png')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def load(d,files):
    r=[]
    for n in F:
        assert sha(d/n)==files[n]
        a=np.array(Image.open(d/n).convert('RGB'),dtype=np.float32)/127.5-1
        assert a.shape==(256,256,3)
        r.append(torch.from_numpy(a).permute(2,0,1))
    return r
def tile(t):
    return t.unfold(1,64,64).unfold(2,64,64).permute(1,2,0,3,4).contiguous().reshape(16,3,64,64)
def untile(t):return t.reshape(4,4,3,64,64).permute(2,0,3,1,4).reshape(3,256,256)
def jpg_metric(x,y):
    x=rgb(x).astype('float32')/255;y=rgb(y).astype('float32')/255
    g=lambda z:gaussian_filter(z,(1.5,1.5,0))
    a,b=g(x),g(y)
    u,v,c=g(x*x)-a*a,g(y*y)-b*b,g(x*y)-a*b
    s=((2*a*b+.0001)*(2*c+.0009)/((a*a+b*b+.0001)*(u+v+.0009)))[5:-5,5:-5]
    return [-10*math.log10(max(1e-12,float(np.square(x-y).mean()))),float(s.mean())]
def dataset():
    hold={x['sha256'] for x in read(Path('old/holdout/sources.json'))};assert len(hold)==5
    c=read(Path('clock/manifest.json'))
    assert c['split']=='train_supervision_only' and c['teacher_outputs'] is False
    paths=[('clock/'+c['id'],dict(id=c['id'],source_sha256=c['source_sha256'],license=c['license'],status=c['status'],files=c['file_sha256'],source_url=c['source_url'],author=c['author']))]
    flip=read(Path('flip/manifest.json'));assert flip['split']=='train_supervision_only' and flip['teacher_outputs'] is False
    old=read(Path('old/train/manifest.json'));assert old['split']=='train_supervision_only' and old['teacher_outputs'] is False
    for s in flip['results']:
        for r in s['ledger']:
            if r['status']=='admitted':
                k=s['id']+'/'+r['group']
                paths.append(('flip/'+k,dict(id=k,source_sha256=s['sha256'],license=s['license'],status='admitted',files=r['files'],source_url=s['source'],author=s['author'])))
    paths.extend(('old/train/'+r['id'],r) for r in old['rows'])
    assert len(paths)==9 and len({x['source_sha256'] for _,x in paths})==5
    assert len({tuple(r['files'][f] for f in F) for _,r in paths})==len(paths)
    for _,r in paths:assert r['source_sha256'] not in hold and r['status']=='admitted' and r['license'] in ('CC0-1.0','CC-BY-4.0')
    return paths
def initialize():
    torch.set_num_threads(4);cv2.setNumThreads(1)
    random.seed(44299);np.random.seed(44299);torch.manual_seed(44299)
    m=LeonFrameExperimental().float();assert sum(p.numel() for p in m.parameters())==57_434_816
    return m
def train():
    wall=time.perf_counter();paths=dataset();data=[r for _,r in paths]
    out=Path('out');write_json(out/'dataset.json',{'rows':data,'teacher_outputs':False,'split':'train_supervision_only'})
    digest=sha(out/'dataset.json')
    x=[(r['id'],list(map(tile,load(Path(d),r['files'])))) for d,r in paths]
    base=Path('resume');j=read(base/'checkpoint.json');w=base/'weights.8.pt';q=base/'optimizer.8.pt'
    assert sha(w)==j['checkpoint_sha256']=='23d234cc32ff4547a3134a0e5aaf1f70b41b941c6ca7769c711ae551f29a726b'
    assert sha(q)==j['optimizer_sha256']=='4e5a2da8f9464a186ffaa175dc4cebeb055f2bc21d3b238afcb9e30b9c8939f0'
    m=initialize().train(); opt=torch.optim.AdamW(m.parameters())
    m.load_state_dict(torch.load(w,map_location='cpu',weights_only=True));opt.load_state_dict(torch.load(q,map_location='cpu',weights_only=True))
    count=[0];opt.register_step_post_hook(lambda *_: count.__setitem__(0,count[0]+1))
    orig={k:hashlib.sha256(v.detach().numpy().tobytes()).hexdigest() for k,v in m.state_dict().items()}
    rows=[];start=0;active=0.;state=out/'latest.json'
    if state.exists():
        z=read(state);assert z['dataset_sha256']==digest
        p=out/z['checkpoint'];assert sha(p)==z['sha256'];ck=torch.load(p,map_location='cpu',weights_only=True)
        m.load_state_dict(ck['model']);opt.load_state_dict(ck['optimizer']);torch.set_rng_state(ck['torch_rng']);random.setstate(ck['python_rng'])
        nr=ck['numpy_rng'];np.random.set_state((nr[0],np.array(nr[1],dtype='uint32'),*nr[2:]))
        rows=ck['history'];start=ck['cursor'];active=ck['active_s'];assert start==len(rows) and ck['absolute_step']==8+start
        del ck
    for i,(sid,(a,y,b)) in enumerate(x[start:],start):
        tic=time.perf_counter();loss_sum=0.;opt.zero_grad(set_to_none=True)
        for k in range(0,16,2):
            z=forward(m,a[k:k+2],b[k:k+2],.5); l=(z-y[k:k+2]).abs().mean()
            assert torch.isfinite(l);(l/8).backward();loss_sum+=float(l.detach())/8
        g=torch.nn.utils.clip_grad_norm_(m.parameters(),1.);assert torch.isfinite(g) and float(g)>0
        opt.step();assert count[0]==i+1-start
        secs=time.perf_counter()-tic;active+=secs;s=9+i
        rows.append(dict(step=s,group=sid,loss=loss_sum,grad_norm=float(g),seconds=secs,device='CPU',kd=False));print(json.dumps(rows[-1]),flush=True)
        if s in (12,16,17):
            p=out/f'LeonFrame_CPU_Supervision_Step{s}.pt';nr=np.random.get_state()
            write_pt(p,dict(model=m.state_dict(),optimizer=opt.state_dict(),torch_rng=torch.get_rng_state(),python_rng=random.getstate(),numpy_rng=(nr[0],nr[1].tolist(),*nr[2:]),cursor=i+1,absolute_step=s,history=rows,active_s=active,dataset_sha256=digest,mode='supervision_only'))
            write_json(state,dict(checkpoint=p.name,sha256=sha(p),dataset_sha256=digest,absolute_step=s,cursor=i+1))
            for prev in out.glob('LeonFrame_CPU_Supervision_Step*.pt'):
                if prev!=p:prev.unlink()
    j=read(state);ck=torch.load(out/j['checkpoint'],map_location='cpu',weights_only=True)
    n=initialize().eval();n.load_state_dict(ck['model']);nopt=torch.optim.AdamW(n.parameters());nopt.load_state_dict(ck['optimizer'])
    m.eval()
    with torch.inference_mode():assert torch.equal(forward(m,x[0][1][0][:1],x[0][1][2][:1],.5),forward(n,x[0][1][0][:1],x[0][1][2][:1],.5))
    assert len(opt.state)==len(nopt.state)==len(list(m.parameters()))
    write_json(out/'result.json',dict(history=rows,cpu_supervision_new=len(rows),cpu_kd_new=0,gpu_new=0,active_s=active,train_and_save_wall_s=time.perf_counter()-wall,mean_step_s=statistics.mean(r['seconds'] for r in rows),threads=4,micro_batch_tiles=2,accumulation=8,precision='FP32',visible_vcpu=len(os.sched_getaffinity(0)),peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,changed_tensors=sum(hashlib.sha256(v.detach().numpy().tobytes()).hexdigest()!=orig[k] for k,v in m.state_dict().items()),reloaded_identical=True,optimizer_reloaded=True,checkpoint=j))
def evaluate():
    t=time.perf_counter();out=Path('out');r=read(out/(sys.argv[2] if len(sys.argv)>2 else 'result.json'))
    j=r['checkpoint'];p=out/j['checkpoint'];assert sha(p)==j['sha256']
    pre=initialize().eval();pre.load_state_dict(torch.load(Path('resume/weights.8.pt'),map_location='cpu',weights_only=True))
    post=initialize().eval(); ck=torch.load(p,map_location='cpu',weights_only=True);post.load_state_dict(ck['model']);del ck
    hold=sorted(Path('old/holdout/eval').glob('*/*/manifest.json'));groups={}
    for h in hold:
        g=read(h);assert g['status']=='eval_only' and not g['commercial_training_eligible']
        groups.setdefault(g['source'],[]).append((g,h.parent))
    assert len(groups)==5
    rows=[]
    for g in sorted(groups):
        ordered=sorted(groups[g],key=lambda p:p[0]['frame20'][1])
        for k in (0,len(ordered)//2,len(ordered)-1):
            x,d=ordered[k]; a,y,b=load(d,x['files']);aa,bb=tile(a),tile(b)
            def pred(m):
                with torch.inference_mode():return untile(torch.cat([forward(m,aa[i:i+2],bb[i:i+2],.5) for i in range(0,16,2)]))
            rows.append(dict(source=g,window=x['id'],prior=jpg_metric(pred(pre),y),after=jpg_metric(pred(post),y),farneback=jpg_metric(flow(a,b),y),linear=jpg_metric((a+b)/2,y)))
    write_json(out/('evaluation20.json' if len(sys.argv)>2 else 'evaluation.json'),dict(rows=rows,mean={k:[statistics.mean(row[k][i] for row in rows) for i in (0,1)] for k in ('prior','after','farneback','linear')},seconds=time.perf_counter()-t,scope='matching 15 immutable holdout windows (first/middle/last by frame per source); neither checkpoint selected on this set'))
if __name__=='__main__': (train if sys.argv[1]=='train' else evaluate)()
