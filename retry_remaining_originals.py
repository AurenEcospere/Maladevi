import json,time,requests
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
from PIL import Image
from download_full_media import OUT,IMAGES,RECORDS,filename,save_records,sha1

catalogue=json.loads((OUT/'images.json').read_text(encoding='utf-8'))
records=json.loads((RECORDS/'original-images.json').read_text(encoding='utf-8'));by_id={x['id']:x for x in records}
s=requests.Session();s.headers['User-Agent']='MaladeviHeritageResearch/1.0 (heritage media archive)'
time.sleep(10)
stop=False
for x in catalogue:
 rec=by_id[x['id']]
 if rec.get('local_file'):continue
 dest=IMAGES/filename(x['id'],x['title'],Path(x['title']).suffix.lower())
 u=urlsplit(x['original_url']);url=urlunsplit((u.scheme,u.netloc,u.path,'',''))
 try:
  for attempt in range(3):
   with s.get(url,timeout=(15,60),stream=True) as r:
    if r.status_code==429:
     delay=max(int(r.headers.get('Retry-After','15')),10)
     rec.update(status='not downloaded: persistent HTTP 429',detail='Original-file server rate limit persists after full 600-second cooldown and bounded retries. Latest Retry-After: '+str(delay))
     save_records('original-images',records)
     if delay>60 or attempt==2:
      print('ORIGINAL_SERVER_STILL_LIMITED',x['id'],'Retry-After',delay,flush=True);stop=True;break
     print('HONOUR_RETRY_AFTER',x['id'],delay,flush=True);time.sleep(delay);continue
    r.raise_for_status();part=dest.with_suffix(dest.suffix+'.part')
    with part.open('wb') as f:
     for chunk in r.iter_content(256*1024):f.write(chunk)
    if part.stat().st_size!=x['bytes'] or sha1(part)!=x['sha1']:raise ValueError('Original size/SHA1 mismatch')
    with Image.open(part) as im:
     if im.size!=(x['width'],x['height']):raise ValueError('Original dimensions mismatch')
     im.verify()
    part.replace(dest);rec.update(status='verified original',detail='',local_file=str(dest.relative_to(OUT)))
    save_records('original-images',records);print('ORIGINAL_SAVED',x['id'],x['bytes'],flush=True);break
 except Exception as e:
  rec.update(status='not downloaded',detail=str(e));save_records('original-images',records);print('ORIGINAL_FAILED',x['id'],str(e),flush=True)
 if stop:break
 time.sleep(2)
print('BOUNDED_RETRY_RESULT',sum(bool(x.get('local_file')) for x in records),'/',len(records),flush=True)
