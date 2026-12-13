import csv,json,requests,re,hashlib,time,io
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from bs4 import BeautifulSoup
from PIL import Image,ImageOps,ImageDraw
from concurrent.futures import ThreadPoolExecutor

B=Path(__file__).resolve().parent;O=B/'output';T=B/'tmp/publisher-review';T.mkdir(parents=True,exist_ok=True)
rows=list(csv.DictReader((O/'external-image-candidates.csv').open(encoding='utf-8-sig')))
selected=[0,2,4,5,6,7,8,10,*range(28,36),*range(53,61),*range(63,71),*range(89,99),102,103]
def one(i):
 x=dict(rows[i]);x['id']=f'PUB-{i+1:03d}';url=x['image_url'];name=re.sub(r'[^a-z0-9]+','-',x['publisher'].lower())
 source=O/'research'/(name+'.html')
 if source.exists():
  soup=BeautifulSoup(source.read_text(encoding='utf-8'),'html.parser')
  for im in soup.find_all('img'):
   src=urljoin(x['source_page'],im.get('data-src') or im.get('src') or '')
   if src!=url:continue
   a=im.find_parent('a',href=True)
   if a:
    href=urljoin(x['source_page'],a['href'])
    if re.search(r'\.(?:jpe?g|png|webp)(?:\?|$)',href,re.I) and 'upload.wikimedia.org' not in href:url=href
   break
 x.update(download_url=url,status='',local_file='',resolution_note='Largest linked file offered by publisher where present; camera-master resolution is not independently established.',rights='Source copyright retained. No republication licence established.')
 try:
  r=requests.get(url,headers={'User-Agent':'MaladeviHeritageResearch/1.0 (public heritage media archive)'},timeout=40);r.raise_for_status()
  with Image.open(io.BytesIO(r.content)) as im:
   x['width'],x['height']=im.size;ext='.'+(im.format or 'jpg').lower().replace('jpeg','jpg');im.verify()
  p=T/(x['id']+ext);p.write_bytes(r.content)
  x.update(status='downloaded for visual review',review_file=str(p),bytes=len(r.content),sha1=hashlib.sha1(r.content).hexdigest())
 except Exception as e:x.update(status='unavailable',detail=str(e))
 return x
result=[]
with ThreadPoolExecutor(max_workers=3) as pool:
 for x in pool.map(one,selected):
  result.append(x);print(x['id'],x['status'],x.get('width'),x.get('height'),flush=True)
(O/'download-records'/'publisher-files-review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
ok=[x for x in result if x.get('review_file')]
s=Image.new('RGB',(1500,((len(ok)+4)//5)*200),'#dedede');draw=ImageDraw.Draw(s)
for i,x in enumerate(ok):
 with Image.open(x['review_file']) as im:
  im=ImageOps.exif_transpose(im);im.thumbnail((290,170));s.paste(im,((i%5)*300,(i//5)*200+23))
 draw.text(((i%5)*300+5,(i//5)*200+4),x['id']+' '+x['publisher'][:25],fill='black')
s.save(T/'contact.jpg');print('PUBLISHER REVIEW FILES',len(ok),flush=True)
