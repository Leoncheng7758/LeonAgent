import collections,json,pathlib,shutil
P=pathlib.Path
K={('bird','0160'):'clear profile with head movement and continuous camera pullback',
   ('tortoise','0112'):'medium shot with forward gait and visible limb articulation',
   ('tortoise','0256'):'near-profile low view, clear shell and forward step',
   ('tortoise','0416'):'distinct wall background, farther framing and visible stride',
   ('earthworm','0256'):'extended-to-curl head deformation, stable tone and continuous background',
   ('earthworm','0432'):'distinct tighter curl with visible compact shape progression'}
T={'bird':'near-repeated pose or camera-dominant shake; clear representative view retained',
   'tortoise':'near-repeated gait/view or unfavorable crop; three sufficiently distinct views retained',
   'earthworm':'near-repeated shape or camera-dominant movement versus distinct retained shapes',
   'birdsong':'no reliably visible animal motion; background micro-movement only'}
root=P('admitted');root.mkdir(exist_ok=True);stats=collections.Counter();rows=[];slog=[]
for p in sorted(P('candidates').glob('*/manifest.json')):
    s=json.loads(p.read_text());k=s['id'];assert s['license']=='CC0-1.0'
    for r in s['rows']:
        n=r['group']
        if r['status']=='await_visual':
            if (k,n) in K:
                r.update(status='admitted',reason=K[k,n]);sid=f'{k}/{n}'
                a=p.parent/n;b=root/sid;shutil.copytree(a,b,dirs_exist_ok=True)
                rows.append(dict(id=sid,status='admitted',license=s['license'],source_url=s['source'],author=s['author'],source_sha256=s['original_sha256'],source_sha1=s['original_sha1'],files=r['files'],frames_20fps=r['frames'],modifications=s['changes']))
            else:r.update(status='visual_rejected',reason=T[k])
        stats[r['status']]+=1
    (root/(k+'.json')).write_text(json.dumps(s,indent=2))
    slog.append({i:s[i] for i in ('id','source','decoded','candidate_count','screen_s','acquire_s','license','original_sha1','original_sha256')})
assert len(rows)==len(K)==6 and len({r['source_sha256'] for r in rows})==3 and len(slog)==4
(root/'manifest.json').write_text(json.dumps(dict(rows=rows,status_counts=dict(stats),resources=slog,train_originals_new=3,split='train_supervision_only',teacher_outputs=False),indent=2))
