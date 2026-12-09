"""Measure registered nonoverlapping vs 16px-overlapping 64px tiles for the identical Step 47, fixed regression only."""
from pathlib import Path as P
import time, statistics, torch
import cpu_resume as c
q=P('parents/film_kd/weights.pt')
par=c.read(P('prior/out/film_kd_new/result.json'))
assert par['absolute_step']==47 and c.sha(q)==par['sha256']['weights']
m=c.initialize().eval()
m.load_state_dict(torch.load(q,weights_only=True,map_location='cpu'),strict=True)
fixed=c.read(P('prior/out/matched_eval_new.json'))
rows=[]
for r in fixed['rows']:
 p=P('old/holdout/eval')/r['source']/r['window'];h=c.read(p/'manifest.json')
 assert h['status']=='eval_only' and not h['commercial_training_eligible']
 a,y,b=c.load(p,h['files'])
 with torch.inference_mode():
  start=time.perf_counter()
  aa,bb=c.tile(a),c.tile(b)
  base=c.untile(torch.cat([c.forward(m,aa[i:i+4],bb[i:i+4],.5) for i in range(0,16,4)]))
  base_s=time.perf_counter()-start
  start=time.perf_counter()
  coords=[(i,j) for i in range(0,193,48) for j in range(0,193,48)]
  aa=torch.stack([a[:,i:i+64,j:j+64] for i,j in coords]);bb=torch.stack([b[:,i:i+64,j:j+64] for i,j in coords])
  predictions=torch.cat([c.forward(m,aa[i:i+4],bb[i:i+4],.5) for i in range(0,len(coords),4)])
  taper=torch.ones(64);taper[:16]=(torch.arange(16)+1)/17;taper[-16:]=taper[:16].flip(0)
  w=taper[:,None]*taper[None,:]; acc=torch.zeros_like(a);normalizer=torch.zeros_like(a[:1])
  for v,(i,j) in zip(predictions,coords):
   acc[:,i:i+64,j:j+64]+=v*w;normalizer[:,i:i+64,j:j+64]+=w
  assert normalizer.min()>0
  z=acc/normalizer;elapsed=time.perf_counter()-start
 assert z.shape==a.shape and torch.isfinite(z).all()
 rec=dict(source=r['source'],window=r['window'],overlap=c.jpg_metric(z,y),tiled=c.jpg_metric(base,y),prior_registered_tiled=r['film_kd'],farneback=r['farneback'],overlap_s=elapsed,tiled_s=base_s);rows.append(rec); print(rec,flush=True)
c.write_json(P('out/context_comparison.json'),dict(n=len(rows),step=47,rows=rows,mean={k:[statistics.mean(r[k][i] for r in rows) for i in range(2)] for k in ('overlap','tiled','prior_registered_tiled','farneback')},mean_overlap_s=statistics.mean(r['overlap_s'] for r in rows),mean_tiled_s=statistics.mean(r['tiled_s'] for r in rows)))
