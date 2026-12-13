import json,requests,io,hashlib,shutil
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).resolve().parent;O=B/'output';R=O/'download-records';T=B/'tmp/puratattva-review';T.mkdir(parents=True,exist_ok=True)
a=json.loads((B/'tmp/puratattva-temple-images.json').read_text(encoding='utf-8'))[:13]
soup=BeautifulSoup((O/'research/puratattva.html').read_text(encoding='utf-8'),'html.parser')
for im in soup.find_all('img'):
 url=im.get('src','')
 if 'ogimages.bl.uk' not in url:continue
 fig=im.find_parent('figure');cap=fig.find('figcaption') if fig else None;caption=cap.get_text(' ',strip=True) if cap else ''
 if 'Mala De' in caption:a.append(dict(url=url,caption=caption))
def one(t):
 i,x=t;x=dict(x);x['id']='PUR-'+str(i).zfill(3);x.update(publisher='Puratattva / attributed photo source',source_page='https://puratattva.in/gyaraspur-a-heritage-of-excellence/',download_url=x['url'],status='',local_file='',resolution_note='File as embedded by the publisher; camera or archival master resolution unknown.',rights='Source rights retained; see original publisher and attributed source.')
 try:
  r=requests.get(x['url'],headers={'User-Agent':'MaladeviHeritageResearch/1.0 (public heritage media archive)'},timeout=(10,25));r.raise_for_status()
  with Image.open(io.BytesIO(r.content)) as im:x['width'],x['height']=im.size;ext='.'+(im.format or 'jpg').lower().replace('jpeg','jpg');im.verify()
  p=T/(x['id']+ext);p.write_bytes(r.content);x.update(status='downloaded for visual review',review_file=str(p),bytes=len(r.content),sha1=hashlib.sha1(r.content).hexdigest())
 except Exception as e:x.update(status='unavailable',detail=str(e))
 return x
out=[]
with ThreadPoolExecutor(max_workers=2) as pool:
 for x in pool.map(one,enumerate(a,1)):out.append(x);print(x['id'],x['status'],x.get('width'),x.get('height'),flush=True)
(R/'puratattva-files-review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
ok=[x for x in out if x.get('review_file')];sheet=Image.new('RGB',(1200,((len(ok)+3)//4)*240),'#ddd');draw=ImageDraw.Draw(sheet)
for i,x in enumerate(ok):
 with Image.open(x['review_file']) as im:im=ImageOps.exif_transpose(im);im.thumbnail((290,210));sheet.paste(im,((i%4)*300,(i//4)*240+24))
 draw.text(((i%4)*300+4,(i//4)*240+4),x['id'],fill='black')
if ok:sheet.save(T/'contact.jpg')
print('PURATATTVA_FILES_SAVED_FOR_REVIEW',len(ok),flush=True)
