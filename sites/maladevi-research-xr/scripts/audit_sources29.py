from pathlib import Path
import csv,json,struct,gzip
from PIL import Image
app=Path(__file__).resolve().parents[1]
root=app.parents[1]
dest=root/'output/web-hostinger-release/v29a'
dest.mkdir(exist_ok=True,parents=True)
def table(name,head,rows):
 with (dest/name).open('w',encoding='utf8',newline='') as f:
  writer=csv.writer(f);writer.writerow(head);writer.writerows(rows)
rows=[]
for folder in (app/'public/assets',app/'public/cdn/quest/textures',root/'output/blender-reconstruction/assets',root/'output/full-resolution-images'):
 for p in sorted(folder.rglob('*')):
  if p.suffix.lower() not in ('.png','.jpg','.jpeg','.tif','.webp'):continue
  with Image.open(p) as im:w,h=im.size
  rows.append([str(p.relative_to(root)),w,h,p.stat().st_size,'native 8K size' if min(w,h)>=8192 else 'below 8K', 'viewer' if app in p.parents else 'source only'])
table('texture-inventory.csv',['path','width','height','bytes','dimensions','scope'],rows)
print(len(rows),'files',sum(r[4]=='native 8K size' for r in rows),'at 8192 square or larger')
d=app/'public/assets/timeline-v2/architecture'
rows=[]
for f in sorted((d/'components').glob('*.mxr.gz')):
 with gzip.open(f) as stream:
  magic,n,m=struct.unpack('<4sII',stream.read(12))
 rows.append([f.name,n,m//3])
table('component-inventory.csv',['base file','vertices','triangles before runtime changes'],rows)
print('base triangles',sum(r[2] for r in rows),'across eras')
