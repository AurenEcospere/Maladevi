"""Resumable, source-paced original-image queue for this requested download."""
import os,sys,json,time,requests,html,subprocess,traceback
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,quote
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone
from PIL import Image
from download_full_media import OUT,IMAGES,RECORDS,filename,save_records,sha1

STATE=RECORDS/'original-download-progress.json'
STOP=RECORDS/'STOP-ORIGINAL-DOWNLOADS'
LOCK=RECORDS/'original-download-queue.lock'
catalogue=json.loads((OUT/'images.json').read_text(encoding='utf-8'))
recordfile=RECORDS/'original-images.json'
records=json.loads(recordfile.read_text(encoding='utf-8'));by_id={x['id']:x for x in records}
session=requests.Session();session.headers['User-Agent']='MaladeviHeritageResearch/1.0 (heritage media archive)'
started=time.time();initial_deadline=recordfile.stat().st_mtime+600

def publish(status,current='',message='',wait_until=None):
 saved=[x for x in records if x.get('local_file')]
 data=dict(pid=os.getpid(),status=status,current_image=current,saved_originals=len(saved),total_originals=len(catalogue),remaining=len(catalogue)-len(saved),saved_original_bytes=sum(x['bytes'] for x in saved),updated_utc=datetime.now(timezone.utc).isoformat(),message=message,wait_until_utc=datetime.fromtimestamp(wait_until,timezone.utc).isoformat() if wait_until else None)
 tmp=STATE.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2),encoding='utf-8');tmp.replace(STATE)
 refresh='<meta http-equiv="refresh" content="30">' if status in ['running','waiting','verifying'] else ''
 links=''.join('<li><a href="'+quote(x['local_file'].replace('\\','/'),safe='/')+'">'+html.escape(x['id']+' - '+x['title'])+'</a></li>' for x in saved)
 text=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{refresh}<title>Maladevi original image download progress</title><style>body{{font:17px/1.6 system-ui,sans-serif;max-width:1000px;margin:auto;padding:28px;background:#f6f4ee;color:#253639}}a,h1{{color:#165759}}.box{{padding:20px;background:#e2ece4;border-radius:10px}}progress{{width:100%;height:24px}}li{{margin:8px 0;overflow-wrap:anywhere}}</style><h1>Maladevi original-image downloads</h1><div class="box"><b>{len(saved)} of {len(catalogue)} originals saved and verified</b><br>Status: {html.escape(status)}<br>{html.escape(message)}<br>Current image: {html.escape(current or '-')}<br><progress value="{len(saved)}" max="{len(catalogue)}"></progress></div><p>The local downloader respects the original server's requested waiting periods. This page refreshes every 30 seconds while active. Keep this computer awake and connected for the queue to continue.</p><p><a href="download-status.html">Image/video download manifest</a> | <a href="download-records/original-images.csv">Original image CSV</a> | <a href="download-records/videos.csv">Video CSV</a></p><p>Original files are unresized and checked against the source byte count, SHA-1 and pixel dimensions. Additional publisher files and existing viewing copies are stored separately.</p><h2>Saved originals</h2><ul>{links}</ul></html>'''
 (OUT/'original-download-progress.html').write_text(text,encoding='utf-8')

def check_stop():
 if STOP.exists():raise InterruptedError('Stopped by local request; queue can be resumed.')
 if time.time()-started>12*3600:raise TimeoutError('Twelve-hour run limit reached; saved files retained and queue remains resumable.')

def wait_for_source(until,current):
 while time.time()<until:
  check_stop();remaining=max(0,int(until-time.time()))
  publish('waiting',current,f'Source requested a pause. Approximately {remaining} seconds remain before the next attempt.',until)
  time.sleep(min(30,max(1,until-time.time())))

def retry_after(value):
 try:return max(10,int(value))
 except (ValueError,TypeError):
  try:return max(10,int(parsedate_to_datetime(value).timestamp()-time.time()))
  except Exception:return 60

try:
 fd=os.open(LOCK,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.write(fd,str(os.getpid()).encode());os.close(fd)
except FileExistsError:
 print('Another queue lock exists. Do not start duplicate downloaders.',flush=True);sys.exit(2)

try:
 publish('running',message='Resuming original-image queue; completed videos are already saved.')
 if initial_deadline>time.time():wait_for_source(initial_deadline,'IMG-022')
 for x in catalogue:
  check_stop();rec=by_id[x['id']]
  if rec.get('local_file'):continue
  target=IMAGES/filename(x['id'],x['title'],Path(x['title']).suffix.lower())
  assert target.resolve().is_relative_to(IMAGES.resolve())
  u=urlsplit(x['original_url']);url=urlunsplit((u.scheme,u.netloc,u.path,'',''))
  rate_attempts=0;other_attempts=0
  while True:
   check_stop();publish('running',x['id'],'Downloading the publisher original.')
   try:
    with session.get(url,timeout=(20,90),stream=True) as response:
     if response.status_code==429:
      rate_attempts+=1;delay=retry_after(response.headers.get('Retry-After'))
      rec.update(status='queued: source rate limit',detail=f'HTTP 429; Retry-After {delay} seconds; attempt {rate_attempts}.')
      save_records('original-images',records)
      if rate_attempts>=12:raise TimeoutError('Source repeatedly refused the same original after twelve paced attempts; queue stopped for later resumption.')
      print('WAIT',x['id'],delay,flush=True);wait_for_source(time.time()+delay,x['id']);continue
     response.raise_for_status()
     tempdir=RECORDS/'incomplete-images';tempdir.mkdir(exist_ok=True);part=tempdir/(x['id']+'.part')
     with part.open('wb') as f:
      for chunk in response.iter_content(256*1024):check_stop();f.write(chunk)
     if part.stat().st_size!=x['bytes'] or sha1(part)!=x['sha1']:raise ValueError('Source byte count or SHA1 does not match the original catalogue.')
     with Image.open(part) as im:
      if im.size!=(x['width'],x['height']):raise ValueError('Original pixel dimensions do not match the source catalogue.')
      im.verify()
     part.replace(target)
     rec.update(status='verified original',detail='',local_file=str(target.relative_to(OUT)));save_records('original-images',records)
     print('SAVED',x['id'],x['bytes'],flush=True);publish('running',x['id'],'Original downloaded and verified.');break
   except (InterruptedError,TimeoutError):raise
   except Exception as error:
    other_attempts+=1;rec.update(status='queued: retry after download error',detail=str(error));save_records('original-images',records)
    if other_attempts>=3:
     rec.update(status='not downloaded',detail=str(error));save_records('original-images',records);print('FAILED',x['id'],str(error),flush=True);break
    wait_for_source(time.time()+min(60,10*other_attempts),x['id'])
  time.sleep(2)
 publish('verifying',message='Queue finished. Checking saved media and refreshing the final manifests.')
 run=subprocess.run([sys.executable,str(Path(__file__).with_name('finalize_downloads.py'))],capture_output=True,text=True,encoding='utf-8')
 (RECORDS/'queue-final-verification.log').write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
 if run.returncode:raise RuntimeError('Final media verification failed; consult queue-final-verification.log')
 missing=sum(not bool(x.get('local_file')) for x in records)
 publish('complete' if not missing else 'finished with unavailable files',message='All original images downloaded and checked.' if not missing else f'{missing} source originals remain unavailable; consult original-images.csv.')
except Exception as error:
 publish('paused with error',message=str(error));print(traceback.format_exc(),flush=True)
finally:
 if LOCK.exists():LOCK.unlink()
