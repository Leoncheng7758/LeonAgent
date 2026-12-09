import argparse, json, pathlib, torch
from PIL import Image
from torch.utils.data import Dataset, DataLoader
from model import LeonFrame

class Pairs(Dataset):
    def __init__(self, manifest):
        self.root=pathlib.Path(manifest).parent
        self.rows=[json.loads(s) for s in pathlib.Path(manifest).read_text().splitlines() if s.strip()]
        if not self.rows: raise ValueError('Empty manifest')
    def __len__(self): return len(self.rows)
    def __getitem__(self,i):
        r=self.rows[i]
        def load(k): return torch.load(self.root/r[k],map_location='cpu',weights_only=True)
        x=load('latent'); text=load('text'); ref=load('ref') if r.get('ref') else torch.zeros_like(x)
        return x,text,ref,torch.tensor(bool(r.get('ref')))

def main():
    p=argparse.ArgumentParser(); p.add_argument('manifest'); p.add_argument('--steps',type=int,default=1000); p.add_argument('--size',choices=['100m','1b'],default='100m'); p.add_argument('--output',default='checkpoint.pt'); a=p.parse_args()
    if not torch.cuda.is_available(): raise RuntimeError('CUDA required for real training')
    cfg={'width':640,'depth':20,'heads':10} if a.size=='100m' else {'width':1536,'depth':35,'heads':24}
    m=LeonFrame(**cfg).cuda(); print('parameters',sum(p.numel() for p in m.parameters()),flush=True)
    opt=torch.optim.AdamW(m.parameters(),lr=1e-4); scaler=torch.amp.GradScaler('cuda'); loader=DataLoader(Pairs(a.manifest),batch_size=1,shuffle=True); step=0
    while step<a.steps:
        for x,text,ref,has in loader:
            x,text,ref=x.cuda(),text.cuda(),ref.cuda(); t=torch.rand(x.shape[0],device='cuda'); noise=torch.randn_like(x); z=(1-t[:,None,None,None])*x+t[:,None,None,None]*noise
            opt.zero_grad(set_to_none=True)
            with torch.autocast('cuda',dtype=torch.float16): pred=m(z,t,text,ref if has.item() else None); loss=(pred.float()-(noise-x).float()).square().mean()
            scaler.scale(loss).backward(); scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(m.parameters(),1.0); scaler.step(opt); scaler.update(); step+=1
            if step%10==0 or step==1: print(step,loss.item(),flush=True)
            if step%100==0 or step==a.steps: torch.save({'model':m.state_dict(),'optimizer':opt.state_dict(),'step':step,'config':cfg},a.output)
            if step>=a.steps: break
if __name__=='__main__': main()
