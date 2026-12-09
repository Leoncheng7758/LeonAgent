"""Append each newly admitted supervision group once to the verified CPU lineage."""
import cpu_resume as c
import os,random,statistics,time
from pathlib import Path
import numpy as np
import torch

def main():
    out=Path('out');root=Path('newbatch');start=time.perf_counter()
    base=c.read(out/'result.json')['checkpoint']; assert base['absolute_step']==17
    prior=out/base['checkpoint'];assert c.sha(prior)==base['sha256']
    manifest=root/'manifest.json';d=c.read(manifest)
    assert d['teacher_outputs'] is False and d['split']=='train_supervision_only'
    h={r['sha256'] for r in c.read(Path('old/holdout/sources.json'))}
    existing=c.read(out/'dataset.json')['rows'];rows=d['rows'];nold=len(existing)
    assert len(rows)==3 and len({r['source_sha256'] for r in rows})==2
    assert not {r['source_sha256'] for r in rows}&(h|{r['source_sha256'] for r in existing})
    assert len({tuple(r['files'][f] for f in c.F) for r in rows+existing})==len(rows+existing)
    full=out/'dataset_step20.json'
    c.write_json(full,dict(rows=existing+rows,split='train_supervision_only',teacher_outputs=False,parent_dataset_sha256=base['dataset_sha256'],new_manifest_sha256=c.sha(manifest)))
    dh=c.sha(full);m=c.initialize().train();opt=torch.optim.AdamW(m.parameters())
    ck=torch.load(prior,map_location='cpu',weights_only=True)
    assert ck['cursor']==nold and ck['mode']=='supervision_only' and ck['dataset_sha256']==base['dataset_sha256']
    m.load_state_dict(ck['model']);opt.load_state_dict(ck['optimizer'])
    torch.set_rng_state(ck['torch_rng']);random.setstate(ck['python_rng']);r=ck['numpy_rng'];np.random.set_state((r[0],np.array(r[1],dtype='uint32'),*r[2:]))
    history=ck['history'];active=ck['active_s'];del ck
    calls=[0];opt.register_step_post_hook(lambda *_:calls.__setitem__(0,calls[0]+1))
    for i,r in enumerate(rows):
        assert r['license']=='CC0-1.0' and r['status']=='admitted'
        p=(root/r['id']).resolve();assert p.is_relative_to(root.resolve()); a,y,b=map(c.tile,c.load(p,r['files']))
        before=time.perf_counter();total=0.;opt.zero_grad(set_to_none=True)
        for k in range(0,16,2):
            pred=c.forward(m,a[k:k+2],b[k:k+2],.5);loss=(pred-y[k:k+2]).abs().mean()
            assert torch.isfinite(loss);(loss/8).backward();total+=float(loss.detach())/8
        grad=float(torch.nn.utils.clip_grad_norm_(m.parameters(),1.));assert np.isfinite(grad) and grad>0
        opt.step();assert calls[0]==i+1
        elapsed=time.perf_counter()-before;active+=elapsed
        history.append(dict(step=18+i,group=r['id'],loss=total,grad_norm=grad,seconds=elapsed,device='CPU',kd=False))
        print(history[-1],flush=True)
    fn=out/'LeonFrame_CPU_Supervision_Step20.pt';r=np.random.get_state()
    c.write_pt(fn,dict(model=m.state_dict(),optimizer=opt.state_dict(),torch_rng=torch.get_rng_state(),python_rng=random.getstate(),numpy_rng=(r[0],r[1].tolist(),*r[2:]),cursor=12,absolute_step=20,history=history,active_s=active,dataset_sha256=dh,mode='supervision_only',parent_checkpoint_sha256=base['sha256']))
    jd=dict(checkpoint=fn.name,sha256=c.sha(fn),dataset_sha256=dh,absolute_step=20,cursor=12)
    n=c.initialize().eval();ver=torch.load(fn,map_location='cpu',weights_only=True)
    n.load_state_dict(ver['model'],strict=True);no=torch.optim.AdamW(n.parameters());no.load_state_dict(ver['optimizer'])
    assert len(no.state)==len(opt.state)==len(list(m.parameters()))
    m.eval()
    with torch.inference_mode():assert torch.equal(c.forward(m,a[:1],b[:1],.5),c.forward(n,a[:1],b[:1],.5))
    c.write_json(out/'result20.json',dict(history=history,checkpoint=jd,supervision_new=12,kd_new=0,gpu_new=0,phase2_active_s=sum(r['seconds'] for r in history[-3:]),active_s=active,phase2_train_save_verify_s=time.perf_counter()-start,mean_step_s=statistics.mean(r['seconds'] for r in history),threads=4,micro_batch=2,visible_vcpu=len(os.sched_getaffinity(0)),peak_rss_mib=c.resource.getrusage(c.resource.RUSAGE_SELF).ru_maxrss/1024,fp32=True,reloaded_identical=True,optimizer_reloaded=True))
if __name__=='__main__':main()
