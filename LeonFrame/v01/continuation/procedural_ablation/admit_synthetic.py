"""Admit visually verified original procedural FILM outputs, separate from real-video count."""
import hashlib,json,shutil
from pathlib import Path as P
ROOT=P('film_batch'); d=json.loads((ROOT/'run.json').read_text())
choices={
 '0000':('admit','single moving rectangle preserves outline and shape with minor edge softness'),
 '0001':('visual_reject','rotor sectors blend into duplicated contours'),
 '0004':('admit','straight rigid edges and internal slots preserved with only slight edge softness'),
 '0006':('visual_reject','solid occlusion boundary is violated by ghosting'),
 '0007':('visual_reject','disc wedge boundaries double and shape leaks into background')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=P('prior/film_admitted/manifest_step36.json'); prior=json.loads(before.read_text()); out=P('film_admitted');out.mkdir(exist_ok=True); new=[]
for row in d['rows']:
    if row['decision']=='auto_reject':continue
    k=row['id'].split('/')[-1];decision,reason=choices[k];row.update(decision=decision,visual_reason=reason)
    if decision!='admit':continue
    assert row['psnr']>=28 and row['ssim']>=.9 and row['roi']>=21 and row['motion_gate']
    assert all(x['source_sha256']!=row['source_sha256'] for x in prior['rows'])
    src=P(row.pop('input_dir')); dst=out/row['id']; dst.mkdir(parents=True)
    for n,h in row['files'].items():assert sha(src/n)==h;shutil.copy2(src/n,dst/n)
    pred=ROOT/'cache'/(row['key']+'.png');assert sha(pred)==row['prediction_sha256'];shutil.copy2(pred,dst/'teacher.png')
    new.append(dict(**{k:row[k] for k in ('id','source_sha256','source_url','author','license','files','source_kind','recipe_sha256','seed','motion_family')},status='admitted',teacher_audit=row,license_teacher='Apache-2.0',teacher=d['teacher'],archive_sha256=d['archive_sha256'],teacher_output_file='teacher.png',visual_approved=True,formal_rnd_training=True,release_ip_review_pending=True))
assert len(new)==2
d['source_kind']='project_original_synthetic';d['admitted_ids']=[r['id'] for r in new]
(ROOT/'reviewed.json').write_text(json.dumps(d,indent=2))
m={**prior,'rows':prior['rows']+new,'prior_admission_manifest_sha256':sha(before),'experimental_branch':'synthetic_supplement','real_teacher_group_count':5,'synthetic_teacher_group_count':2}
(out/'new_manifest.json').write_text(json.dumps(m,indent=2))
