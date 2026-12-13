import requests,json,csv,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parent/'output'
T=ROOT/'thumbnails';T.mkdir(exist_ok=True)
S=requests.Session();S.headers['User-Agent']='MaladeviHeritageResearch/1.0 (public heritage source catalogue)'
rows=json.loads((ROOT/'images.json').read_text(encoding='utf-8'))
if not any(x['pageid']==201302012 for x in rows):
 d=S.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',pageids='201302012',prop='imageinfo',iiprop='url|size|mime|extmetadata|sha1|timestamp',iiurlwidth=960,format='json'),timeout=45).json()
 p=d['query']['pages']['201302012'];v=p['imageinfo'][0];m=v.get('extmetadata',{})
 import re
 val=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip()
 rows.append(dict(id='IMG-199',title=p['title'][5:],pageid=p['pageid'],source_page=v['descriptionurl'],original_url=v['url'],preview_url=v.get('thumburl',''),width=v['width'],height=v['height'],bytes=v['size'],mime=v['mime'],sha1=v.get('sha1',''),creator=val('Artist'),credit=val('Credit'),license=val('LicenseShortName'),license_url=val('LicenseUrl'),copyrighted=val('Copyrighted'),attribution_required=val('AttributionRequired'),capture_date=val('DateTimeOriginal') or val('DateTime'),upload_timestamp=v.get('timestamp',''),description=val('ImageDescription'),retrieved='2026-10-27',download_status='not attempted'))
def one(row):
 target=T/(row['id']+'.jpg');orig=ROOT/'images'/(row['id']+Path(row['title']).suffix.lower())
 row['local_original']='images/'+orig.name if orig.exists() else ''
 row['local_preview']=''
 try:
  if not target.exists():
   if orig.exists():
    im=Image.open(orig)
   else:
    # The CDN explicitly recommends standard thumbnail sizes instead of bulk originals.
    url=row.get('preview_url','')
    if not url or '/thumb/' not in url:
     row['download_status']='linked only; no separate standard thumbnail';return row
    r=S.get(url,timeout=25)
    if r.status_code!=200:
     row['download_status']='linked only; thumbnail HTTP '+str(r.status_code);return row
    import io
    im=Image.open(io.BytesIO(r.content))
   im=ImageOps.exif_transpose(im);im.thumbnail((960,960));im.convert('RGB').save(target,quality=90)
  with Image.open(target) as im:im.verify()
  row['local_preview']='thumbnails/'+target.name
  row['download_status']='original and preview saved' if orig.exists() else 'preview saved; original linked'
 except Exception as e:row['download_status']='linked only; '+str(e)
 time.sleep(.35)
 return row
with ThreadPoolExecutor(max_workers=2) as pool:
 for i,f in enumerate(as_completed([pool.submit(one,row) for row in rows]),1):
  f.result()
  if i%25==0:print('Previews processed',i,'/',len(rows),flush=True)
keys=list(dict.fromkeys(k for row in rows for k in row))
(ROOT/'images.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
with (ROOT/'image-catalogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
print('PREVIEWS',sum(bool(x.get('local_preview')) for x in rows),'TOTAL',len(rows),'ORIGINALS',sum(bool(x.get('local_original')) for x in rows),flush=True)
