"""Merge audit rows across span policies, without replaying FILM outputs."""
import json,statistics
from pathlib import Path as P
folders=[P('film_original'),P('film_real')]
a,b=[json.loads((p/'run.json').read_text()) for p in folders]
assert len({(d['teacher'],d['archive_sha256'],d['device']) for d in (a,b)})==1
for r,policy in [(r,p) for d,p in ((a,'0.20s'),(b,'0.10s')) for r in d['rows']]:r['sampling_span']=policy
rows=a['rows']+b['rows']
assert len({r['key'] for r in rows})==len(rows)
assert all(r['decision']=='auto_reject' for r in a['rows'])
assert all(r['parent_window_id'] in {z['id'] for z in a['rows']} for r in b['rows'])
for f in (folders[0]/'cache').glob('*.png'):
 target=folders[1]/'cache'/f.name
 assert not target.exists()
 target.symlink_to(f.resolve())
(folders[1]/'half_run.json').write_text(json.dumps(b,indent=2))
d={**b,'calls':len(rows),'sources':len({r['source_sha256'] for r in rows}),'wall_s':a['wall_s']+b['wall_s'],'mean_inference_s':statistics.mean(r['inference_s'] for r in rows),'mean_validation_cache_s':statistics.mean(r['validation_cache_s'] for r in rows),'rows':rows,'per_stage_calls':{'0.20s':a['calls'],'0.10s':b['calls']}}
(folders[1]/'run.json').write_text(json.dumps(d,indent=2))
