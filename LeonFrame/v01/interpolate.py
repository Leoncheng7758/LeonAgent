"""57M endpoint-conditioned CPU V0.1 pilot, with frozen disjoint comparisons."""
import argparse,hashlib,json,math,time
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
import torch
from torch.nn import functional as F
from train import LeonFrameExperimental,RES,sha,write_json,write_pt

def setup():torch.manual_seed(68183);torch.set_num_threads(4)
def read(p):
    return torch.from_numpy(np.array(ImageOps.pad(Image.open(p).convert('RGB'),(RES,RES),method=Image.Resampling.LANCZOS,color=(64,64,64)),dtype=np.float32)/127.5-1).permute(2,0,1)
def rgb(x):return np.clip((x.detach().cpu().permute(1,2,0).numpy()+1)*127.5,0,255).round().astype('uint8')
def forward(model,a,b,t):
    mid=a*(1-t)+b*t
    x=torch.stack((a,mid,b),1);n=a.shape[0]
    words=torch.tensor([[ord(c) for c in 'interpolate']],device=a.device).expand(n,-1)
    sigma=torch.full((n,),t,device=a.device)
    return (mid+.20*torch.tanh(model(x,words,sigma)[:,1])*4*t*(1-t)).clamp(-1,1)
def triplet(manifest):
    m=json.loads(manifest.read_text()); p=manifest.parent
    if 'extraction' in m:
        assert m['status']=='accepted' and m['split']=='train' and m['source']['own_work_license_verified']
        paths=[(p/f['file'],f['sha256']) for f in m['extraction']['frames']]
    else:
        assert m['status']=='admitted' and m['license']=='CC0-1.0'
        paths=[(p/(r+'.png'),m['frames'][r]) for r in ('first','middle','last')]
    assert all(sha(f)==h for f,h in paths)
    return [read(f).unsqueeze(0) for f,_ in paths]
def restore(model,out):
    j=json.loads((out/'interpolation.json').read_text())
    path=out/j['weights'];assert sha(path)==j['weights_sha256']
    model.load_state_dict(torch.load(path,map_location='cpu',weights_only=True));return j
def learn(manifest,warm,out,steps):
    setup();model=LeonFrameExperimental();opt=torch.optim.AdamW(model.parameters(),lr=2e-5);out.mkdir(parents=True,exist_ok=True)
    paths=triplet(manifest);a,m,b=paths
    base_hash=sha(warm) if warm else None;data_id=sha(manifest);start=0;losses=[]; t0=time.perf_counter()
    if (out/'interpolation.json').is_file():
        d=restore(model,out); assert d['data_sha256']==data_id and d['warm_sha256']==base_hash
        q=out/d['optimizer'];assert sha(q)==d['optimizer_sha256'];opt.load_state_dict(torch.load(q,map_location='cpu',weights_only=True));start=d['step'];losses=d['loss']
    elif warm:model.load_state_dict(torch.load(warm,map_location='cpu',weights_only=True))
    assert steps>start
    for s in range(start+1,steps+1):
        opt.zero_grad(set_to_none=True);z=forward(model,a,b,.5)
        loss=(z-m).abs().mean()+.35*((z-a)-(m-a)).abs().mean()
        assert bool(torch.isfinite(loss));loss.backward();assert bool(torch.isfinite(torch.nn.utils.clip_grad_norm_(model.parameters(),1.)));opt.step()
        losses.append([s,float(loss.detach())]);print('LF57_INTERP_CPU_STEP',s,losses[-1][1],flush=True)
        if s%4==0 or s==steps:
            w=out/f'interpolator.weights.{s}.pt';q=out/f'interpolator.optimizer.{s}.pt'
            write_pt(w,model.state_dict());write_pt(q,opt.state_dict())
            write_json(out/'interpolation.json',dict(step=s,loss=losses,device='CPU',actual_parameters=sum(p.numel() for p in model.parameters()),data_sha256=data_id,warm_sha256=base_hash,weights=w.name,weights_sha256=sha(w),optimizer=q.name,optimizer_sha256=sha(q),batch=1,resolution=RES,elapsed_segment_s=time.perf_counter()-t0))
    model2=LeonFrameExperimental();restore(model2,out);model.eval();model2.eval()
    with torch.inference_mode():assert torch.equal(forward(model,a,b,.5),forward(model2,a,b,.5))
