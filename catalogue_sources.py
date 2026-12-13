import requests,json,csv,re
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
O=Path(__file__).resolve().parent/'output';R=O/'research'
S=requests.Session();S.headers['User-Agent']='MaladeviHeritageResearch/1.0 (public heritage source catalogue)'
sources=[
 ('MP Tourism','https://www.mptourism.com/mala-devi-temple-gyaraspur-vidisha-ancient-heritage-madhya-pradesh.html','Official article dated 28 August 2025. Public viewing; reuse terms must be checked.'),
 ('Vidisha district administration','https://vidisha.nic.in/en/','Official homepage includes temple photographs; distinguish these from other district monuments.'),
 ('Puratattva','https://puratattva.in/gyaraspur-a-heritage-of-excellence/','Architecture and historic photo reproductions. Contains other Gyaraspur monuments too.'),
 ('Bhopali','https://bhopali.in/en/explore/journal/gyaraspur/','Published 15 June 2026; author states photographs were taken 19 January 2025. Copyright Manish Mahadware / bhopali.in.'),
 ('Team G Square','https://www.teamgsquare.com/2017/03/mp-diaries-maladevi-temple-gyaraspur.html','First-person photo essay dated 15 March 2017; site history assertions require independent checks.'),
 ('Presstalk India','https://presstalkin.wordpress.com/2021/01/30/the-temple-in-the-hill-gyaraspur/','Photo essay dated 30 January 2021.'),
 ('Hindu Temples of India','https://hindutemples-india.blogspot.com/2021/06/mala-devi-temple-gyaraspur-madhya-pradesh.html','Several exterior and interior views; image filenames are not verified capture dates.'),
 ('Bhopal Orbit','https://www.bhopalorbit.com/temples/maladevi-temple-at-gyaraspur/maladevi-temple-at-gyaraspur.html','Temple photo-gallery page; individual photo provenance may be incomplete.'),
 ('A Mukherjee World','https://amukherjeeworld.net/anamika/world_view/vidisha_gyaraspur3.html','Travel photographs; no established capture date in this inventory.'),
 ('Local Guides 2025','https://www.localguidesconnect.com/t/mala-devi-temple-gyaraspur-about-to-extinct/478558','Post dated 10 May 2025; useful condition account, not an engineering inspection.'),
 ('Local Guides 2020','https://www.localguidesconnect.com/t/maladevi-temple-fading-heritage/310987','Public user photo account; historical assertions are secondary.'),
 ('Sahasa','https://sahasa.org/2021/10/01/maladevi-temple-maladevi-jain-temple-gyaraspur-tehsil-vidisha-district-madhya-pradesh/','Dated 1 October 2021. Image provenance is not securely established by the page.'),
 ('Tripadvisor Gyaraspur','https://www.tripadvisor.in/Attraction_Review-g2285446-d3913296-Reviews-Maladevi_Temple-Gyaraspur_Vidisha_District_Madhya_Pradesh.html','Traveller photographs; public viewing does not grant redistribution rights.'),
 ('Tripadvisor Vidisha','https://www.tripadvisor.es/Attraction_Review-g2182707-d3705910-Reviews-Maladevi_Temple-Vidisha_Vidisha_District_Madhya_Pradesh.html','Second location listing; may duplicate photographs in other listings.'),
 ('NativePlanet','https://www.nativeplanet.com/vidisha/attractions/maladevi-temple/','Additional sightseeing/photo listing; verify original attribution before reuse.'),
 ('TempleSocial','https://templesocial.in/place/maladevi-temple-qrTFG','Community contributions; mixed names may include unrelated temples. Verify each photograph visually.')]
def scrape(item):
 name,url,note=item
 out=dict(publisher=name,url=url,note=note,retrieved='2026-10-27',status='',candidate_image_count=0)
 try:
  r=S.get(url,timeout=30);out['status']='HTTP '+str(r.status_code)
  if r.status_code!=200:return out,[]
  r.encoding=r.apparent_encoding if r.encoding=='ISO-8859-1' else r.encoding
  soup=BeautifulSoup(r.text,'html.parser')
  (R/(re.sub(r'[^a-z0-9]+','-',name.lower())+'.html')).write_text(r.text,encoding='utf-8')
  candidates=[];seen=set()
  for img in soup.find_all('img'):
   src=img.get('data-src') or img.get('src') or ''
   alt=img.get('alt','')
   if not src or src.startswith('data:'):continue
   # These are page-image candidates, not a claim every image depicts this temple.
   if not re.search('mala|gyaraspur',src+' '+alt,re.I) and name not in ['Hindu Temples of India','Team G Square','Presstalk India','A Mukherjee World']:continue
   full=urljoin(url,src)
   if full in seen:continue
   seen.add(full)
   candidates.append(dict(publisher=name,source_page=url,image_url=full,caption=alt,review_status='candidate from temple-related page; check visually',rights='not established; link only',retrieved='2026-10-27'))
  out['candidate_image_count']=len(candidates)
  return out,candidates
 except Exception as e:out['status']=str(e);return out,[]
