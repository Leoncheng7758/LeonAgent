import hashlib,json,shutil
from pathlib import Path as P
def load(p):return json.loads(P(p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
R=P('film_real');d=load(R/'run.json');choices=load('teacher_review.json')
old=P('prior/film_admitted/manifest_step36.json');p=load(old);out=P('film_admitted');out.mkdir(exist_ok=True)
pre={r['id'] for r in p['rows']};seen={r['teacher_audit']['prediction_sha256'] for r in p['rows']};new=[]
for r in d['rows']:
 if r['decision']=='auto_reject':continue
 decision,reason=choices[r['id']];r.update(decision=decision,visual_reason=reason)
 if decision!='admit':continue
 assert r['id'] not in pre and r['source_kind']=='real_video' and r['prediction_sha256'] not in seen;seen.add(r['prediction_sha256'])
 x=R/'cache'/(r['key']+'.png');assert sha(x)==r['prediction_sha256']
 assert r['psnr']>=28 and r['ssim']>=.9 and r['roi']>=21 and r['motion_gate']
 src=P(r['input_dir']); dst=out/r['id'];dst.mkdir(parents=True)
 for n,h in r['files'].items():
    assert sha(src/n)==h;shutil.copy2(src/n,dst/n)
 shutil.copy2(x,dst/'teacher.png')
 rec={k:r[k] for k in ('id','source_sha256','source_url','author','license','files','source_kind','frames_time')}
 new.append(dict(**rec,status='admitted',teacher_audit={k:v for k,v in r.items() if k!='input_dir'},license_teacher='Apache-2.0',teacher=d['teacher'],archive_sha256=d['archive_sha256'],teacher_output_file='teacher.png',visual_approved=True,formal_rnd_training=True,release_ip_review_pending=True))
assert {r['id'] for r in d['rows'] if r['decision']!='auto_reject'}==set(choices)
(R/'reviewed.json').write_text(json.dumps(d,indent=2))
m={**p,'rows':p['rows']+new,'prior_admission_manifest_sha256':sha(old),'real_teacher_group_count':len(p['rows'])+len(new),'synthetic_teacher_group_count':0}
(out/'new_manifest.json').write_text(json.dumps(m,indent=2))
print('new real FILM admissions:',len(new),[r['id'] for r in new])
