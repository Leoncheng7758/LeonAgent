import json,hashlib,collections,shutil,pathlib
P=pathlib.Path
ACCEPT={'v8':{'0000':'continuous panorama and rainbow mist; no visible identities or branding'},'waterstream':{'0000':'continuous clear stream over rocks in foreground', '0416':'distinct river composition with visible water movement, continuous interval'}}
def reject(s,g):
    i=int(g)
    if s=='rail': return 'station signage dominates crop and only reflections, no reliable train contour'
    if s=='v8' or s=='waterstream':return 'visually near-repeated view/action; no distinct added motion coverage'
    if i in (32,48,64):return 'text graphic'
    if i in (80,96,432):return 'visible edit/transition'
    return 'pre-edited letterboxed frame, not approved for production'
rows=[];aggregate=collections.Counter()
bundle=P('newbatch');bundle.mkdir(exist_ok=True)
for p in sorted(P('candidates').glob('*/manifest.json')):
    s=json.loads(p.read_text());k=s['id'];cs=collections.Counter()
    aggregate.update({x:v for x,v in s['screen'].items() if x!='await_visual'})
    for r in s['rows']:
        if r['status']!='await_visual':continue
        g=r['group']
        if g not in ACCEPT.get(k,{}):r.update(status='visual_rejected',reason=reject(k,g));cs['visual_rejected']+=1;continue
        r.update(status='admitted',reason=ACCEPT[k][g]);sid=f'{k}/{g}'
        shutil.copytree(p.parent/g,bundle/sid,dirs_exist_ok=True)
        rows.append(dict(id=sid,status='admitted',license=s['license'],source_sha256=s['original_sha256'],source_sha1=s['original_sha1'],source_url=s['source'],author=s['author'],files=r['files'],frames_20fps=r['frames'],modifications=s['changes']))
        cs['admitted']+=1
    aggregate.update(cs)
    (bundle/(k+'.json')).write_text(json.dumps(s,indent=2))
assert len(rows)==3 and len({r['source_sha256'] for r in rows})==2
report={'rows':rows,'status_counts':dict(aggregate),'sources_processed':4,'new_train_sources':2,'split':'train_supervision_only','teacher_outputs':False}
(bundle/'manifest.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
