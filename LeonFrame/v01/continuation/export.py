import hashlib,json,pathlib,torch
P=pathlib.Path
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
r=json.loads(P('out/result20.json').read_text());j=r['checkpoint'];p=P('out')/j['checkpoint'];assert sha(p)==j['sha256']
ck=torch.load(p,map_location='cpu',weights_only=True)
a=P('out/LeonFrame_V01_CPU_Step20_Weights.pt');b=P('out/LeonFrame_V01_CPU_Step20_Resume_State.pt')
torch.save(ck.pop('model'),a);torch.save(ck,b)
check=torch.load(b,map_location='cpu',weights_only=True);assert check['cursor']==12 and len(check['optimizer']['state'])==228
out=dict(step=20,weights_file=a.name,weights_sha256=sha(a),optimizer_rng_cursor_file=b.name,optimizer_resume_sha256=sha(b),full_checkpoint_sha256=j['sha256'],dataset_sha256=j['dataset_sha256'],reload_verified=True)
P('out/export.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
