import json,time,requests,hashlib,shutil,sys
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
from PIL import Image
from download_full_media import OUT,IMAGES,RECORDS,filename,save_records,sha1

# Respect the source's observed Retry-After: 600 seconds. This worker yields its
# progress to the parent; it does not block the chat from reporting status.
for remaining in range(600,0,-30):
 if remaining%60==0:print('SOURCE_COOLDOWN_SECONDS',remaining,flush=True)
 time.sleep(30)

catalogue=json.loads((OUT/'images.json').read_text(encoding='utf-8'))
records=json.loads((RECORDS/'original-images.json').read_text(encoding='utf-8'))
by_id={x['id']:x for x in records}
s=requests.Session();s.headers['User-Agent']='MaladeviHeritageResearch/1.0 (heritage media archive)'
for x in catalogue:
 rec=by_id[x['id']]
 if rec.get('local_file'):continue
 dest=IMAGES/filename(x['id'],x['title'],Path(x['title']).suffix.lower())
 u=urlsplit(x['original_url']);url=urlunsplit((u.scheme,u.netloc,u.path,'',''))
 try:
  with s.get(url,timeout=(15,60),stream=True) as r:
   if r.status_code==429:
    rec.update(status='not downloaded: HTTP 429 after cooldown',detail='Source still rate limited after observing 600-second cooldown. Retry-After: '+str(r.headers.get('Retry-After','not supplied')))
    save_records('original-images',records)
    print('RATE_LIMIT_PERSISTS',x['id'],rec['detail'],flush=True)
    break
   r.raise_for_status()
   part=dest.with_suffix(dest.suffix+'.part')
   with part.open('wb') as f:
    for chunk in r.iter_content(256*1024):f.write(chunk)
   if part.stat().st_size!=x['bytes'] or sha1(part)!=x['sha1']:raise ValueError('Original byte count/SHA1 mismatch')
   with Image.open(part) as im:
    if im.size!=(x['width'],x['height']):raise ValueError('Original dimensions mismatch')
    im.verify()
   part.replace(dest)
   rec.update(status='verified original',detail='',local_file=str(dest.relative_to(OUT)))
   save_records('original-images',records)
   print('IMAGE_ORIGINAL_SAVED',x['id'],x['bytes'],flush=True)
 except Exception as e:
  rec.update(status='not downloaded',detail=str(e));save_records('original-images',records)
  print('IMAGE_FAILED',x['id'],str(e),flush=True)
 time.sleep(2)
print('COOLDOWN_RETRY_FINISHED',sum(bool(x.get('local_file')) for x in records),'/',len(records),flush=True)
