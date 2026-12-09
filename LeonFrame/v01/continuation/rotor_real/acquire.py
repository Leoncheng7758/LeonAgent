import urllib.parse as U,urllib.request as R,urllib.error as E,json,hashlib,re,html,time
from pathlib import Path as P
N=['File:Aerogenerador abla.webm','File:Escullar aerogen.webm','File:PLTB dari bawah dengan bunyi.webm','File:Wind turbine near Elbe river.ogv']
pages=json.loads(P('out/search.json').read_text())['query']['pages'];out=[]
for k,title in enumerate(N):
 p=next(v for v in pages.values() if v['title']==title);o=p['imageinfo'][0];m=o['extmetadata'];assert m['License']['value']=='cc0' and re.search(r'own work',m['Credit']['value'],re.I) and min(o['width'],o['height'])>=256
 url='https://commons.wikimedia.org/w/index.php?'+U.urlencode(dict(title=title,oldid=p['revisions'][0]['revid']))
 try:
  with R.urlopen(R.Request(o['url'],headers={'User-Agent':'LeonFrameDatasetAudit/0.1 (public source and licensing verification; rate limited)'}),timeout=40) as f: raw=f.read()
 except E.HTTPError as e:
  print(title,e,e.headers.get('Retry-After'),flush=True)
  if e.code==429:break
  continue
 assert hashlib.sha1(raw).hexdigest()==o['sha1']
 id=f'wind_{k}';P('raw',id+'.webm').write_bytes(raw)
 x=dict(id=id,source=url,author=html.unescape(re.sub('<[^>]+>','',m['Artist']['value'])),license='CC0-1.0',original_sha256=hashlib.sha256(raw).hexdigest(),original_sha1=o['sha1'],changes='trimmed, center crop and resize, audio discarded',bytes=len(raw),title=title)
 out.append(x);print(x,flush=True);P('raw','sources.json').write_text(json.dumps(out,indent=2));time.sleep(.5)
