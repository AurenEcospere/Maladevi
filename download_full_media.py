"""Download original public files without touching the existing preview archive."""
import json,csv,re,time,hashlib,shutil,subprocess,sys
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import requests
from PIL import Image

BASE=Path(__file__).resolve().parent
OUT=BASE/'output'
IMAGES=OUT/'full-resolution-images'
VIDEOS=OUT/'videos'
RECORDS=OUT/'download-records'
for p in [IMAGES,VIDEOS,RECORDS]:p.mkdir(exist_ok=True)
NODE='C:/Users/sriva/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
FFMPEG='C:/ffmpeg/bin'

def filename(id,title,extension=None):
 stem=Path(title).stem if extension else title
 stem=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',stem).strip(' .')[:85]
 return id+' - '+stem+(extension or '')

def save_records(name,rows):
 p=RECORDS/(name+'.json');tmp=p.with_suffix('.tmp')
 tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)
 if rows:
  keys=list(dict.fromkeys(k for x in rows for k in x))
  with (RECORDS/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

def sha1(p):
 h=hashlib.sha1()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()

def download_originals():
 rows=json.loads((OUT/'images.json').read_text(encoding='utf-8'))
 session=requests.Session();session.headers['User-Agent']='MaladeviHeritageResearch/1.0 (heritage media archive)'
 results=[];blocked=False;consecutive429=0
 for i,x in enumerate(rows,1):
  target=IMAGES/filename(x['id'],x['title'],Path(x['title']).suffix.lower())
  record={k:x.get(k,'') for k in ['id','title','source_page','original_url','creator','license','license_url','width','height','bytes','sha1']}
  record.update(local_file='',status='',detail='')
  try:
   old=OUT/x['local_original'] if x.get('local_original') else None
   if not target.exists() and old and old.is_file():shutil.copy2(old,target)
   if target.exists() and sha1(target)==x['sha1']:
    record.update(status='verified original',local_file=str(target.relative_to(OUT)))
   elif blocked:
    record.update(status='not downloaded: source rate limit',detail='Original-file server repeatedly returned HTTP 429; no further requests made in this run.')
   else:
    u=urlsplit(x['original_url']);url=urlunsplit((u.scheme,u.netloc,u.path,'',''))
    for attempt in range(2):
     with session.get(url,timeout=(15,60),stream=True) as r:
      if r.status_code==429:
       consecutive429+=1
       if attempt==0:
        delay=min(max(int(r.headers.get('Retry-After','15')),10),60)
        print('IMAGE_RATE_LIMIT',x['id'],'waiting',delay,'seconds',flush=True);time.sleep(delay);continue
       record.update(status='not downloaded: HTTP 429',detail='Retry after source-requested waiting period also rate limited.')
       if consecutive429>=3:blocked=True
       break
      r.raise_for_status();consecutive429=0
      part=target.with_suffix(target.suffix+'.part')
      with part.open('wb') as f:
       for chunk in r.iter_content(1024*256):f.write(chunk)
      if part.stat().st_size!=x['bytes'] or sha1(part)!=x['sha1']:raise ValueError('Original size or SHA1 differs from catalogue; file not accepted.')
      with Image.open(part) as im:
       im.verify()
      part.replace(target)
      record.update(status='verified original',local_file=str(target.relative_to(OUT)));break
    time.sleep(1)
  except Exception as e:record.update(status='not downloaded',detail=str(e))
  results.append(record);save_records('original-images',results)
  if record['local_file'] or i%25==0:print('IMAGES',i,'/',len(rows),record['id'],record['status'],flush=True)
 print('ORIGINAL_IMAGE_RESULT',sum(bool(x['local_file']) for x in results),'/',len(results),flush=True)

def download_videos(start=1,end=11,record_name='videos'):
 import yt_dlp
 rows=json.loads((OUT/'videos.json').read_text(encoding='utf-8'))
 rows=rows[start-1:end]
 results=[]
 for x in rows:
  print('VIDEO_START',x['id'],x['title'],flush=True)
  logpath=RECORDS/(x['id']+'.log')
  class Logger:
   def debug(self,msg):
    with logpath.open('a',encoding='utf-8') as f:f.write(msg+'\n')
   def warning(self,msg):self.debug('WARNING: '+msg)
   def error(self,msg):self.debug('ERROR: '+msg)
  record=dict(id=x['id'],catalogue_title=x['title'],source_url=x['url'],status='',local_file='',detail='')
  template=str(VIDEOS/(x['id']+' - %(title).85B [%(id)s].%(ext)s'))
  try:
   last=[0]
   def hook(d):
    if time.time()-last[0]>20 or d['status']=='finished':
     print('VIDEO_PROGRESS',x['id'],d['status'],d.get('downloaded_bytes',0),'/',d.get('total_bytes') or d.get('total_bytes_estimate') or '?',flush=True);last[0]=time.time()
   opts=dict(outtmpl=template,format='bestvideo+bestaudio/best',merge_output_format='mkv',ffmpeg_location=FFMPEG,js_runtimes={'node':{'path':NODE}},noplaylist=True,continuedl=True,overwrites=False,writeinfojson=False,quiet=True,noprogress=True,logger=Logger(),socket_timeout=25,retries=2,fragment_retries=2,extractor_retries=1,concurrent_fragment_downloads=1,progress_hooks=[hook],windowsfilenames=True,sleep_interval_requests=1)
   with yt_dlp.YoutubeDL(opts) as ydl:
    info=ydl.extract_info(x['url'],download=True)
   if info.get('_type')=='playlist':raise ValueError('Unexpected playlist; no playlist downloads requested')
   matches=[p for p in VIDEOS.glob(x['id']+' - *') if p.suffix in ['.mkv','.mp4','.webm','.mov'] and not re.search(r'\.f\d+\.',p.name)]
   if not matches:raise ValueError('No completed video container found')
   path=max(matches,key=lambda p:p.stat().st_size)
   probe=subprocess.run([str(Path(FFMPEG)/'ffprobe.exe'),'-v','error','-show_entries','format=duration:stream=codec_type,width,height,codec_name','-of','json',str(path)],capture_output=True,text=True,timeout=60)
   if probe.returncode:raise ValueError('ffprobe could not validate saved container')
   pd=json.loads(probe.stdout);streams=pd.get('streams',[])
   if not any(s.get('codec_type')=='video' for s in streams):raise ValueError('Saved file lacks video stream')
   video=next(s for s in streams if s.get('codec_type')=='video')
   record.update(status='downloaded and container verified',local_file=str(path.relative_to(OUT)),actual_title=info.get('title'),creator=info.get('uploader'),published_date=info.get('upload_date'),duration_seconds=pd.get('format',{}).get('duration'),width=video.get('width'),height=video.get('height'),has_audio=any(s.get('codec_type')=='audio' for s in streams),bytes=path.stat().st_size,license=info.get('license'),availability=info.get('availability'))
  except Exception as e:record.update(status='not downloaded',detail=str(e)[:1500])
  results.append(record);save_records(record_name,results)
  print('VIDEO_RESULT',x['id'],record['status'],record.get('height'),record.get('bytes'),flush=True)
 print('VIDEO_DOWNLOAD_RESULT',sum(bool(x['local_file']) for x in results),'/',len(results),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='images':download_originals()
 elif sys.argv[1]=='videos':download_videos(int(sys.argv[2]) if len(sys.argv)>2 else 1,int(sys.argv[3]) if len(sys.argv)>3 else 11,sys.argv[4] if len(sys.argv)>4 else 'videos')
