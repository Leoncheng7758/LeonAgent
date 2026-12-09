"""Compare separate pure-supervision branch on the fixed pre-existing regression."""
import cpu_resume as c
from pathlib import Path as P
import torch,statistics,time
p=P('out/standalone_real_supervision');q=c.read(p/'result.json')
assert q['actual_new_steps']==3 and q['absolute_step']==50 and q['reload_identical']
w=p/q['weights'];assert c.sha(w)==q['sha256']['weights']
m=c.initialize().eval();m.load_state_dict(torch.load(w,weights_only=True,map_location='cpu'),strict=True)
fixed=c.read(P('prior/out/matched_eval_new.json'))
rows=[]
for r in fixed['rows']:
 p=P('old/holdout/eval')/r['source']/r['window'];h=c.read(p/'manifest.json')
 assert h['status']=='eval_only' and not h['commercial_training_eligible']
 a,y,b=c.load(p,h['files']); aa,bb=c.tile(a),c.tile(b)
 t=time.perf_counter()
 with torch.inference_mode():z=c.untile(torch.cat([c.forward(m,aa[i:i+4],bb[i:i+4],.5) for i in range(0,16,4)]))
 row={**r,'supervision_detour':c.jpg_metric(z,y),'inference_s':time.perf_counter()-t};rows.append(row);print(row,flush=True)
c.write_json(P('out/detour_eval.json'),dict(rows=rows,mean={k:[statistics.mean(r[k][i] for r in rows) for i in (0,1)] for k in ('supervision_detour','supervision','film_kd','farneback')},n=len(rows)))
