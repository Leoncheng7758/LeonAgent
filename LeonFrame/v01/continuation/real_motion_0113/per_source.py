"""Aggregate the already-fixed regression by original scene; no new samples selected."""
from pathlib import Path
import json,collections,statistics
p=Path('out/matched_eval_new.json'); parent=Path('prior/out/matched_eval_new.json')
x=json.loads((p if p.is_file() else parent).read_text());have_new=p.is_file()
g=collections.defaultdict(list)
for r in x['rows']:g[r['source']].append(r)
assert len(g)==5 and all(len(v)==3 for v in g.values())
def score(rows,k):return statistics.mean(r[k][0] for r in rows)
out={s:{'n':len(v),'kd_psnr':score(v,'film_kd'),'sup_psnr':score(v,'supervision'),'same_budget_control':'paired','previous_kd_psnr':score(v,'prior_kd'),'farneback_psnr':score(v,'farneback'),'delta_db':score(v,'film_kd')-score(v,'prior_kd')} for s,v in g.items()}
Path('out/regression_by_scene.json').write_text(json.dumps(dict(new_eval=have_new,observed_per_source=out),indent=2))
