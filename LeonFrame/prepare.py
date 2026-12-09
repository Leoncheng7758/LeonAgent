import argparse,json,pathlib,torch
from PIL import Image
from diffusers import AutoencoderKL
from transformers import CLIPTokenizer,CLIPTextModel
from torchvision.transforms import Compose,Resize,CenterCrop,ToTensor,Normalize

def main():
 p=argparse.ArgumentParser(); p.add_argument('manifest'); p.add_argument('output'); p.add_argument('--encoder',required=True); a=p.parse_args(); root=pathlib.Path(a.manifest).parent; out=pathlib.Path(a.output); out.mkdir(parents=True,exist_ok=True)
 device='cuda' if torch.cuda.is_available() else 'cpu'; vae=AutoencoderKL.from_pretrained(a.encoder,subfolder='vae').to(device).eval(); tok=CLIPTokenizer.from_pretrained(a.encoder,subfolder='tokenizer'); enc=CLIPTextModel.from_pretrained(a.encoder,subfolder='text_encoder').to(device).eval(); transform=Compose([Resize(256),CenterCrop(256),ToTensor(),Normalize([.5]*3,[.5]*3)])
 def latent(path): return (vae.encode(transform(Image.open(root/path).convert('RGB'))[None].to(device)).latent_dist.mode()*vae.config.scaling_factor)[0].cpu()
 with torch.no_grad(), (out/'manifest.jsonl').open('w') as f:
  for i,line in enumerate(pathlib.Path(a.manifest).read_text().splitlines()):
   if not line.strip(): continue
   r=json.loads(line); assert r.get('rights'), 'Rights provenance required'; x=latent(r['image']); text=enc(**{k:v.to(device) for k,v in tok(r['prompt'],padding='max_length',truncation=True,max_length=77,return_tensors='pt').items()}).last_hidden_state[0].cpu(); assert text.shape[-1]==768
   row={'latent':f'{i}_x.pt','text':f'{i}_text.pt','rights':r['rights']}; torch.save(x,out/row['latent']); torch.save(text,out/row['text']);
   if r.get('reference'): row['ref']=f'{i}_ref.pt'; torch.save(latent(r['reference']),out/row['ref'])
   f.write(json.dumps(row)+'\n')
if __name__=='__main__': main()
