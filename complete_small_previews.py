from pathlib import Path
import json,requests,csv,time,io
from PIL import Image
O=Path(__file__).resolve().parent/'output'
a=json.loads((O/'images.json').read_text(encoding='utf-8'))
missing=[x for x in a if not x.get('local_preview')]
s=requests.Session();s.headers['User-Agent']='MaladeviHeritageResearch/1.0 (public heritage source catalogue)'
r=s.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',pageids='|'.join(str(x['pageid']) for x in missing),prop='imageinfo',iiprop='url',iiurlwidth=330,format='json'),timeout=45);r.raise_for_status()
pages=r.json()['query']['pages']
for x in missing:
 url=pages[str(x['pageid'])]['imageinfo'][0].get('thumburl','');x['small_preview_url']=url
 if '/thumb/' not in url:continue
 try:
  r=s.get(url,timeout=25)
  if r.status_code==429:print('thumbnail rate limit, stopping');break
  r.raise_for_status()
  im=Image.open(io.BytesIO(r.content));im.convert('RGB').save(O/'thumbnails'/(x['id']+'.jpg'),quality=90)
  x['local_preview']='thumbnails/'+x['id']+'.jpg';x['download_status']='small preview saved; original linked'
  print(x['id'],'saved',flush=True)
 except Exception as e:print(x['id'],str(e),flush=True)
 time.sleep(.5)
(O/'images.json').write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf-8')
keys=list(dict.fromkeys(k for row in a for k in row))
with (O/'image-catalogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(a)
print('TOTAL SAVED',sum(bool(x.get('local_preview')) for x in a))
