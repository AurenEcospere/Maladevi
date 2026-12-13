import requests, json, csv, re, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'
OUT.mkdir(exist_ok=True)
RAW=OUT/'research'; RAW.mkdir(exist_ok=True)
S=requests.Session()
S.headers['User-Agent']='MaladeviHeritageResearch/1.0 (public heritage source catalogue)'
API='https://commons.wikimedia.org/w/api.php'
def get(params):
    for n in range(4):
        r=S.get(API,params=dict(params,format='json'),timeout=60)
        if r.status_code==200: return r.json()
        time.sleep(2+n*3)
    r.raise_for_status()
def clean(s): return re.sub('<[^>]+>','',s or '').strip()

members=[]; extra={}
while True:
    data=get(dict(action='query',list='categorymembers',cmtitle='Category:Maladevi Temple, Gyaraspur',cmlimit=500,**extra))
    members+=data['query']['categorymembers']
    if 'continue' not in data: break
    extra=data['continue']
files=[x for x in members if x['ns']==6]
allpages=[]
for start in range(0,len(files),50):
    d=get(dict(action='query',pageids='|'.join(str(x['pageid']) for x in files[start:start+50]),prop='imageinfo',iiprop='url|size|mime|extmetadata|sha1|timestamp',iiurlwidth=960))
    allpages+=list(d['query']['pages'].values())
(RAW/'commons_metadata_raw.json').write_text(json.dumps(allpages,ensure_ascii=False,indent=2),encoding='utf-8')
rows=[]
for i,p in enumerate(sorted(allpages,key=lambda x:x['title']),1):
    info=p['imageinfo'][0]; m=info.get('extmetadata',{})
    val=lambda k:clean(m.get(k,{}).get('value',''))
    rows.append(dict(id=f'IMG-{i:03d}',title=p['title'][5:],pageid=p['pageid'],source_page=info['descriptionurl'],original_url=info['url'],preview_url=info.get('thumburl',''),width=info['width'],height=info['height'],bytes=info['size'],mime=info['mime'],sha1=info.get('sha1',''),creator=val('Artist'),credit=val('Credit'),license=val('LicenseShortName'),license_url=val('LicenseUrl'),copyrighted=val('Copyrighted'),attribution_required=val('AttributionRequired'),capture_date=val('DateTimeOriginal') or val('DateTime'),upload_timestamp=info.get('timestamp',''),description=val('ImageDescription'),retrieved='2026-10-27',download_status='not attempted'))
(OUT/'images.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'image-catalogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(json.dumps({'files':len(rows),'total_original_MB':round(sum(x['bytes'] for x in rows)/1e6,1),'licenses':sorted(set(x['license'] for x in rows)),'subcategories':[x for x in members if x['ns']==14],'earliest_dates':sorted(set(x['capture_date'] for x in rows))[:15]},ensure_ascii=False))
