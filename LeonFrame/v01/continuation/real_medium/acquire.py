"""One batched Commons metadata request; respect 429, never switch accounts or mirrors."""
import html,urllib.parse as U,urllib.request as R,urllib.error as E,json,re,hashlib,time
from pathlib import Path as P
N={'tram': 'Getty Center Tram (video) January 2026.webm', 'catwheel': 'Ocicat on Cat Wheel.webm', 'birdledge': 'Cute Colorful Bird on Walking on Ledge.webm', 'lathe': 'LinearMotor.webm', 'ferris': 'FerrisWheel.webm', 'bike': 'Bicycle front wheel over snow.webm', 'loop': 'A simple Rube goldberg machine.webm', 'mill': 'Ellenroad Ring Mill Engine, Newhey, Greater Manchester, England in operation on Sunday 03 Sep 2023 01.webm'}
def get(u,timeout=28):
 rp=R.Request(u,headers={'User-Agent':'LeonFrameDatasetAudit/0.1 (public source and licensing verification; rate limited)'})
 with R.urlopen(rp,timeout=timeout) as r:return r.read()
base='https://commons.wikimedia.org/w/api.php?'; out=[]; logs=[]; limit=None
try:
    results=json.loads(get(base+U.urlencode(dict(action='query',format='json',titles='|'.join('File:'+n for n in N.values()),prop='imageinfo|revisions',iiprop='url|sha1|extmetadata|size'))))
    by={x['title']:x for x in results['query']['pages'].values()}
    clean=lambda s:re.sub('<[^>]+>','',html.unescape(s)).strip()
    for k,n in N.items():
        start=time.perf_counter()
        try:
            page=by.get('File:'+n) or next(v for q,v in by.items() if q.lower()=='file:'+n.lower())
            obj=page['imageinfo'][0]; meta=obj['extmetadata']
            lic=meta.get('License',{}).get('value')
            assert lic in ('cc0','cc-by-4.0'),f'explicit license not in intake allowlist: {lic}'
            assert min(obj['width'],obj['height'])>=256,'source is smaller than 256px'
            assert obj['size']<=110*1024**2,'size over bounded batch budget'
            pinned='https://commons.wikimedia.org/w/index.php?'+U.urlencode(dict(title=page['title'],oldid=page['revisions'][0]['revid']))
            text=get(pinned).decode()
            assert re.search(r'Own work|own work|own video|own recording|own camera|self-made',text),'no verified own-work declaration'
            u=obj['url'].split('?')[0]; raw=get(u,45); h1=hashlib.sha1(raw).hexdigest();assert h1==obj['sha1']
            p=P('raw')/(k+'.webm');p.write_bytes(raw)
            src=dict(id=k,role='train_candidate_only',changes='cropped/resampled without audio',license='CC0-1.0' if lic=='cc0' else 'CC-BY-4.0',source=pinned,author=clean(meta['Artist']['value']),original_sha1=h1,original_sha256=hashlib.sha256(raw).hexdigest(),description=clean(meta.get('ImageDescription',{}).get('value','')),bytes=len(raw),acquire_s=time.perf_counter()-start)
            print(src,flush=True);out.append(src)
        except E.HTTPError as err:
            logs.append(dict(source=k,error=err.code))
            if err.code==429:
                limit={'source':k,'retry_after':err.headers.get('Retry-After')};break
        except Exception as err:logs.append(dict(source=k,error=type(err).__name__,reason=str(err)))
except E.HTTPError as err:
    logs.append(dict(source='batched-metadata',error=err.code))
    if err.code==429:limit={'source':'batched-metadata','retry_after':err.headers.get('Retry-After')}
P('raw/sources.json').write_text(json.dumps(out,indent=2))
P('out/acquire.json').write_text(json.dumps(dict(verified=len(out),intended=list(N),issues=logs,rate_limit=limit),indent=2))
print('failures',logs,'rate_limit',limit,flush=True)
