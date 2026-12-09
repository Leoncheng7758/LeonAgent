import html,urllib.request,urllib.parse,re,json,hashlib,pathlib,time,concurrent.futures
N={'v8':'V8.webm','turntable':'DRG 01202 on a turntable at Eisenbahnmuseum.webm','waterstream':'StreamOfFlowingWater.webm','rainfall':'Mma Legage Waterfall video.webm','rail':'20240625 CR400AF-2079@G5618.webm'}
def read(url,timeout=22):
    request=urllib.request.Request(url,headers={'User-Agent':'LeonFrameDatasetAudit/0.1 (public Commons source and license verification)'})
    return urllib.request.urlopen(request,timeout=timeout).read()
def acquire(it):
    k,name=it; t=time.perf_counter()
    url='https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(name.replace(' ','_'))
    api='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',titles='File:'+name,prop='imageinfo|revisions',iiprop='url|sha1|extmetadata'))
    result=next(iter(json.loads(read(api))['query']['pages'].values()))
    im=result['imageinfo'][0];m=im['extmetadata']
    rev=result['revisions'][0]['revid']
    pinned='https://commons.wikimedia.org/w/index.php?'+urllib.parse.urlencode(dict(title='File:'+name,oldid=rev))
    p=read(pinned).decode()
    assert m['License']['value']=='cc0' and re.search(r'Own work|own work|own video|own recording|own camera|self-made',p),k
    dl=im['url'].split('?')[0];raw=read(dl,45)
    digest=hashlib.sha1(raw).hexdigest();assert digest==im['sha1']
    out=pathlib.Path('raw')/(k+'.webm');out.write_bytes(raw)
    return dict(id=k,role='train_candidate_only',changes='crop, resize, fps resample, no audio',license='CC0-1.0',author=re.sub('<[^>]+>','',html.unescape(m.get('Artist',{}).get('value',''))).strip(),source=pinned,description=re.sub('<[^>]+>','',html.unescape(m.get('ImageDescription',{}).get('value',''))).strip(),url=dl,original_sha256=hashlib.sha256(raw).hexdigest(),original_sha1=digest,bytes=len(raw),acquire_s=time.perf_counter()-t)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
    jobs={e.submit(acquire,i):i[0] for i in N.items()};out=[]
    for f in concurrent.futures.as_completed(jobs):
        try:r=f.result();out.append(r);print(r,flush=True)
        except Exception as exc:print(jobs[f],type(exc).__name__,str(exc),flush=True)
pathlib.Path('raw/sources.json').write_text(json.dumps(out,indent=2))
