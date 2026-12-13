import json
from pathlib import Path
from download_full_media import save_records
R=Path(__file__).resolve().parent/'output'/'download-records'
merged={}
for name in ['videos-first-seven','videos-batch-8','videos-batch-9-11']:
 p=R/(name+'.json')
 if p.exists():
  for x in json.loads(p.read_text(encoding='utf-8')):merged[x['id']]=x
rows=[merged[k] for k in sorted(merged)]
save_records('videos',rows)
print('Merged video results:',len(rows),'saved:',sum(bool(x.get('local_file')) for x in rows))
