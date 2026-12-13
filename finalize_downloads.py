import json,csv,hashlib,subprocess,html
from pathlib import Path
from PIL import Image
from urllib.parse import quote

BASE=Path(__file__).resolve().parent
O=BASE/'output';R=O/'download-records'
def records(name):
 p=R/(name+'.json')
 return json.loads(p.read_text(encoding='utf-8')) if p.exists() else []
ir=records('original-images');vr=records('videos')
pr=records('publisher-images');psaved=[x for x in pr if x.get('local_file')]
allimages=json.loads((O/'images.json').read_text(encoding='utf-8'))
allvideos=json.loads((O/'videos.json').read_text(encoding='utf-8'))
image_by_id={x['id']:x for x in allimages};video_by_id={x['id']:x for x in allvideos}
errors=[];isaved=[];vsaved=[]
for x in ir:
 if not x.get('local_file'):continue
 p=O/x['local_file'];expected=image_by_id[x['id']]
 try:
  digest=hashlib.sha1(p.read_bytes()).hexdigest()
  with Image.open(p) as im:
   dimensions=im.size;im.verify()
  assert digest==expected['sha1'],'SHA1 differs'
  assert p.stat().st_size==expected['bytes'],'file size differs'
  assert dimensions==(expected['width'],expected['height']),'pixel dimensions differ'
  isaved.append(x)
 except Exception as e:errors.append(x['id']+': '+str(e))
for x in vr:
 if not x.get('local_file'):continue
 p=O/x['local_file']
 try:
  for offset in [[],['-sseof','-2']]:
   check=subprocess.run(['C:/ffmpeg/bin/ffmpeg.exe','-v','error',*offset,'-i',str(p),'-t','2','-f','null','-'],capture_output=True,text=True,timeout=90)
   assert check.returncode==0,'video decode smoke check failed: '+check.stderr[:250]
  vsaved.append(x)
 except Exception as e:errors.append(x['id']+': '+str(e))

