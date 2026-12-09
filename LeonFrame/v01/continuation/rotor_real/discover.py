import urllib.parse as U, urllib.request as R, urllib.error as E,json
from pathlib import Path
search='filetype:video incategory:"Videos of wind turbines"'
params={'action':'query','format':'json','generator':'search','gsrsearch':search,'gsrnamespace':6,'gsrlimit':35,'prop':'imageinfo|revisions','iiprop':'url|sha1|extmetadata|size'}
u='https://commons.wikimedia.org/w/api.php?'+U.urlencode(params)
try:
 r=R.urlopen(R.Request(u,headers={'User-Agent':'LeonFrameDatasetAudit/0.1 (public source and licensing verification; rate limited)'}),timeout=25)
 j=json.load(r); Path('out/search.json').write_text(json.dumps(j))
 for p in j.get('query',{}).get('pages',{}).values():
  z=p.get('imageinfo',[{}])[0]; m=z.get('extmetadata',{})
  print(p.get('title'),z.get('width'),z.get('height'),z.get('size'),m.get('License',{}).get('value'),m.get('Credit',{}).get('value'),m.get('Artist',{}).get('value'))
except E.HTTPError as e: print(e,e.headers.get('Retry-After'))
