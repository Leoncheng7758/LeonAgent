"""Registered 15-window regression A/B, no eval window in training."""
import torch,cpu_resume as c,time,statistics, sys
from pathlib import Path as P
def main():
    s=time.perf_counter()
    fixed=c.read(P('prior/out/matched_eval_step36.json'))
    modes=('standalone_supervision',); models={}
    for slug in modes:
        p=P('out')/'standalone_real_supervision'; d=c.read(p/'result.json')
        path=p/d['weights']; assert d['sha256']['weights']==c.sha(path)
        m=c.initialize().eval();m.load_state_dict(torch.load(path,map_location='cpu',weights_only=True));models[slug]=m
    assert len(fixed['rows'])==15
    rows=[]
    for r in fixed['rows']:
        p=P('old/holdout/eval')/r['source']/r['window']; h=c.read(p/'manifest.json')
        assert h['commercial_training_eligible'] is False and h['status']=='eval_only'
        a,y,b=c.load(p,h['files']);aa,bb=c.tile(a),c.tile(b)
        now=dict(source=r['source'],window=r['window'],step31=r['step31'],prior_kd=r['film_kd'],prior_supervision=r['supervision'],farneback=r['farneback'])
        for k,m in models.items():
            with torch.inference_mode():
                v=c.untile(torch.cat([c.forward(m,aa[i:i+4],bb[i:i+4],.5) for i in range(0,16,4)]))
            now[k]=c.jpg_metric(v,y)
        rows.append(now);print(now,flush=True)
    c.write_json(P('out/standalone_eval.json'),dict(rows=rows,seconds=time.perf_counter()-s,n=len(rows),mean={k:[statistics.mean(r[k][i] for r in rows) for i in (0,1)] for k in (*modes,'step31','prior_kd','prior_supervision','farneback')}))
if __name__=='__main__':main()