def flow(a,b):
    import cv2
    aa,bb=rgb(a),rgb(b); x=cv2.cvtColor(aa,cv2.COLOR_RGB2GRAY);y=cv2.cvtColor(bb,cv2.COLOR_RGB2GRAY)
    f=cv2.calcOpticalFlowFarneback(x,y,None,.5,3,15,3,5,1.2,0);g=cv2.calcOpticalFlowFarneback(y,x,None,.5,3,15,3,5,1.2,0)
    X,Y=np.meshgrid(np.arange(x.shape[1],dtype=np.float32),np.arange(x.shape[0],dtype=np.float32));coord=np.stack((X,Y),axis=-1)
    q=cv2.remap(aa,coord-.5*f,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype('float32')
    r=cv2.remap(bb,coord-.5*g,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype('float32')
    return torch.from_numpy((q+r)/255-1).permute(2,0,1)
def check(manifest,out,report):
    from PIL import ImageDraw
    setup();model=LeonFrameExperimental();j=restore(model,out);model.eval()
    assert sha(manifest)!=j['data_sha256'] and json.loads(manifest.read_text())['split']=='validation'
    a,m,b=[z[0] for z in triplet(manifest)]
    import time
    t0=time.perf_counter()
    with torch.inference_mode(): pred=forward(model,a.unsqueeze(0),b.unsqueeze(0),.5)[0]
    elapsed=time.perf_counter()-t0
    targets={'linear_blend':(a+b)/2,'farneback_bidirectional':flow(a,b),'leonframe57m':pred}
    def metric(z):
        mse=float(((z-m)/2).square().mean());mae=float(((z-m)/2).abs().mean())
        return dict(mae_01=mae,psnr_db=-10*math.log10(max(1e-12,mse)))
    canvas=Image.new('RGB',(6*RES,RES+20),'white');d=ImageDraw.Draw(canvas)
    for i,(label,img) in enumerate(zip(['first','actual mid','last','blend','optical flow','LeonFrame'],[a,m,b,*targets.values()])):
        canvas.paste(Image.fromarray(rgb(img)),(i*RES,0));d.text((i*RES+3,RES+2),label,fill='black')
    report.mkdir(parents=True,exist_ok=True);canvas.save(report/'midframe_comparison.png')
    # Playback proof: endpoints + predicted middle are original role order (not a full-FPS output).
    imgs=[Image.fromarray(rgb(z)) for z in (a,pred,b)]
    imgs[0].save(report/'interpolation_midframe_demo.gif',save_all=True,append_images=imgs[1:],duration=[450,450,450],loop=0)
    write_json(report/'comparison.json',dict(hashes=dict(train=j['data_sha256'],holdout=sha(manifest),weights=j['weights_sha256']),step=j['step'],device='CPU',n_source_videos=1,n_triplets=1,cpu_inference_seconds=elapsed,comparison={k:metric(v) for k,v in targets.items()}))
def infer(weights,a,b,out,fraction):
    setup();assert 0<fraction<1
    model=LeonFrameExperimental();model.load_state_dict(torch.load(weights,map_location='cpu',weights_only=True));model.eval()
    with torch.inference_mode():z=forward(model,read(a).unsqueeze(0),read(b).unsqueeze(0),fraction)[0]
    Image.fromarray(rgb(z)).save(out)
if __name__=='__main__':
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='mode',required=True)
    tr=s.add_parser('train');tr.add_argument('manifest',type=Path);tr.add_argument('out',type=Path);tr.add_argument('--warm',type=Path);tr.add_argument('--steps',type=int,required=True)
    ev=s.add_parser('eval');ev.add_argument('manifest',type=Path);ev.add_argument('out',type=Path);ev.add_argument('report',type=Path)
    pr=s.add_parser('infer');pr.add_argument('weights',type=Path);pr.add_argument('first',type=Path);pr.add_argument('last',type=Path);pr.add_argument('out',type=Path);pr.add_argument('--fraction',type=float,default=.5)
    a=p.parse_args()
    if a.mode=='train':learn(a.manifest,a.warm,a.out,a.steps)
    if a.mode=='eval':check(a.manifest,a.out,a.report)
    if a.mode=='infer':infer(a.weights,a.first,a.last,a.out,a.fraction)
