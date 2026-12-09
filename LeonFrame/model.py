import torch
from torch import nn
class LeonFrame(nn.Module):
    def __init__(self, width=640, depth=16, heads=10):
        super().__init__()
        self.patch=nn.Conv2d(9,width,2,2)
        self.pos=nn.Parameter(torch.randn(1,256,width)*.02)
        self.time=nn.Sequential(nn.Linear(1,width),nn.SiLU(),nn.Linear(width,width))
        self.text=nn.Linear(768,width)
        self.blocks=nn.TransformerEncoder(nn.TransformerEncoderLayer(width,heads,width*4,batch_first=True,norm_first=True),depth)
        self.out=nn.Linear(width,16)
    def forward(self,x,t,text,ref=None):
        b,c,h,w=x.shape
        mask=torch.ones_like(x[:,:1]) if ref is not None else torch.zeros_like(x[:,:1])
        ref=torch.zeros_like(x) if ref is None else ref
        z=self.patch(torch.cat([x,ref,mask],1)).flatten(2).transpose(1,2)
        n=z.shape[1]
        z=z+self.pos[:,:n]+self.time(t.reshape(b,1))[:,None]
        z=self.blocks(torch.cat([self.text(text),z],1))[:,-n:]
        return self.out(z).reshape(b,h//2,w//2,2,2,4).permute(0,5,1,3,2,4).reshape(b,4,h,w)
