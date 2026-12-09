"""Opt-in real CPU or free-GPU smoke run with actual admitted video frames; not formal quality proof."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
import torch
from torch import nn

WIDTH,DEPTH,RES,PATCH=512,18,64,8
SEED=328511
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

class LeonFrameExperimental(nn.Module):
    def __init__(self):
        super().__init__()
        self.input=nn.Conv2d(3,WIDTH,PATCH,PATCH)
        self.pos=nn.Parameter(torch.empty(1,3*(RES//PATCH)**2,WIDTH))
        nn.init.normal_(self.pos,std=.02)
        self.text=nn.Embedding(257,WIDTH)
        self.time=nn.Sequential(nn.Linear(1,WIDTH),nn.SiLU(),nn.Linear(WIDTH,WIDTH))
        self.blocks=nn.ModuleList([nn.TransformerEncoderLayer(WIDTH,8,WIDTH*4,dropout=0,activation='gelu',batch_first=True,norm_first=True) for _ in range(DEPTH)])
        self.output=nn.Sequential(nn.LayerNorm(WIDTH),nn.Linear(WIDTH,3*PATCH*PATCH))
    def forward(self,noisy,words,noise):
        batch=noisy.shape[0]; h=RES//PATCH
        x=self.input(noisy.reshape(-1,3,RES,RES)).flatten(2).transpose(1,2).reshape(batch,3*h*h,WIDTH)
        x=x+self.pos+self.text(words).mean(1,keepdim=True)+self.time(noise[:,None]).unsqueeze(1)
        for block in self.blocks:x=block(x)
        x=self.output(x).reshape(batch,3,h,h,3,PATCH,PATCH)
        return x.permute(0,1,4,2,5,3,6).reshape(batch,3,3,RES,RES)

def write_json(p,d):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2));tmp.replace(p)
def write_pt(p,x):
    tmp=p.with_suffix('.tmp');torch.save(x,tmp);tmp.replace(p)

def smoke(manifest, out, steps, approved, device):
    if device=='cuda' and (not approved or not torch.cuda.is_available() or torch.cuda.device_count()!=1 or 'Tesla T4' not in torch.cuda.get_device_name()):
        raise SystemExit('BLOCKED: previously confirmed zero-cost Colab T4 required. paid fallback disabled.')
    m=json.loads(manifest.read_text());root=manifest.parent
    if m['status']!='accepted' or not m['source']['own_work_license_verified'] or m['source']['license'] not in ('CC0-1.0','CC-BY-4.0') or m['split']!='train' or sha(root/m['clip_file'])!=m['clip_sha256']:
        raise SystemExit('BLOCKED: required source or approval failed.')
    roles=m['extraction']['frames']
    if [f['role'] for f in roles]!=['first','middle','last'] or any(sha(root/f['file'])!=f['sha256'] for f in roles):
        raise SystemExit('BLOCKED: invalid frame ordering or digest.')
    d=torch.device(device);torch.set_num_threads(4);torch.manual_seed(SEED)
    net=LeonFrameExperimental().to(d); params=sum(p.numel() for p in net.parameters())
    assert 50_000_000<=params<=100_000_000
    opt=torch.optim.AdamW(net.parameters(),lr=1e-4,fused=device=='cuda')
    imgs=[]
    for f in roles:
        im=Image.open(root/f['file']).convert('RGB');imgs.append(np.array(ImageOps.pad(im,(RES,RES),method=Image.Resampling.LANCZOS,color=(124,124,124)),dtype=np.float32)/127.5-1)
    x=torch.tensor(np.stack(imgs),device=d).permute(0,3,1,2).unsqueeze(0)
    tok=torch.tensor([list(m['prompt'].encode('utf-8'))[:160]],device=d)
    out.mkdir(parents=True,exist_ok=True); journal=out/'checkpoint.json'
    first=0; history=[]; man_hash=sha(manifest)
    if journal.exists():
        j=json.loads(journal.read_text()); assert j['manifest_sha256']==man_hash and j['seed']==SEED and j['device']==device and steps>j['step']
        p=out/j['weights'];q=out/j['optimizer']
        assert sha(p)==j['weights_sha256'] and sha(q)==j['optimizer_sha256']
        net.load_state_dict(torch.load(p,map_location='cpu',weights_only=True))
        opt.load_state_dict(torch.load(q,map_location='cpu',weights_only=True));first=j['step'];history=j['loss']
    for step in range(first+1,steps+1):
        g=torch.Generator(device=d).manual_seed(SEED+step);sigma=torch.empty((1,),device=d).uniform_(.18,1.0,generator=g)
        noise=torch.randn(x.shape,device=d,generator=g);z=x*(1-sigma[:,None,None,None,None])+noise*sigma[:,None,None,None,None]
        opt.zero_grad(set_to_none=True);pred=net(z,tok,sigma)
        loss=(pred-x).abs().mean()+.2*((pred[:,2]-pred[:,0])-(x[:,2]-x[:,0])).abs().mean()
        assert torch.isfinite(loss),step
        loss.backward(); grad=nn.utils.clip_grad_norm_(net.parameters(),1.0);assert torch.isfinite(grad),step;opt.step()
        l=float(loss.detach().cpu());history.append([step,l]);print('LF57_STEP',device,step,l,flush=True)
        if step%8==0 or step==steps:
            p=out/f'weights.{step}.pt';q=out/f'optimizer.{step}.pt';write_pt(p,net.state_dict());write_pt(q,opt.state_dict())
            write_json(journal,dict(device=device,step=step,loss=history,seed=SEED,manifest_sha256=man_hash,weights=p.name,optimizer=q.name,weights_sha256=sha(p),optimizer_sha256=sha(q)))
    fresh=LeonFrameExperimental().to(d);final=json.loads(journal.read_text());fresh.load_state_dict(torch.load(out/final['weights'],map_location='cpu',weights_only=True))
    with torch.no_grad():
        n=torch.full((1,),.7,device=d);z=torch.zeros_like(x);assert torch.equal(net(z,tok,n),fresh(z,tok,n))
    w=out/'leonframe_experimental_fp16.pt';write_pt(w,{k:v.detach().half().cpu() for k,v in net.state_dict().items()})
    r=dict(parameters=params,steps=final['step'],first_loss=history[0][1],last_loss=history[-1][1],same_output_reloaded=True,device=(torch.cuda.get_device_name() if device=="cuda" else "CPU"),source=m['id'],mode='real auxiliary 1-clip training smoke, not Wan distillation or heldout proof',weights=w.name,sha256=sha(w))
    write_json(out/'result.json',r);print('LF57_RESULT',json.dumps(r),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('out',type=Path);p.add_argument('--steps',type=int,default=24);p.add_argument('--confirmed-free-t4',action='store_true');p.add_argument('--device',choices=('cpu','cuda'),required=True);a=p.parse_args()
    assert 1<=a.steps<=96
    smoke(a.manifest,a.out,a.steps,a.confirmed_free_t4,a.device)
