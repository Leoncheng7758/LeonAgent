"""Matched, resumable CPU A/B: true RGB target vs true target + admitted FILM RGB target."""
import cpu_resume as c
from pathlib import Path as P
import sys,random,resource,time,statistics,os
import numpy as np
from PIL import Image
import torch
W='a7b035a03c957e92a696684336cf2e87af7235c86bd523e542febd4ceef0b4ea'
Q='4fdd1c1894d458939cbce0adb49c5ea8723098838163a14b1de87caa31488c1e'
def main():
    mode=sys.argv[1];assert mode=='supervision'
    out=P('out')/'standalone_real_supervision';out.mkdir(exist_ok=True)
    mf=P('standalone_manifest.json');data=c.read(mf)
    p=P('prior/out')/(mode+'_new'); prior=c.read(p/'result.json'); assert prior['absolute_step']==47 and prior['actual_new_steps']==6
    assert data['split']=='real_supervision_only_detour' and not data['commercial_release_cleared']
    w=P('parents')/mode/'weights.pt';q=P('parents')/mode/'state.pt';assert c.sha(w)==prior['sha256']['weights'] and c.sha(q)==prior['sha256']['optimizer_rng_cursor']
    init=time.perf_counter()
    m=c.initialize().train(); assert sum(p.numel() for p in m.parameters())==57434816
    m.load_state_dict(torch.load(w,map_location='cpu',weights_only=True))
    state=torch.load(q,map_location='cpu',weights_only=True)
    assert state['absolute_step']==47 and state['cursor']==16 and state['dataset_sha256']==data['prior_admission_manifest_sha256']
    optimizer=torch.optim.AdamW(m.parameters());optimizer.load_state_dict(state['optimizer'])
    torch.set_rng_state(state['torch_rng']);random.setstate(state['python_rng']);v=state['numpy_rng'];np.random.set_state((v[0],np.array(v[1],dtype='uint32'),*v[2:]))
    history=state['history'];assert [x['group'] for x in history]==[x['id'] for x in data['parents']];del state
    actual=[0];optimizer.register_step_post_hook(lambda *_:actual.__setitem__(0,actual[0]+1))
    new=[]
    for i,r in enumerate(data['rows'],1):
        assert r['source_kind']=='real_video' and r['license'] in ('CC0-1.0','CC-BY-4.0')
        p=P(r['input_dir']); a,y,b=[c.tile(v) for v in c.load(p,r['files'])]
        t=None
        if mode=='film_kd':
            tp=p/r['teacher_output_file']; assert c.sha(tp)==r['teacher_audit']['prediction_sha256']
            t=c.tile(torch.from_numpy(np.array(Image.open(tp).convert('RGB'),dtype=np.float32)/127.5-1).permute(2,0,1))
        st=time.perf_counter();g=0.;sg=0.;kg=0.;other=0.
        optimizer.zero_grad(set_to_none=True)
        for j in range(0,16,2):
            z=c.forward(m,a[j:j+2],b[j:j+2],.5); sup=(z-y[j:j+2]).abs().mean();sg+=float(sup.detach())/8
            if t is not None:
                kd=(z-t[j:j+2]).abs().mean()
                term=.375*kd/8
                tg=torch.autograd.grad(term,z,retain_graph=True)[0];other+=float(tg.norm())
                kg+=float(kd.detach())/8;val=.625*sup/8+term
            else: val=sup/8
            assert bool(torch.isfinite(val));val.backward();g+=float(val.detach())
        grad=float(torch.nn.utils.clip_grad_norm_(m.parameters(),1));assert np.isfinite(grad) and grad>0
        assert t is None or other>0
        optimizer.step();assert actual[0]==i
        row=dict(absolute_step=47+i,group=r['id'],true_frame_l1=sg,teacher_l1=kg if t is not None else None,weighted_loss=g,teacher_output_gradient_norm_sum=other if t is not None else None,parameter_grad_norm=grad,seconds=time.perf_counter()-st,device='CPU',teacher_output_used=t is not None)
        new.append(row);print(row,flush=True)
    sw=out/f'LeonFrame_V01_standalone_supervision_Step{47+len(new)}_Weights.pt';sq=out/f'LeonFrame_V01_standalone_supervision_Step{47+len(new)}_Resume.pt'
    c.write_pt(sw,m.state_dict());rn=np.random.get_state()
    c.write_pt(sq,dict(optimizer=optimizer.state_dict(),torch_rng=torch.get_rng_state(),python_rng=random.getstate(),numpy_rng=(rn[0],rn[1].tolist(),*rn[2:]),absolute_step=47+len(new),cursor=len(new)+16,dataset_sha256=c.sha(mf),history=history+new,branch=mode,parent_weights_sha256=c.sha(w),parent_optimizer_sha256=c.sha(q),commercial_release_cleared=False))
    n=c.initialize().eval();n.load_state_dict(torch.load(sw,weights_only=True));zz=torch.load(sq,weights_only=True);o=torch.optim.AdamW(n.parameters());o.load_state_dict(zz['optimizer']);assert len(o.state)==len(optimizer.state)
    m.eval()
    with torch.inference_mode():assert torch.equal(c.forward(m,a[:1],b[:1],.5),c.forward(n,a[:1],b[:1],.5))
    hashes={'weights':c.sha(sw),'optimizer_rng_cursor':c.sha(sq)};assert hashes['weights']!=c.sha(w)
    c.write_json(out/'result.json',dict(mode=mode,parent_step=47,parent_weights_sha256=c.sha(w),parent_optimizer_sha256=c.sha(q),absolute_step=47+actual[0],actual_new_steps=actual[0],weights=sw.name,resume=sq.name,sha256=hashes,runs=new,reload_identical=True,wall_s=time.perf_counter()-init,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024))
if __name__=='__main__':main()
