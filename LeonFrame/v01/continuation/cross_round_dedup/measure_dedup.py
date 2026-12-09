import json
from pathlib import Path
import numpy as np
from PIL import Image
from screen import ph
q=json.loads(Path('git_v01/reports/dataset_stats.json').read_text())['real_motion_0243_inventory_pending']
labels=[];sigs=[]
F=('F0.png','F1.png','F2.png')
for bucket in ('supervised_candidates','teacher_candidates'):
 for r in q[bucket]:
  if 'dct63bits' not in r:continue
  z=np.stack([np.unpackbits(np.frombuffer(bytes.fromhex(r['dct63bits'][f]),dtype=np.uint8))[:63].astype(bool) for f in F])
  assert z.shape==(3,63)
  if not any(np.array_equal(z,x) for x in sigs): labels.append(r['id']);sigs.append(z)
assert len(sigs)==11
near=lambda a,b:float((a!=b).sum()/a.size)
same=sum(any(near(z,t)<.085 for t in sigs) for z in sigs)
assert same==len(sigs)
recent=[]
for r in json.loads(Path('real_verified.json').read_text()):
 z=np.stack([ph(np.array(Image.open(Path(r['input_dir'])/f).convert('RGB'))) for f in F])
 dist=min(near(z,t) for t in sigs)
 assert dist>=.085
 recent.append({'id':r['id'],'min_distance_from_previous_pending':dist})
out={'historical_compared_signatures':len(sigs),'known_replayed_duplicate_positive_controls_detected':same,'validated_against_historical_inventory_key':'real_motion_0243_inventory_pending','candidate_distance':recent,'not_full_33_group_history':True}
Path('out/dedupe_0313.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out))
