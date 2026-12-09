"""Incremental real FP32 run, each newly admitted group once, with immutable holdout."""
import cpu_resume as c
import hashlib,os,random,resource,statistics,time
from pathlib import Path
import numpy as np
import torch
P=Path;out=P('out')
OLD_W='a7b035a03c957e92a696684336cf2e87af7235c86bd523e542febd4ceef0b4ea'
OLD_Q='4fdd1c1894d458939cbce0adb49c5ea8723098838163a14b1de87caa31488c1e'
F=('F0.png','F1.png','F2.png')
def progress():
    begin=time.perf_counter()
    prior=P('prior'); d=c.read(P('admitted/manifest.json'));history=c.read(prior/'out/continued_dataset.json')['rows']
    assert len(history)==23 and d['rows'] and d['split']=='train_supervision_only' and d['teacher_outputs'] is False
    rows=d['rows']; count=len(rows); latest=c.read(P('latest/out/continued_dataset.json'))['rows']; assert len(latest)==31; sid0={r['source_sha256'] for r in latest}
    assert not {r['source_sha256'] for r in rows}&(sid0|{r['sha256'] for r in c.read(P('old/holdout/sources.json'))})
    assert len({tuple(r['files'][f] for f in F) for r in rows+latest})==len(rows)+31
    ds=out/'continued_dataset.json';c.write_json(ds,dict(rows=history+rows,parent_dataset_sha256=c.sha(prior/'out/continued_dataset.json'),round_source_manifest_sha256=c.sha(P('admitted/manifest.json')),split='train_supervision_only',teacher_outputs=False))
    h=c.sha(ds)
    w,q=P('resume/weights.pt'),P('resume/resume.pt')
    assert c.sha(w)==OLD_W and c.sha(q)==OLD_Q
    m=c.initialize().train();opt=torch.optim.AdamW(m.parameters());m.load_state_dict(torch.load(w,map_location='cpu',weights_only=True));ck=torch.load(q,map_location='cpu',weights_only=True)
    assert ck['absolute_step']==31 and ck['cursor']==23 and ck['dataset_sha256']==c.sha(prior/'out/continued_dataset.json')
    opt.load_state_dict(ck['optimizer']);torch.set_rng_state(ck['torch_rng']);random.setstate(ck['python_rng'])
    z=ck['numpy_rng'];np.random.set_state((z[0],np.array(z[1],dtype='uint32'),*z[2:]))
    cumulative=ck['history'];del ck
    real=[0];opt.register_step_post_hook(lambda *_:real.__setitem__(0,real[0]+1))
    new=[];X=None
    for i,r in enumerate(rows,1):
        assert r['license']=='CC0-1.0' and r['status']=='admitted'
        p=(P('admitted')/r['id']).resolve();assert p.is_relative_to(P('admitted').resolve())
        a,y,b=map(c.tile,c.load(p,r['files']));X=(a[:1],b[:1]);s=time.perf_counter()
        opt.zero_grad(set_to_none=True);losssum=0.0
        for j in range(0,16,2):
            z=c.forward(m,a[j:j+2],b[j:j+2],.5);loss=(z-y[j:j+2]).abs().mean()
            assert bool(torch.isfinite(loss));(loss/8).backward();losssum+=float(loss.detach())/8
        grad=float(torch.nn.utils.clip_grad_norm_(m.parameters(),1.));assert np.isfinite(grad) and grad>0
        opt.step();assert real[0]==i
        elapsed=time.perf_counter()-s
        new.append(dict(step=31+i,group=r['id'],loss=losssum,grad_norm=grad,seconds=elapsed,device='CPU',kd=False));print(new[-1],flush=True)
    step=31+count;fn=out/f'LeonFrame_V01_CPU_Rigid_Step{step}_Weights.pt';sn=out/f'LeonFrame_V01_CPU_Rigid_Step{step}_Resume_State.pt'
    c.write_pt(fn,m.state_dict());rn=np.random.get_state()
    c.write_pt(sn,dict(optimizer=opt.state_dict(),torch_rng=torch.get_rng_state(),python_rng=random.getstate(),numpy_rng=(rn[0],rn[1].tolist(),*rn[2:]),cursor=23+count,absolute_step=step,history=cumulative+new,active_s=sum(r['seconds'] for r in cumulative+new),dataset_sha256=h,mode='supervision_only',parent_weights_sha256=OLD_W,parent_optimizer_sha256=OLD_Q))
    n=c.initialize().eval();n.load_state_dict(torch.load(fn,weights_only=True));z=torch.load(sn,weights_only=True);no=torch.optim.AdamW(n.parameters());no.load_state_dict(z['optimizer']);assert len(no.state)==len(opt.state) and z['absolute_step']==step and z['cursor']==len(cumulative+new)
    m.eval()
    with torch.inference_mode():assert torch.equal(c.forward(m,*X,.5),c.forward(n,*X,.5))
    c.write_json(out/'result.json',dict(step=step,weights_file=fn.name,weights_sha256=c.sha(fn),optimizer_rng_cursor_file=sn.name,optimizer_resume_sha256=c.sha(sn),dataset_sha256=h,new_history=new,actual_new_steps=count,supervised_groups_total=len(history)+count,supervised_sources_total=len({r['source_sha256'] for r in rows+history}),active_s=sum(r['seconds'] for r in new),mean_step_s=statistics.mean(r['seconds'] for r in new),wall_s=time.perf_counter()-begin,visible_cpus=len(os.sched_getaffinity(0)),threads=4,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,reloaded_identical=True))
def evaluate():
    start=time.perf_counter()
    base=c.read(P('prior/out/eval.json'))
    now=c.read(out/'result.json');p=out/now['weights_file'];assert c.sha(p)==now['weights_sha256']
    m=c.initialize().eval();m.load_state_dict(torch.load(p,weights_only=True))
    score=[]
    for row in base['rows']:
        path=P('old/holdout/eval')/row['source']/row['window'];meta=c.read(path/'manifest.json')
        assert meta['status']=='eval_only' and meta['commercial_training_eligible'] is False and row['window']==meta['id']
        a,y,b=c.load(path,meta['files']);aa,bb=c.tile(a),c.tile(b)
        with torch.inference_mode():
            v=c.untile(torch.cat([c.forward(m,aa[i:i+2],bb[i:i+2],.5) for i in range(0,16,2)]))
        score.append(dict(source=row['source'],window=row['window'],step31=row['after'],step39=next(v['after'] for v in c.read(P('latest/out/eval.json'))['rows'] if (v['source'],v['window'])==(row['source'],row['window'])),farneback=row['farneback'],after=c.jpg_metric(v,y)))
    c.write_json(out/'eval.json',dict(mean={k:[statistics.mean(r[k][i] for r in score) for i in (0,1)] for k in ('step31','step39','after','farneback')},rows=score,n=len(score),seconds=time.perf_counter()-start))
if __name__=='__main__':
    import sys
    (evaluate if len(sys.argv)>1 else progress)()
