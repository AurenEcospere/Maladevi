import json,csv,shutil,re
from pathlib import Path
B=Path(__file__).resolve().parent;O=B/'output';R=O/'download-records';dest=O/'full-resolution-images'/'publisher-files';dest.mkdir(parents=True,exist_ok=True)
rows=json.loads((R/'publisher-files-review.json').read_text(encoding='utf-8'))
if (R/'puratattva-files-review.json').exists():rows+=json.loads((R/'puratattva-files-review.json').read_text(encoding='utf-8'))
excluded={'PUB-055':'Car/roadside travel photo, not a temple view.','PUB-103':'Hindola Torana, a separate Gyaraspur monument.'}
for x in rows:
 if not x.get('review_file'):continue
 if x['id'] in excluded:x.update(status='excluded after visual review',detail=excluded[x['id']]);continue
 src=Path(x['review_file']);slug=re.sub(r'[^a-zA-Z0-9]+','-',x['publisher']).strip('-');p=dest/(x['id']+' - '+slug+src.suffix)
 shutil.copy2(src,p)
 x.update(status='saved publisher-offered file; visual relevance checked',local_file=str(p.relative_to(O)))
(R/'publisher-images.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
keys=list(dict.fromkeys(k for row in rows for k in row if k!='review_file'))
with (R/'publisher-images.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader();w.writerows(rows)
(dest/'READ-ME.txt').write_text('''ADDITIONAL PUBLISHER-OFFERED IMAGE FILES
These are the largest linked image files offered on the collected publisher pages
where such links were present; otherwise the published image file was saved.
No local resizing or upscaling was applied. Camera-master resolution is unknown.
These supplement, but do not replace, the 199 Commons original-image targets.
Visually checked for Maladevi Temple, its carvings/signage or the immediate setting.
Source pages, direct file links, dimensions and copyright notes are recorded in
../../download-records/publisher-images.csv and publisher-images.json.
''',encoding='utf-8')
print('Accepted publisher images',sum(bool(x.get('local_file')) for x in rows))