savedids={x['id'] for x in isaved};savedvids={x['id'] for x in vsaved}
summary=dict(images_catalogued=len(allimages),original_images_downloaded_and_verified=len(isaved),original_image_bytes=sum((O/x['local_file']).stat().st_size for x in isaved),additional_publisher_files=len(psaved),publisher_image_bytes=sum((O/x['local_file']).stat().st_size for x in psaved),videos_catalogued=len(allvideos),videos_downloaded_and_verified=len(vsaved),video_bytes=sum((O/x['local_file']).stat().st_size for x in vsaved),missing_images=[x['id'] for x in allimages if x['id'] not in savedids],missing_videos=[x['id'] for x in allvideos if x['id'] not in savedvids],validation_errors=errors,verification='Images: original byte count, SHA1, dimensions, image decode. Videos: streams/container plus first and last two seconds decoded.',scope='The 199 catalogued Commons images and 11 catalogued video references. Additional publisher-offered files are counted separately; camera-master resolution is unknown. Unavailable archival scans are not counted as originals.')
(R/'download-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
combined=ir+vr
failed=[x for x in combined if not x.get('local_file')]
if failed:
 keys=list(dict.fromkeys(k for x in failed for k in x))
 with (R/'unavailable-downloads.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(failed)

e=html.escape
def local_link(rel,label):return '<a href="'+quote(rel.replace('\\','/'),safe='/')+'">'+e(label)+'</a>'
style='body{font:16px/1.6 system-ui,sans-serif;background:#f6f4ee;color:#253639;margin:auto;max-width:1100px;padding:28px}h1,h2,a{color:#165759}table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:left;padding:12px;border-bottom:1px solid #cbd6cf;vertical-align:top;overflow-wrap:anywhere}.note{background:#e2ece4;padding:18px;border-radius:8px}@media(max-width:600px){body{padding:14px}table{font-size:12px}td,th{padding:6px}}'
body=['<h1>Maladevi Temple: original media downloads</h1>','<p>'+local_link('original-download-progress.html','LIVE ORIGINAL-IMAGE QUEUE PROGRESS')+'</p>',f'<p class="note"><b>{len(isaved)} / {len(allimages)} original images verified</b> | <b>{len(vsaved)} / {len(allvideos)} videos saved and verified</b><br>Images: '+str(round(summary['original_image_bytes']/1e6,1))+' MB. Videos: '+str(round(summary['video_bytes']/1e6,1))+' MB.</p>','<p>Original image bytes have been checked against Commons file hashes, original dimensions and sizes. Videos retain the best available source streams selected by the downloader, with no quality-reducing re-encoding. They are saved in Matroska (.mkv) containers where merging separate audio and video was needed. A compatible local media player is required.</p>','<p>'+local_link('download-records/original-images.csv','Image download manifest')+' | '+local_link('download-records/videos.csv','Video download manifest')+' | '+local_link('media-catalogue.html','Research catalogue')+'</p>','<h2>Images</h2><table><tr><th>File / source</th><th>Original pixels</th><th>Status</th></tr>']
for x in ir:
 link=local_link(x['local_file'],x['id']+' - '+x['title']) if x.get('local_file') else e(x['id']+' - '+x['title'])
 body.append('<tr><td>'+link+'<br><a href="'+e(x['source_page'])+'">Original publisher and attribution</a><br>'+e(x['creator'])+' | '+e(x['license'])+'</td><td>'+str(x['width'])+' x '+str(x['height'])+'</td><td>'+e(x['status'])+'</td></tr>')
body.append('</table><h2>Additional publisher-offered images</h2><p>'+str(len(psaved))+' relevant files were saved without local resizing, using larger publisher links where offered. Camera-master resolution is unknown. These are counted separately from the 199 Commons original targets.</p><table><tr><th>File / source</th><th>Pixels</th></tr>')
for x in psaved:
 body.append('<tr><td>'+local_link(x['local_file'],x['id']+' - '+x['publisher'])+'<br><a href="'+e(x['source_page'])+'">Publisher page</a></td><td>'+str(x['width'])+' x '+str(x['height'])+'</td></tr>')
body.append('</table><h2>Videos</h2><table><tr><th>File / source</th><th>Details</th><th>Status</th></tr>')
for x in vr:
 link=local_link(x['local_file'],x['id']+' - '+x.get('actual_title',x['catalogue_title'])) if x.get('local_file') else e(x['id']+' - '+x['catalogue_title'])
 details=f"{x.get('width','')} x {x.get('height','')} | {x.get('duration_seconds','')} seconds"
 body.append('<tr><td>'+link+'<br><a href="'+e(x['source_url'])+'">Original video page</a><br>'+e(video_by_id[x['id']]['scope'])+'</td><td>'+e(details)+'</td><td>'+e(x['status'])+('<br>'+e(x['detail']) if x['detail'] else '')+'</td></tr>')
body+=['</table><p>Source credits and licences remain with their creators. Downloading a public file does not itself grant permission to republish it.</p>']
(O/'download-status.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Maladevi Temple - Downloaded Originals</title><style>'+style+'</style>'+''.join(body)+'</html>',encoding='utf-8')
(O/'DOWNLOADS-READ-ME.txt').write_text(f'''MALADEVI TEMPLE - ORIGINAL MEDIA DOWNLOADS

Folders:
full-resolution-images/ : {len(isaved)} Commons originals, unresized and hash verified.
full-resolution-images/publisher-files/ : {len(psaved)} additional publisher-offered files.
  These are unresized downloads; camera-master resolution is not established.
videos/ : {len(vsaved)} completed video containers with audio where available.
download-records/ : source links, credits, licences, exact results and errors.

Open download-status.html for clickable file links and download statuses.
Open original-download-progress.html for live local queue progress.
Original full-resolution images: {len(isaved)}/{len(allimages)}.
Videos downloaded and verified: {len(vsaved)}/{len(allvideos)}.

The earlier PDF, preview catalogue and ZIP describe the initial research snapshot.
This status page and manifests describe the later original-media download run.
No existing preview images or research evidence were replaced.
Additional uncurated external candidates and unavailable historical scans are not
included in the 199 Commons-image target.

Missing image IDs: {', '.join(summary['missing_images']) or 'none'}
Missing video IDs: {', '.join(summary['missing_videos']) or 'none'}
Validation errors: {json.dumps(errors)}
''',encoding='utf-8')
print(json.dumps(summary,indent=2))
