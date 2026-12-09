import json
from pathlib import Path as P
d=json.loads(P('out/source_snapshot.json').read_text());prior=json.loads(P('git_v01/reports/dataset_stats.json').read_text())
known=set()
def walk(x):
 if isinstance(x,dict):
  for k,v in x.items():
   if k in ('source_sha256','original_sha256','sha256') and isinstance(v,str) and len(v)==64:known.add(v)
   walk(v)
 if isinstance(x,list):
  for v in x:walk(v)
walk(prior)
h=json.loads(P('old/holdout/sources.json').read_text())
known.update(x['sha256'] for x in h);authors={x['author'].lower().strip() for x in h};authors.add('missvain')
new=[];removed=[]
for x in d:
 if x['original_sha256'] in known or x['author'].lower().strip() in authors:removed.append({**x,'isolation_reason':'existing SHA256 or protected eval author'})
 elif x['id'] in ('crossing','stilt','sturgeon'):removed.append({**x,'isolation_reason':'prospective final holdout; no inspection/model scoring or training'})
 elif x['id']=='block':removed.append({**x,'isolation_reason':'illustration, not verified real footage'})
 elif x['id']=='woodchipper':removed.append({**x,'isolation_reason':'manual third-party/person review pending'})
 else:new.append(x)
P('out/source_isolation.json').write_text(json.dumps(dict(known_sources=len(known),removed=removed,fresh=len(new),sources=new),indent=2))
P('raw/all_sources.json').write_text(json.dumps(d,indent=2));P('raw/sources.json').write_text(json.dumps(new,indent=2))
print([(x['id'],x['author'],x['license']) for x in new],flush=True)
