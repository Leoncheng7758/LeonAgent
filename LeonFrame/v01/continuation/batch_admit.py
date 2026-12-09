"""Human review of the 7 machine passes from the pinned CPU real-video batch."""
import json,hashlib,shutil
from pathlib import Path as P
R=P('film_batch'); d=json.loads((R/'run.json').read_text())
choices={
 'flipdot/0304':('already_admitted','identical verified prediction; retain one historical admission only'),
 'metronome':('visual_reject','missing vertical center arm; right ghost'),
 'newton/0064':('visual_reject','fast steel ball disappears from the right of the goal frame'),
 'chipper/0000':('admit','moving dark car geometry and trajectory match true center; no readable plates or identifiable people'),
 'chipper/0288':('admit','white vehicle and excavator pose consistent in distinct window; no readable plates or identifying marks'),
 'gearshot/0080':('admit','gear teeth, central mark and coil remain coherent; no severe ghosting'),
 'kite/0080':('admit','single foreground line stays coherent; no identifiable people in crop'),
}
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
old=P('film_admitted/manifest.json'); before=json.loads(old.read_text()); added=[]
for r in d['rows']:
    i=r['id'];c=r['decision']
    if c=='auto_reject':continue
    c,reason=choices[i];r['decision']=c;r['visual_reason']=reason
    src=P(r['input_dir']);x=R/'cache'/(r['key']+'.png')
    assert sha(x)==r['prediction_sha256'] and r['psnr']>=28 and r['ssim']>=.9 and r['roi']>=21
    if c=='already_admitted':
        assert r['prediction_sha256']==before['rows'][0]['teacher_audit']['prediction_sha256']
    if c!='admit':continue
    p=P('film_admitted')/i;p.mkdir(parents=True,exist_ok=True)
    for n,s in r['files'].items(): assert sha(src/n)==s; shutil.copy2(src/n,p/n)
    shutil.copy2(x,p/'teacher.png')
    core={k:r[k] for k in ('id','status','license','files','source_url','source_sha256','author')}
    added.append(dict(**core,teacher_audit={k:v for k,v in r.items() if k!='input_dir'},license_teacher='Apache-2.0',teacher=d['teacher'],archive_sha256=d['archive_sha256'],teacher_output_file='teacher.png',visual_approved=True,formal_rnd_training=True,release_ip_review_pending=True))
assert {r['id'] for r in added}=={k for k,v in choices.items() if v[0]=='admit'}
assert {r['id'] for r in d['rows'] if r['decision']!='auto_reject'}==set(choices)
m={**before,'rows':before['rows']+added,'prior_admission_manifest_sha256':sha(old)}
(P('film_admitted')/'manifest_step36.json').write_text(json.dumps(m,indent=2))
(R/'reviewed.json').write_text(json.dumps(d,indent=2))
