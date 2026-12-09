import collections,json,pathlib,shutil
P=pathlib.Path
keep={
 ('newton','0064'):'rigid metal ball traverses between contact and frame-right with stationary background; no person or text',
 ('newton','0368'):'opposite phase with observable ball travel and distinct transient positions; no person or text'}
reject={'robot':'third-party robot design/display background not cleared for training',
 'robotics':'title, four-way edited composite, or visual trademark; not a clean continuous single view',
 'newton':'hand in crop, severe blur, partial exit/visibility, or near-repeated ball phase'}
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
