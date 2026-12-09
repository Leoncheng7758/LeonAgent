import collections,json,pathlib,shutil
P=pathlib.Path
keep={('candle','0416'):'visible flame deformation with stable candle and camera',
 ('chipper','0000'):'independent aerial scene, moving dark vehicles, no recognisable individuals, plates or logos in any crop',
 ('chipper','0288'):'different camera and arm geometry with van motion and partial occlusion, no identifiable plates, faces or logos',
 ('gearshot','0080'):'clear continuous clockwise movement of small blue toothed rotor, without overlay or identities',
 ('kite','0080'):'subpixel line translation amid panning as intended, bystanders too remote for recognition, no readable branding'}
reject={'candle':'low motion outside representative window',
 'cloud':'conservative quarantine: creator also appears in frozen holdout; keep source family out',
 'turbine':'no reliable thin rotor contour, background cars and camera pan dominate',
 'windfarm':'critical rotor motion too small at current crop',
 'fan':'significant static black borders and primarily illumination pulse',
 'chipper':'near-repeated route framing or strong small-object crop-edge ambiguity',
 'gearshot':'representative rotor phase selected; no distinct added view',
 'kite':'handling, focus sweep, near-duplicate view or line/wheel cut at crop edge',
 'vapor':'static black borders; several also contain operator not separately cleared'}
root=P('admitted');root.mkdir(exist_ok=True);stats=collections.Counter();rows=[];resources=[]
for parent in (P('candidates'),P('bonus/candidates')):
 for p in sorted(parent.glob('*/manifest.json')):
    d=json.loads(p.read_text());k=d['id'];assert d['license']=='CC0-1.0'
    for r in d['rows']:
        n=r['group']
        if r['status']=='await_visual':
            if (k,n) not in keep:r.update(status='visual_rejected',reason=reject[k])
            else:
                r.update(status='admitted',reason=keep[k,n]);sid=f'{k}/{n}'
                shutil.copytree(p.parent/n,root/sid,dirs_exist_ok=True)
                rows.append(dict(id=sid,status='admitted',license=d['license'],source_url=d['source'],author=d['author'],source_sha256=d['original_sha256'],source_sha1=d['original_sha1'],files=r['files'],frames_20fps=r['frames'],modifications=d['changes']))
        stats[r['status']]+=1
    (root/(k+'.json')).write_text(json.dumps(d,indent=2))
    resources.append({i:d[i] for i in ('id','source','decoded','candidate_count','screen_s','acquire_s','license','original_sha1','original_sha256')})
assert len(rows)==len(keep)==5 and len({r['source_sha256'] for r in rows})==4 and len(resources)==9
(root/'manifest.json').write_text(json.dumps(dict(rows=rows,status_counts=dict(stats),resources=resources,train_originals_new=4,split='train_supervision_only',teacher_outputs=False),indent=2))
