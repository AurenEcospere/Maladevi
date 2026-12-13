import requests,json,re,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from pypdf import PdfReader
P=Path(__file__).resolve().parent/'output'/'research'
P.mkdir(parents=True,exist_ok=True)
S=requests.Session(); S.headers['User-Agent']='MaladeviHeritageResearch/1.0 (public heritage source catalogue)'
docs={
 'gwalior-report-27330':'https://ignca.gov.in/Asi_data/27330.pdf',
 'gwalior-plate-10079':'https://ignca.gov.in/Asi_data/10079.pdf',
 'asi-1991-92':'https://www.asiaurangabadcircle.com/assets/files/publications/1991-1992.pdf',
 'asi-protected-monuments':'https://asi.nic.in/pdf/CPM_List.pdf',
 'gwalior-report-1284':'https://ignca.gov.in/Asi_data/1284.pdf'}
def grab(item):
 name,url=item
 try:
  r=S.get(url,timeout=50);r.raise_for_status()
  (P/(name+'.pdf')).write_bytes(r.content)
  rd=PdfReader(P/(name+'.pdf'))
  hits=[]
  for i,p in enumerate(rd.pages):
   t=p.extract_text() or ''
   if i<3 or re.search('maladevi|mala devi|gyaraspur',t,re.I): hits.append('PDF PAGE '+str(i+1)+'\n'+t)
  txt='\n\n'.join(hits);(P/(name+'.txt')).write_text(txt,encoding='utf-8')
  return {'name':name,'status':'downloaded','pages':len(rd.pages),'text_excerpt':txt[:1800]}
 except Exception as e:return {'name':name,'status':str(e)}
with ThreadPoolExecutor(max_workers=3) as pool:
 for result in pool.map(grab,docs.items()):print(json.dumps(result,ensure_ascii=False),flush=True)

hits={}
for query in ['Maladevi','"Mala De" "Gyaraspur"','"Mala Devi" "Gyaraspur"']:
 try:
  d=S.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',list='search',srsearch=query,srnamespace=6,srlimit=100,format='json'),timeout=40).json()
  for x in d.get('query',{}).get('search',[]):hits[x['pageid']]=x
 except Exception as e:print('SEARCH FAILED',query,str(e))
(P/'commons_supplemental_search.json').write_text(json.dumps(list(hits.values()),ensure_ascii=False,indent=2),encoding='utf-8')
existing={r['pageid'] for r in json.loads((P.parent/'images.json').read_text(encoding='utf-8'))}
print('ADDITIONAL COMMONS HITS',json.dumps([x for k,x in hits.items() if k not in existing],ensure_ascii=False))
