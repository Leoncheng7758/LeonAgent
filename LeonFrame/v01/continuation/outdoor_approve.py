import collections,json,pathlib,shutil
P=pathlib.Path
keep={('monarch','0208'):'distinct wing tilt and motion while perched; visible target and no scene cut',
 ('monarch','0320'):'wing silhouette extended behind flower at distinct angle; moving foreground and exposure stable',
 ('snail','0416'):'shell/leaf contact region stays visible through camera movement, no cut',
 ('storm','0080'):'wide view with moving leaves in front of butterfly, visible continual occlusion',
 ('storm','0224'):'closer partial butterfly occlusion and leaf motion, distinct composition',
 ('boat','0032'):'side wake curls and pans, continuous unobstructed horizon, no faces or visible marks',
 ('boat','0112'):'different crest geometry in central wake with continuous motion', ('fountain','0368'):'water spray moves behind a stable tree occluder, no identifiable people in selected crop'}
reject={'monarch':'near-repeated perch/wing state or camera-dominant movement',
 'snail':'near-repeated shell framing, crop-edge/blur or camera shake',
 'storm':'near-repeated occlusion/pose, rapid camera motion or focus change',
 'boat':'visually near-repeated wake dynamics with no added composition',
 'fountain':'fountain window did not meet continuous, distinct and unobstructed motion criteria'}
root=P('admitted');root.mkdir(exist_ok=True);stats=collections.Counter();rows=[];resources=[]
for p in sorted(P('candidates').glob('*/manifest.json')):
 d=json.loads(p.read_text());k=d['id'];assert d['license']=='CC0-1.0'
 for r in d['rows']:
    n=r['group']
    if r['status']=='await_visual':
        if (k,n) not in keep:r.update(status='visual_rejected',reason=reject[k])
        else:
            sid=f'{k}/{n}';assert len(set(r['files'].values()))==3
            r.update(status='admitted',reason=keep[k,n]);shutil.copytree(p.parent/n,root/sid,dirs_exist_ok=True)
            rows.append(dict(id=sid,status='admitted',license=d['license'],source_url=d['source'],author=d['author'],source_sha256=d['original_sha256'],source_sha1=d['original_sha1'],files=r['files'],frames_20fps=r['frames'],modifications=d['changes']))
    stats[r['status']]+=1
 (root/(k+'.json')).write_text(json.dumps(d,indent=2))
 resources.append({i:d[i] for i in ('id','source','decoded','candidate_count','screen_s','acquire_s','license','original_sha1','original_sha256')})
assert len(rows)==len(keep), (len(rows),len(keep))
(root/'manifest.json').write_text(json.dumps(dict(rows=rows,status_counts=dict(stats),resources=resources,train_originals_new=len({r['source_sha256'] for r in rows}),split='train_supervision_only',teacher_outputs=False),indent=2))
