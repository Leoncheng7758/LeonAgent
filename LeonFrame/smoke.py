import torch
from model import LeonFrame
m=LeonFrame(width=80,depth=2,heads=5)
x=torch.randn(1,4,32,32); t=torch.rand(1); text=torch.randn(1,8,768)
y=m(x,t,text,x)
assert y.shape==x.shape
loss=(y-torch.randn_like(y)).square().mean(); loss.backward()
print('Synthetic forward/backward test:',loss.item())
