"""Admit only the one previously visually qualified v1 result after owner R&D approval."""
import hashlib,json,shutil,datetime
from pathlib import Path as P
C=P('research/film_cpu');v=json.loads((C/'audit.json').read_text())
IDX='flipdot/0304'; r=next(x for x in v['rows'] if x['id']==IDX)
assert v['archive_sha256']=='f1d044762913d2dba32a927c12b8b03384c04efe9bc9dd4cf6cbc13f98c3ded2'
assert v['teacher']=='google/film/TensorFlow2/film/1;Kaggle:1049'
assert r['visual']=='pass_research_only' and r['screen_pass'] and r['psnr']>=28 and r['ssim']>=.9 and r['roi']>=21
j=json.loads(P('e39/out/continued_dataset.json').read_text())
s=next(q for q in j['rows'] if q['id']==IDX)
d=P('flip')/IDX
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
assert sha(P('film_cpu/film.tgz'))==v['archive_sha256']
p=C/'research_cache'/(r['cache_key']+'.png')
assert sha(p)==r['prediction_sha256']
assert all(sha(d/f)==h for f,h in s['files'].items())
assert s['files']==r['input_hashes'] and s['source_sha256']==r['source_sha256'] and s['license']==r['source_license']=='CC0-1.0'
assert s['source_sha256'] not in {q['sha256'] for q in json.loads(P('old/holdout/sources.json').read_text())}
o=P('film_admitted')/IDX;o.mkdir(parents=True,exist_ok=True)
for f in s['files']:shutil.copy2(d/f,o/f)
shutil.copy2(p,o/'teacher.png')
a=dict(**s,teacher_audit=r,license_teacher='Apache-2.0',teacher=v['teacher'],archive_sha256=v['archive_sha256'],teacher_output_file='teacher.png',visual_approved=True,formal_rnd_training=True,release_ip_review_pending=True,admitted_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
(P('film_admitted')/'manifest.json').write_text(json.dumps(dict(rows=[a],split='film_black_box_train_rnd',approval='owner-approved 2026-12-09 22:26 JST',commercial_release_cleared=False),indent=2))
print('admitted',IDX,r['psnr'],r['ssim'],r['prediction_sha256'])