pages=[];photos=[]
with ThreadPoolExecutor(max_workers=4) as pool:
 for p,im in pool.map(scrape,sources):pages.append(p);photos+=im
(O/'external-photo-sources.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
with (O/'external-image-candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(photos[0]) if photos else []);w.writeheader();w.writerows(photos)
historic=[]
for n,title,record,dup in [
 (1311,'Top of shikhara','041-003135055','040-003137779'),
 (1312,'Entrance porch and sculptured columns','041-003135056','040-003137780'),
 (1313,'Base, wall sculpture and porches','041-003135057','040-003137781'),
 (1314,'Base, wall sculpture and porches: second view','041-003135058','040-003137782')]:
 historic.append(dict(id='HIST-'+str(n),title=title,creator='Joseph Daviditch Melik Beglar',date='circa 1871-1872',shelfmark=f'Photo 1002/26({n})',source_page='https://searcharchives.bl.uk/catalog/'+record,duplicate_shelfmark=f'Photo 1003({n})',duplicate_page='https://searcharchives.bl.uk/catalog/'+dup,status='catalogue record; online image availability is limited',note='Duplicate series records must not be counted as additional camera views.'))
(O/'historic-photographs.json').write_text(json.dumps(historic,ensure_ascii=False,indent=2),encoding='utf-8')
videos=[
 ('eapOsO8omZE','Maladevi Temple, Gyaraspur, Madhya Pradesh','Hidden Heritage','2009-10-30','Early public video record; useful for historical comparison.'),
 ('mNZ8fkY1890','Temple of Maladevi Gyaraspur MP - part 1','BUNDELI MUSIC STUDIO','2020-08-13','Hindi visit video; temple-specific title.'),
 ('vIkN500MyXE','Temple of Maladevi Gyaraspur; Bajra Math Gyaraspur Vidisha','','','Includes neighbouring Bajramath; keep sites distinct.'),
 ('WZY2Oz0hhck','Mala Devi ka mandir; Mala Devi temple Gyaraspur','Vishal vlogs','','Visit/vlog source; search-indexed record.'),
 ('9d-MDK07q0o','Gyaraspur Trip; Maladevi Mandir; Bajra Math; Vlog 9','','','Multi-monument itinerary, not solely Maladevi.'),
 ('XZKvokPZk1A','Maladevi Temple II Gyaraspur Vidisha II','','','Hindi temple visit; search-indexed record.'),
 ('NDv2m1VB1vo','The Maladevi temple situated in Gyaraspur | Madhya Pradesh','Travelwithabhay','2024-11-07','Short travel-format presentation.'),
 ('czSbq1cW6VA','Maladevi Temple Gyaraspur | Maladevi Mandir Gyaraspur','Village Insight','','History/travel presentation. Description calls it eighth-century; do not adopt that date without evidence.'),
 ('b4O2rwOUd-I','Maladevi Temple Vidisha MP; 1000-year-old temple','Village Insight (description association; channel not independently confirmed)','','Recent indexed Hindi history/travel presentation.'),
 ('JVzRUhxRIcM','Maladevi Temple clip embedded in Bhopali Gyaraspur article','','','Video ID recovered from the publisher thumbnail. Exact YouTube title and playback unverified.')]
vr=[]
for i,(vid,title,author,date,note) in enumerate(videos,1):
 vr.append(dict(id=f'VID-{i:02d}',title=title,creator=author,published_date=date,url='https://www.youtube.com/watch?v='+vid,scope=note,verification='search-indexed metadata; playback not verified' if i<10 else 'publisher thumbnail reference; playback not verified',rights='linked only; no video file downloaded',retrieved='2026-10-27'))
vr.append(dict(id='VID-11',title='MP tourist-circuit discussion mentioning Maladevi Temple',creator='',published_date='',url='https://www.dailymotion.com/video/xbhouei',scope='Regional context only; transcript mentions Gyaraspur and Maladevi at about 02:06-02:19. Not a dedicated site tour.',verification='search-indexed transcript; playback not verified',rights='linked only; no video file downloaded',retrieved='2026-10-27'))
(O/'videos.json').write_text(json.dumps(vr,ensure_ascii=False,indent=2),encoding='utf-8')
with (O/'video-catalogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(vr[0]));w.writeheader();w.writerows(vr)
print(json.dumps({'external_source_pages':len(pages),'external_image_candidates':len(photos),'historic_distinct_views':len(historic),'video_records':len(vr),'page_status':[(p['publisher'],p['status']) for p in pages]},ensure_ascii=False),flush=True)
