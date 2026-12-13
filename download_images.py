import json, requests, time, csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parent/'output'
IMG=ROOT/'images'; IMG.mkdir(exist_ok=True)
THUMB=ROOT/'thumbnails'; THUMB.mkdir(exist_ok=True)
rows=json.loads((ROOT/'images.json').read_text(encoding='utf-8'))
def one(row):
    ext=Path(row['title']).suffix.lower()
    target=IMG/(row['id']+ext)
    row['local_file']='images/'+target.name
    row['local_thumbnail']='thumbnails/'+row['id']+'.jpg'
    try:
        if not target.exists() or target.stat().st_size!=row['bytes']:
            for n in range(4):
                r=requests.get(row['original_url'],headers={'User-Agent':'MaladeviHeritageResearch/1.0 (public heritage source catalogue)'},timeout=90)
                if r.status_code==200:
                    target.write_bytes(r.content); break
                if r.status_code==429:
                    time.sleep(min(int(r.headers.get('Retry-After','15')),60)); continue
                time.sleep(3*(n+1))
            else: raise RuntimeError('HTTP '+str(r.status_code))
        with Image.open(target) as im:
            im=ImageOps.exif_transpose(im); im.thumbnail((640,480)); im.convert('RGB').save(ROOT/row['local_thumbnail'],quality=82)
        row['download_status']='downloaded and image decoded'
    except Exception as e: row['download_status']='FAILED: '+str(e)
    return row
with ThreadPoolExecutor(max_workers=3) as pool:
    futures=[pool.submit(one,r) for r in rows]
    for i,f in enumerate(as_completed(futures),1):
        r=f.result()
        if i%20==0 or r['download_status'].startswith('FAILED'): print(i,r['id'],r['download_status'],flush=True)
(ROOT/'images.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
keys=list(dict.fromkeys(k for row in rows for k in row))
with (ROOT/'image-catalogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
print('FINISHED',sum(r['download_status'].startswith('downloaded') for r in rows),'/',len(rows),flush=True)
