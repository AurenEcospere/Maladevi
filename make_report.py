import json,csv,re,html,hashlib,zipfile,collections
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image,Table,TableStyle,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.utils import ImageReader

BASE=Path(__file__).resolve().parent; O=BASE/'output'; P=O/'pdf';P.mkdir(exist_ok=True)
images=json.loads((O/'images.json').read_text(encoding='utf-8'))
videos=json.loads((O/'videos.json').read_text(encoding='utf-8'))
external=json.loads((O/'external-photo-sources.json').read_text(encoding='utf-8'))
historic=json.loads((O/'historic-photographs.json').read_text(encoding='utf-8'))
previews=sum(bool(x.get('local_preview')) for x in images)

refs=[
 ('S01','Madhya Pradesh Tourism, Mala Devi Temple, Gyaraspur, Vidisha (28 August 2025)','https://www.mptourism.com/mala-devi-temple-gyaraspur-vidisha-ancient-heritage-madhya-pradesh.html','Official tourism interpretation; read in full. Not a conservation condition survey.'),
 ('S02','Krishna Deva, Mala Devi Temple at Gyaraspur (1968), Golden Jubilee Volume, pp. 260-269','https://jainqq.org/booktext/Maladevi_Temple_of_Gyaraspur/250205','Specialist architectural and iconographic study, accessible as digitised text and illustrated pages.'),
 ('S03','Archaeological Survey of India, Centrally Protected Monuments/Sites list','https://asi.nic.in/pdf/CPM_List.pdf','Downloaded and searched. Printed p. 54: Bhopal Circle, item 177, Maladevi Temple, Gyaraspur, Vidisha.'),
 ('S04','British Library, Photo 1002/26(1311), shikhara, circa 1871-1872','https://searcharchives.bl.uk/catalog/041-003135055','Catalogue record by Joseph Daviditch Melik Beglar. Record access does not guarantee an available scan.'),
 ('S05','British Library, Photo 1002/26(1312), entrance porch, circa 1871-1872','https://searcharchives.bl.uk/catalog/041-003135056','Catalogue record; duplicate series Photo 1003(1312).'),
 ('S06','British Library, Photo 1002/26(1314), base and sculpture, circa 1871-1872','https://searcharchives.bl.uk/catalog/041-003135058','Catalogue record; duplicate series Photo 1003(1314).'),
 ('S07','ASI, Indian Archaeology 1991-92 - A Review (published 1996), printed p. 169, item 104','https://www.asiaurangabadcircle.com/assets/files/publications/1991-1992.pdf','Downloaded; relevant text verified on PDF page 177. A historical work report, not a present-day inspection.'),
 ('S08','Saurabh Saxena, Gyaraspur - A Heritage of Excellence, Puratattva','https://puratattva.in/gyaraspur-a-heritage-of-excellence/','Detailed secondary synthesis with historical images and scholarly references. Used to identify debates; not a substitute for reading every cited original.'),
 ('S09','IGNCA, Malwa - Gyaraspur, Amitesh Kumar','https://ignca.gov.in/coilnet/mw044.htm','Institutional Hindi cultural account; contains a later Malavadeva attribution and conversion account that conflict with other interpretations.'),
 ('S10','Richard Salomon, British Museum Stone Inscription of the Tripuri Kalacuri Prince Valleka (1996), Indo-Iranian Journal 39(2), pp. 133-161','https://www.jstor.org/stable/24662062','Bibliographic record verified. Full article was not accessible in this session; its Maladevi connection is discussed through S08. DOI: 10.1163/000000096790084999.'),
 ('S11','Arjun Kumar, Gyaraspur a small town which takes you back in time, The Economic Times','https://economictimes.indiatimes.com/magazines/travel/gyaraspur-a-small-town-which-takes-you-back-in-time/articleshow/10422912.cms','Page displays last updated 20 October 2011. Some derivative bibliographies say 2010. Reports conservation in the 1930s.'),
 ('S12','Team G Square, MP Diaries - Maladevi Temple (15 March 2017)','https://www.teamgsquare.com/2017/03/mp-diaries-maladevi-temple-gyaraspur.html','First-person visit and photo essay; reports restricted entry.'),
 ('S13','Lakshmi Subramanian, Maladevi Temple, Sahasa (1 October 2021)','https://sahasa.org/2021/10/01/maladevi-temple-maladevi-jain-temple-gyaraspur-tehsil-vidisha-district-madhya-pradesh/','Secondary travel/architecture account. Access restrictions and collapse claims are dated reports, not independently diagnosed here.'),
 ('S14','rizbab28, Mala Devi Temple Gyaraspur about to Extinct, Local Guides Connect (10 May 2025)','https://www.localguidesconnect.com/t/mala-devi-temple-gyaraspur-about-to-extinct/478558','Visitor report describing steel ropes and jacks. Does not establish imminent collapse scientifically.'),
 ('S15','Times of India, Team of MP universities to commence virtual tour using AI and ARVR (22 November 2024)','https://timesofindia.indiatimes.com/city/bhopal/experience-indias-temples-virtually-with-ai-arvr-technology/articleshow/115540004.cms','Contemporary news of project approval and proposed features. Launch/completion not established.'),
 ('S16','IIT Indore, Annual Report 2024-25, printed p. 39','https://iiti.ac.in/administration_docs/reports_admin/Annual%20Report/24-25_eng.pdf','Search index supplies institutional text about a Maladevi mixed-reality/metaverse initiative; direct PDF retrieval returned 404. Evidence limited to indexed excerpt.'),
 ('S17','Manish Mahadware, Gyaraspur - A Temple Hill Day Trip from Bhopal (15 June 2026)','https://bhopali.in/en/explore/journal/gyaraspur/','Author states original photography dates to 19 January 2025. Publication date is not the photo capture date. Copyright reserved.'),
 ('S18','Wikimedia Commons, Maladevi Temple, Gyaraspur category','https://commons.wikimedia.org/wiki/Category:Maladevi_Temple,_Gyaraspur','Live MediaWiki API returned 198 files; one additional ceiling photograph was found by search. Per-file attribution and licence stored in image-catalogue.csv.'),
 ('S19','Wikipedia, Maladevi Temple','https://en.wikipedia.org/wiki/Maladevi_Temple','Orientation source for coordinates and common Adinatha attribution; conflicting historical statements are not treated as proof.'),
 ('S20','Vidisha district administration homepage','https://vidisha.nic.in/en/','Official public image source; includes multiple district monuments.'),
 ('S21','Saurabh Saxena, The sculptural marvels of MP\'s Gyaraspur (29 April 2022)','https://www.newindianexpress.com/opinions/2022/apr/29/the-sculptural-marvels-of-mps-gyaraspur-2447824.html','Published heritage interpretation, useful companion to S08.'),
 ('S22','British Museum, object 1872,0701.65','https://www.britishmuseum.org/collection/object/A_1872-0701-65','Sulochana object link discovered through S08; direct museum page blocked (403). Exact temple provenance not verified here.'),
 ('S23','Klaus Bruhn, A Vegetable Motif in Central Indian Art, bibliographic supplement','https://www.herenow4u.net/index.php?id=86570','Lists Maladevi illustrations in Gwalior annual reports 1935/36 and 1936/37. Bibliographic lead, not a verified scan download.'),
 ('S24','British Library, Photo 1003(1313), circa 1871-1872','https://searcharchives.bl.uk/catalog/040-003137781','Fourth historic view, base/wall sculpture. The record marks digital images currently unavailable.')]
refs.append(('S25','Photographed temple information board, Commons IMG-124 (metadata date 2 October 2016)','https://commons.wikimedia.org/wiki/File:Maladevi_mandir_gysraspur_vidisha_(1).jpg','Direct visual reading of the photograph: the board identifies a Jain temple and assigns it to around the ninth century. Photographer Swapnil.Karambelkar, CC BY-SA 4.0. Historical photograph of signage, not a current access notice.'))
refs_by_id={r[0]:r for r in refs}

# Content is intentionally explicit about the difference between records, interpretations and current inspection.
sections=[
 ('1. The place and what can be established',[
 ('p','The temple is Maladevi at Gyaraspur, Vidisha district, Madhya Pradesh. It stands on a hillside terrace. MP Tourism dates it to the late ninth century and describes an east-facing shrine incorporating a natural cavern. Its August 2025 account gives approximate distances of 38 km from Vidisha railway station and 102 km from Bhopal airport. [S01]'),
 ('p','For map identification, the commonly published position is approximately 23.6589 N, 78.1136 E. Listings often associate the shrine with Adinatha, the first Jain Tirthankara. That present-day naming should be distinguished from identifying the original patron, original principal image, or every sculpture currently at the site. [S19]'),
 ('p','ASI lists Maladevi Temple at Gyaraspur, Vidisha, among its centrally protected monuments under Bhopal Circle. The temple therefore has documented national protection. The familiar N-MP-283 identifier appears in the Commons monument category. Do not confuse this identifier with item 177 in the current circle list; these are different numbering systems. [S03, S18]'),
 ('p','Why it matters: the surviving fabric lets us study how a sacred building was fitted to difficult ground and how architecture, images and natural rock worked together. Its wider setting is equally important. Gyaraspur contains Hindu, Jain and Buddhist remains; evidence for religious diversity in the settlement does not itself prove that this individual building changed religions three times. [S09; interpretation]'),
 ('h','Reading the evidence'),
 ('p','This report gives the greatest weight to official monument records, dated archival catalogue entries and the ASI work report. Specialist studies help interpret the building. Visitor accounts provide dated observations, while social and video sources are discovery material. Where a primary document could not be opened, that limitation is stated. The research cutoff is 27 October 2026; no site visit or structural inspection was carried out.')]),
 ('2. A chronology from the early temple to the present',[
 ('table',[
 ['Period','What the evidence supports'],
 ['Late 9th century CE','Working construction date used by MP Tourism and specialist interpretations. A precise dedication day or year is not established. [S01, S08]'],
 ['Before the 1870s','The retrieved material does not provide an uninterrupted account of patrons, ritual use, repairs or damage. Absence from this file is a research gap, not proof of abandonment.'],
 ['Circa 1871-1872','Beglar photographs document the tower, porch and sculptural base. British Library records identify the photographer and approximate dates. [S04-S06, S24]'],
 ['1880','Cunningham\'s Report of Tours in Bundelkhand and Malwa, vol. X, is a key early descriptive reference, identified through the bibliography in S08. Full original not checked here.'],
 ['1930s','A later travel account reports Gwalior State repairs, including two extra supports for the mandapa roof. Exact work dates require the original state reports. [S11]'],
 ['1968','Krishna Deva\'s illustrated architectural and sculpture study appeared in the Shri Mahavira Jaina Vidyalaya Golden Jubilee Volume. [S02]'],
 ['1991-1992','ASI records completed realignment of approach steps and stone pitching of the path. Installation of pipe railings remained in progress in that reporting year. [S07]'],
 ['1996','Salomon published his study of the Valleka inscription. Its proposed connection to Maladevi requires careful qualification. [S10; see section 4]'],
 ['2009-2024','Public videos and visitor photographs provide successive modern records. An upload date alone does not prove the filming date. [Video catalogue]'],
 ['22 November 2024','News reported approval for an AI/ARVR virtual-heritage project involving VIT Bhopal, DAVV and IIT Indore. [S15]'],
 ['2025-2026','Institutional indexed material and tourism coverage show continuing interest. Photographs, visitor reports and project announcements are different kinds of evidence. [S01, S14, S16-S18]']]),
 ('p','Important date correction: the Economic Times page currently displays 20 October 2011, although some derivative references list 2010. This report follows the page date. Similarly, the Bhopali article was published in June 2026 but says its photographs were made in January 2025. [S11, S17]')]),
 ('3. How the architecture works',[
 ('p','Krishna Deva describes a partly rock-cut, partly structural temple on a substantial terrace supported by a retaining wall. Its sequence is entrance porch, pillared hall, vestibule and sanctum, with an ambulatory around the sanctuary. The curving tower is capped by an amalaka and kalasha. Projecting balconies, relief panels, miniature shrine forms and repeated arch motifs articulate the exterior. [S02]'),
 ('table',[
 ['Term','Plain meaning and what to look for'],
 ['Ardha-mandapa','Entrance porch: the transition between the outdoor approach and the enclosed shrine.'],
 ['Mandapa','Pillared hall used as the principal gathering and approach space.'],
 ['Antarala','Short vestibule linking the hall and sanctuary.'],
 ['Garbha-griha','The inner sanctuary or sacred core.'],
 ['Sandhara','A temple plan incorporating an ambulatory around the sanctuary. A planned passage need not be fully walkable today.'],
 ['Shikhara','The tower over the sanctuary; its silhouette is a major identification feature.'],
 ['Amalaka / kalasha','The ribbed disc and pot-like finial associated with the top of many North Indian towers.'],
 ['Pancha-ratha','Five principal vertical offsets/projections in the relevant architectural plan or elevation.']]),
 ('p','MP Tourism explains that the natural cavern was incorporated rather than the entire monument being excavated from a single mass of rock. Its account describes the tower as pancha-ratha. Accordingly, calling Maladevi simply a cave temple loses the importance of its built masonry. [S01]'),
 ('h','What the photographs can reveal'),
 ('p','For study, begin with an overall view, then trace the junction between natural rock and fitted blocks. Compare the balconies, pillar profiles and horizontal mouldings. A tight sculpture crop can show details clearly while concealing the image\'s original position, so retain both close and contextual views. A photograph alone cannot establish load-bearing capacity, hidden cracks or the date of a repair. These are interpretive limits, not evidence of a particular defect.')]),
 ('4. Religious identity, patronage and inscriptions',[
 ('p','The strongest current official interpretation is Jain: MP Tourism\'s 2025 account rejects the older conversion theory and identifies the shrine as Jain from its conception. This is a modern interpretive position, not a newly recovered dated foundation charter. [S01]'),
 ('p','A photographed information board provides an additional check: IMG-124, dated 2 October 2016 in its metadata, identifies the monument as a Jain temple and places it around the ninth century. The board supports that broad identification, but does not name a founder or independently settle the debate about earliest dedication. [S25; direct visual reading]'),
 ('p','An older institutional Hindi account hosted by IGNCA attributes the temple to Malavadeva, links him to the Paramara lineage, and describes a goddess shrine later occupied by Jain images. That account conflicts with the usual late-ninth-century dating and with the Jain-origin interpretation. It is preserved here as evidence of a published tradition, not adopted as the verified foundation history. [S09]'),
 ('p','Puratattva argues that the integrated Jain sculptural programme makes an originally Jain shrine more plausible. It also notes that the historical meaning of the name Mala De/Mala Devi is uncertain. A goddess figure or a modern place-name alone is insufficient to establish an original Hindu dedication. [S08]'),
 ('h','The Valleka inscription: what should not be overstated'),
 ('p','Salomon\'s 1996 article concerns a British Museum stone inscription of the Tripuri Kalachuri prince Valleka. According to the detailed discussion in Puratattva, its Gyaraspur provenance and religious content led Salomon to propose a possible connection with Maladevi. That discussion explicitly treats the connection as a hypothesis needing a physical fit and further investigation. It is unsafe to convert this into the assertion that an identified foundation stone proves Valleka built this exact temple in a specific year. The full Salomon article was not accessible here. [S08, S10]'),
 ('p','Patronage, artistic style and original dedication are separate questions. A building can use an architectural idiom associated with one regional power while its sponsor belongs to another family or community. A style label therefore cannot, by itself, prove who commissioned a building. [Analytical caution]'),
 ('p','No verified evidence was located for a named architect, construction budget, exact foundation date, continuous priestly succession, a specific destructive invasion, or a securely dated religious conversion. Such details should remain unknown until inscriptions or reliable archival records establish them.')]),
 ('5. Sculpture and how to identify it',[
 ('p','Deva records Chakreshvari riding Garuda, seated Jinas, Ambika with a child, serpent-associated Dharanendra and Padmavati, and a wider range of attendant deities. He also describes river goddesses Ganga and Yamuna at doorway bases and elaborate bands framing the entrances. Several identifications are tentative because arms, attributes or mounts are damaged. Preserve his uncertainty rather than replacing every question mark with a definitive label. [S02]'),
 ('table',[
 ['Visual clue','Interpretive value'],
 ['A Jina/Tirthankara figure','Identifies an enlightened teacher in Jain imagery; an individual name usually requires an emblem, inscription or other specific evidence.'],
 ['Garuda-mounted goddess','Chakreshvari is a central identification in the scholarly account. Do not identify a goddess from the mount alone when the carving is incomplete. [S02]'],
 ['Female figure with child','An important clue for Ambika when supported by the surrounding iconography. [S02]'],
 ['Serpent canopy','Useful when studying Dharanendra and Padmavati; record pose, attributes and context as well. [S02]'],
 ['River goddesses at a doorway','Part of a broadly shared architectural vocabulary; their presence alone does not decide the shrine\'s original affiliation. [S02; interpretation]']]),
 ('p','For a reliable sculpture record, note the exact wall, level, niche and orientation; photograph the full panel and details; distinguish inscriptions on the object from a modern caption; and mark uncertainty openly. The media catalogue preserves publisher captions as source metadata, not authenticated identifications. Many views repeat the same architectural feature.'),
 ('p','A British Museum object link for a goddess called Sulochana appears in the secondary literature. Its direct record was inaccessible (403), so this package does not claim that its original position in Maladevi has been verified. It remains a research lead. [S22]')]),
 ('6. Conservation, access and the present condition record',[
 ('p','The most precise conservation evidence retrieved is ASI\'s 1991-92 report: step realignment and protective stone pitching of the approach were completed, while pipe handrails were being installed. The stated purposes included reducing soil erosion and making visitor movement safer. These statements describe work in that reporting period; they do not confirm the condition of the same features in 2026. [S07]'),
 ('p','Team G Square reported restricted entry during its 2017 visit. Sahasa\'s 2021 account says the circumambulatory route was inaccessible and entry restricted, with damage involving the sanctuary. A May 2025 Local Guides post describes steel ropes and jacks supporting the upper structure. These are dated public observations, not a present-day engineering diagnosis. [S12-S14]'),
 ('p','The photo metadata now provides a further recent reference: IMG-001, IMG-002 and the supplemental ceiling image IMG-199 are dated 8 October 2026 by their Commons contributor metadata. IMG-001, visually inspected for this report, shows elaborate exterior carving, a projecting opening and weathered stone surfaces. The date is contributor-supplied; neither metadata nor this image proves the current stability of the whole monument. [S18; direct visual observation]'),
 ('h','Digital heritage: reported project, unverified public launch'),
 ('p','The Times of India reported a two-year project grant of Rs 43.28 lakh on 22 November 2024, naming researchers from VIT Bhopal, DAVV and IIT Indore. Planned features included detailed 3D documentation and an immersive virtual visit. These are reported project aims. The indexed IIT Indore Annual Report 2024-25 also mentions a Maladevi experience using explainable AI and mixed reality; direct download of that report failed. No functioning official public tour was verified in this research. [S15, S16]'),
 ('h','What remains unknown today'),
 ('p','No current signed condition survey, repair tender completion certificate, authoritative daily opening schedule, interior-access notice, or dated 2026 ritual calendar was retrieved. Follow current onsite restrictions. Exterior photographs should not be used to promise unrestricted sanctuary access or to declare the building safe or about to collapse. A useful next investigation would request ASI\'s latest condition record, repair history and visitor-access instructions.')]),
 ('7. The public image and video collection',[
 ('p',f'This package indexes {len(images)} Commons image files: all 198 files returned by the main temple category at retrieval, plus a ceiling photograph found outside it. It also records four distinct nineteenth-century camera views through British Library references, 16 further public photo-source pages, 105 external image candidates and 11 video links. These numbers describe this documented search, not every file ever uploaded to the internet.'),
 ('p',f'{previews} local viewing copies were saved, and two full-resolution originals are included. The other original-resolution files remain linked. Wikimedia\'s original-file server returned HTTP 429 and explicitly recommended standard thumbnails; the collection therefore uses its standard thumbnail route for viewing copies. Each row records its actual download status. A file is never labelled downloaded when only its URL was collected.'),
 ('p','Open media-catalogue.html for searchable image cards, creator and licence filters, original-file links, historic records, video links and additional source pages. The CSV and JSON files preserve titles, source pages, dimensions, capture-date fields, upload timestamps and available attribution details. Captions may contain errors; the catalogue does not certify every identification.'),
 ('p','Capture dates and upload dates are separate fields. The Commons metadata ranges from photographs labelled 1999 to photographs dated October 2026. Earlier views are represented by the British Library records. The Photo 1003 series duplicates Photo 1002 holdings and is not counted as extra camera views. Some British Library digital images are explicitly unavailable. [S04-S06, S18, S24]'),
 ('h','Rights and completeness'),
 ('p','The Commons files carry public-domain, CC BY 4.0 or CC BY-SA 4.0 designations in their metadata. Keep the supplied attribution and source links, and follow the actual licence for reuse. Other galleries and videos are linked for public viewing; no general permission to rehost them is implied. Exact duplicates and repeated views must be distinguished from separate archival records.'),
 ('p','The 105 external candidates are an uncurated discovery appendix. They may include other Gyaraspur monuments, surrounding scenery, duplicate images, thumbnails or page decorations. They are not added to the 199 temple-category/search image count. Social platforms, private groups, unindexed uploads, deleted items and changing search results prevent a defensible claim of internet-wide completeness.')]),
 ('8. Video register',[
 ('p','Nine entries below were located through public search metadata, one temple clip through a publisher\'s thumbnail reference, and one regional discussion through an indexed transcript. Playback, complete visual coverage, duration and narration accuracy were not verified. Videos are linked rather than downloaded. Unknown publication dates are deliberately left blank in the CSV.'),
 *[('p',f"<b>{v['id']}: {escape(v['title'])}</b><br/>{escape(v['creator'] or 'Creator not verified')}{' | '+v['published_date'] if v['published_date'] else ''}<br/>{escape(v['scope'])}<br/><link href=\"{escape(v['url'])}\" color=\"#23686a\">Open original video</link>") for v in videos]
 ]),
 ('9. Visiting and the remaining research questions',[
 ('p','Use Gyaraspur as the destination, rather than searching only for Mala Devi: similarly named temples elsewhere can contaminate both directions and history. A map pin is included in the HTML report. Plan around daylight and confirm access locally; the retrieved material does not establish an official current ticket price, daily timetable or unrestricted interior access.'),
 ('p','The Bhopali account provides a recent published day-trip description, but its stated visit was in January 2025. It is useful for the approach and landscape, while its travel time and access observations remain specific to that visit. [S17]'),
 ('h','Nearby context'),
 ('p','For comparison, keep separate records for Athakhambha, Bajramath, Hindola Torana/Chaukhamba and the Buddhist stupa. ASI lists the principal Gyaraspur protected monuments separately. Pictures of those buildings should not be relabelled Maladevi simply because they appear in a Gyaraspur travel album. [S03]'),
 ('h','Priority work that would deepen the history'),
 ('p','1. Obtain the full Valleka paper and the museum inscription record, then establish whether a measured or documented physical association with the temple exists.'),
 ('p','2. Consult the Gwalior archaeology annual reports around the 1930s and the early ASI Western Circle reports. Verify repairs from their original descriptions and plates rather than an undated web summary.'),
 ('p','3. Obtain usable scans of Beglar\'s four views and compare them with matched present-day camera positions. Distinguish old damage, later support work and purely photographic differences.'),
 ('p','4. Request current ASI conservation and access records, and establish whether the digital-heritage project has a publicly released, authoritative version.'),
 ('p','5. Record local oral traditions and religious practice with named informants and dates. Keep oral history alongside the archaeological record, with clear attribution and without inventing a continuous narrative for undocumented centuries.'),
 ('h','Research limits'),
 ('p','This is a public-source desk report. It includes no excavation, stone analysis, original inscription reading, measured architectural survey, interview or site visit. It does not reproduce an entire copyrighted publication or download platform videos. Report text, media indexes and source-access notes were checked locally; current conditions at the monument were not independently inspected.')])]

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyResearch',fontName='Helvetica',fontSize=10,leading=14.5,textColor=colors.HexColor('#253639'),spaceAfter=9))
styles.add(ParagraphStyle(name='ResearchH1',fontName='Helvetica-Bold',fontSize=20,leading=24,textColor=colors.HexColor('#165759'),spaceAfter=16))
styles.add(ParagraphStyle(name='ResearchH2',fontName='Helvetica-Bold',fontSize=12,leading=16,textColor=colors.HexColor('#875831'),spaceBefore=10,spaceAfter=7))
styles.add(ParagraphStyle(name='SmallResearch',fontName='Helvetica',fontSize=8,leading=11,spaceAfter=6))
styles.add(ParagraphStyle(name='VideoResearch',fontName='Helvetica',fontSize=9,leading=11,spaceAfter=7))
styles.add(ParagraphStyle(name='TableResearch',fontName='Helvetica',fontSize=9,leading=12))
styles.add(ParagraphStyle(name='CoverTitle',fontName='Helvetica-Bold',fontSize=34,leading=37,textColor=colors.HexColor('#165759'),spaceAfter=12))

def norm(s):
 for a,b in [('–','-'),('—','-'),('‑','-'),('’',"'"),('‘',"'"),('“','"'),('”','"'),('\u00a0',' ')]:s=s.replace(a,b)
 return s
def para(s,sty='BodyResearch'):return Paragraph(norm(s),styles[sty])
def tab(rows):
 cells=[[para(escape(norm(str(c))),'TableResearch') for c in row] for row in rows]
 t=Table(cells,colWidths=[125,366],repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcebe7')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#d7dcd9')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f7f7f2'),colors.white])]))
 return t
story=[]
story.append(para('MALADEVI<br/>TEMPLE','CoverTitle'))
story.append(para('Gyaraspur, Vidisha district, Madhya Pradesh','ResearchH2'))
story.append(para('History, architecture, conservation and a public media catalogue<br/>Research cutoff: 27 October 2026'))
cover=O/'thumbnails'/'IMG-114.jpg'
if cover.exists():
 im=ImageReader(str(cover));iw,ih=im.getSize();w=491;h=w*ih/iw
 if h>330:h=330;w=h*iw/ih
 story.append(Image(str(cover),width=w,height=h,hAlign='LEFT'))
 story.append(para('IMG-114: 03Ani03, <i>Maladevi Temple 04</i>, metadata date 2 October 2020. CC BY-SA 4.0. Resized viewing copy. Source and licence links: image-catalogue.csv.','SmallResearch'))
story.append(Spacer(1,8))
story.append(para(f'<b>{len(images)} image records | {previews} saved viewing copies | 11 video links</b><br/>Four historic photographic views | 16 additional photo-source pages'))
story.append(para('The collection is broad but cannot establish that every public image or video on the internet has been found. Claims about uncertain origins and current access are marked explicitly.','SmallResearch'))
for title,blocks in sections:
 story.append(PageBreak());story.append(para(title,'ResearchH1'))
 for kind,content in blocks:
  if kind=='table':story.append(tab(content));story.append(Spacer(1,10))
  elif kind=='h':story.append(para(content,'ResearchH2'))
  else:story.append(para(content,'VideoResearch' if title.startswith('8.') else 'BodyResearch'))
story.append(PageBreak());story.append(para('Sources and access notes','ResearchH1'))
story.append(para('Bracketed source numbers in the text refer to these entries. All web sources were searched or accessed for this report on 27 October 2026. Retrieval results are evidence of this session only.','SmallResearch'))
for sid,title,url,note in refs:
 story.append(KeepTogether([para(f'<b>{sid} - {escape(title)}</b>','SmallResearch'),para(escape(note),'SmallResearch'),para(f'<link href="{escape(url)}" color="#23686a">{escape(url)}</link>','SmallResearch'),Spacer(1,7)]))

def footer(c,d):
 c.setStrokeColor(colors.HexColor('#c8d7d3'));c.line(52,42,543,42)
 c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#536767'))
 c.drawString(52,28,'MALADEVI TEMPLE | PUBLIC-SOURCE RESEARCH | 27 OCT 2026');c.drawRightString(543,28,str(d.page))
doc=SimpleDocTemplate(str(P/'Maladevi-Temple-Detailed-Report.pdf'),pagesize=(595.28,841.89),rightMargin=52,leftMargin=52,topMargin=48,bottomMargin=57,title='Maladevi Temple, Gyaraspur - Detailed Research Report',author='Public-source research prepared with Codex')
doc.build(story,onFirstPage=footer,onLaterPages=footer)

css='''body{margin:0;background:#f6f4ee;color:#253639;font:16px/1.65 system-ui,sans-serif}main{max-width:1050px;margin:auto;padding:32px 24px}h1,h2{color:#165759;line-height:1.15}h1{font-size:48px}h2{font-size:28px;margin-top:50px}h3{color:#875831}a{color:#165759;text-underline-offset:3px}header{border-bottom:1px solid #c8d7d3;padding-bottom:24px}.tag{font-size:13px;text-transform:uppercase;letter-spacing:.14em}.notice{padding:18px;background:#e5ece5;border-radius:10px}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #d1d8d3}tr:first-child{background:#dcebe7;font-weight:bold}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(245px,1fr));gap:18px}.card{background:white;border:1px solid #d7dcd9;border-radius:10px;padding:14px;overflow:hidden}.card img{width:100%;height:220px;object-fit:contain;background:#eee}.card h3{font-size:16px;overflow-wrap:anywhere}.meta{font-size:13px;color:#506368;overflow-wrap:anywhere}nav{display:flex;gap:18px;flex-wrap:wrap;margin:22px 0}input,select,button{font:inherit;padding:10px;border:1px solid #b3c4be;border-radius:6px;background:white}button{color:#165759;cursor:pointer}.controls{position:sticky;top:0;background:#f6f4ee;padding:14px 0;z-index:2;display:flex;gap:10px;flex-wrap:wrap}.controls input{flex:1;min-width:180px}.links{display:flex;gap:14px;flex-wrap:wrap}section{scroll-margin-top:130px}.hero{max-width:100%;height:400px;object-fit:contain;background:#e4e4da}.ref{margin-bottom:20px;overflow-wrap:anywhere}@media(max-width:600px){main{padding:20px 14px}h1{font-size:36px}td,th{padding:8px}table{font-size:14px}.hero{height:280px}.controls{position:static}}'''
def webtext(text):
 text=norm(text).replace('<br/>','<br>')
 text=re.sub(r'<link href="([^"]+)" color="#[^"]+">(.*?)</link>',r'<a href="\1">\2</a>',text)
 text=re.sub(r'\[(S\d\d)\]',r'<a href="#\1">[\1]</a>',text)
 return text
body=['<header><p class="tag">Gyaraspur / Vidisha / Madhya Pradesh</p><h1>Maladevi Temple</h1><p>History, architecture, conservation and public media research. Cutoff: 27 October 2026.</p><nav><a href="pdf/Maladevi-Temple-Detailed-Report.pdf">Download PDF report</a><a href="media-catalogue.html">Open image and video catalogue</a><a href="image-catalogue.csv">Image CSV</a><a href="video-catalogue.csv">Video CSV</a><a href="https://www.google.com/maps/search/?api=1&query=23.6589,78.1136">Map location</a></nav></header>']
for title,blocks in sections:
 body.append('<section><h2>'+escape(title)+'</h2>')
 for kind,content in blocks:
  if kind=='table':body.append('<table>'+''.join('<tr>'+''.join('<td>'+escape(norm(str(c)))+'</td>' for c in row)+'</tr>' for row in content)+'</table>')
  else:body.append(('<h3>' if kind=='h' else '<p>')+webtext(content)+('</h3>' if kind=='h' else '</p>'))
 body.append('</section>')
body.append('<h2>Sources and access notes</h2>')
for sid,title,url,note in refs:body.append(f'<div class="ref" id="{sid}"><b>{sid}: {escape(title)}</b><br>{escape(note)}<br><a href="{escape(url)}">{escape(url)}</a></div>')
reporthtml='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Maladevi Temple - Detailed Report</title><style>'+css+'</style><main>'+''.join(body)+'</main></html>'
(O/'Maladevi-Temple-Detailed-Report.html').write_text(reporthtml,encoding='utf-8')

cards=[]
for x in images:
 data=(x['title']+' '+x['creator']+' '+x['capture_date']+' '+x['id']).lower()
 pic=f'<img loading="lazy" src="{escape(x["local_preview"])}" alt="{escape(x["title"])}">' if x.get('local_preview') else '<div class="notice">Viewing copy unavailable locally. Open the source page.</div>'
 cards.append(f'<article class="card" data-search="{escape(data)}" data-license="{escape(x["license"])}">{pic}<h3>{x["id"]} - {escape(x["title"])}</h3><p class="meta">Creator: {escape(x["creator"])}<br>Date field: {escape(x["capture_date"])}<br>{x["width"]} x {x["height"]} original pixels<br>{escape(x["license"])}<br>{escape(x["download_status"])}</p><p class="links"><a href="{escape(x["source_page"])}" target="_blank" rel="noopener">Source and attribution</a><a href="{escape(x["original_url"])}" target="_blank" rel="noopener">Full-size original</a>'+ (f'<a href="{escape(x["license_url"])}" target="_blank" rel="noopener">Licence</a>' if x['license_url'] else '')+'</p></article>')
gallery=['<header><p class="tag">Public media catalogue / 27 October 2026</p><h1>Maladevi Temple: images and videos</h1>',f'<p>{len(images)} Commons image records | {previews} local viewing copies | 11 video links | four historic views</p>','<nav><a href="Maladevi-Temple-Detailed-Report.html">Read detailed report</a><a href="pdf/Maladevi-Temple-Detailed-Report.pdf">PDF report</a><a href="image-catalogue.csv">Image CSV</a><a href="video-catalogue.csv">Video CSV</a><a href="external-image-candidates.csv">External image candidates CSV</a></nav><p class="notice">Broad public-source inventory, not an exhaustive internet archive. Original images retain their creators\' licences. Saved viewing copies are resized JPEGs. Video playback and every sculpture identification have not been verified.</p><nav><a href="#images">Images</a><a href="#history">Historic photographs</a><a href="#videos">Videos</a><a href="#more">Additional galleries</a></nav></header>','<section id="images"><h2>Commons images</h2><div class="controls"><input id="search" type="search" aria-label="Search image titles, creators, dates or IDs" placeholder="Search title, creator, date or image ID"><select id="license" aria-label="Filter by licence"><option value="">All licences</option>']
gallery+=['<option>'+escape(v)+'</option>' for v in sorted(set(x['license'] for x in images))]
gallery+=['</select><button id="reset" type="button">Reset filters</button><span id="count" role="status" aria-live="polite"></span></div><div class="grid">'+''.join(cards)+'</div></section>','<section id="history"><h2>Historic photographic records, circa 1871-1872</h2><p>Four camera views by Joseph Daviditch Melik Beglar. The duplicate series is linked separately and not counted as extra views. Archive catalogue records may be available even when their digital photographs are unavailable.</p><div class="grid">']
for x in historic:gallery.append(f'<article class="card"><h3>{escape(x["title"])}</h3><p>{escape(x["shelfmark"])}<br>{escape(x["date"])}</p><p class="links"><a href="{x["source_page"]}">Main record</a><a href="{x["duplicate_page"]}">Duplicate-series record</a></p><p class="meta">{escape(x["status"])}</p></article>')
gallery+=['</div></section><section id="videos"><h2>Video links</h2><p>Nine search-indexed temple/itinerary videos, one publisher-referenced temple clip, and one regional context video. Playback has not been verified.</p><div class="grid">']
for v in videos:gallery.append(f'<article class="card"><h3>{v["id"]} - {escape(v["title"])}</h3><p class="meta">{escape(v["creator"] or "Creator not verified")}<br>{escape(v["published_date"] or "Publication date not verified")}</p><p>{escape(v["scope"])}</p><p class="meta">{escape(v["verification"])}</p><a href="{v["url"]}" target="_blank" rel="noopener">Open video</a></article>')
gallery+=['</div></section><section id="more"><h2>Additional public photo-source pages</h2><p>The external CSV contains 105 image candidates, not 105 additional authenticated temple photographs. Candidate pages include other monuments and duplicates. Access status below records the response during collection.</p>']
for x in external:gallery.append(f'<article class="card"><h3><a href="{escape(x["url"])}">{escape(x["publisher"])}</a></h3><p>{escape(x["note"])}</p><p class="meta">{escape(x["status"])} | {x["candidate_image_count"]} image candidates</p></article>')
gallery+=['</section>']
js='''const search=document.querySelector('#search'),lic=document.querySelector('#license'),cards=[...document.querySelectorAll('[data-search]')],count=document.querySelector('#count');function filter(){let n=0;for(const c of cards){const show=c.dataset.search.includes(search.value.toLowerCase())&&(!lic.value||lic.value===c.dataset.license);c.hidden=!show;if(show)n++}count.textContent=n+' of '+cards.length+' images'}search.addEventListener('input',filter);lic.addEventListener('change',filter);document.querySelector('#reset').addEventListener('click',()=>{search.value='';lic.value='';filter();search.focus()});filter();'''
(O/'media-catalogue.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Maladevi Temple - Public Media Catalogue</title><style>'+css+'</style><main>'+''.join(gallery)+'</main><script>'+js+'</script></html>',encoding='utf-8')
(O/'sources.json').write_text(json.dumps([dict(id=a,title=b,url=c,access_note=d) for a,b,c,d in refs],ensure_ascii=False,indent=2),encoding='utf-8')
summary=dict(research_cutoff='2026-10-27',commons_category_files=198,supplemental_commons_files=1,total_commons_files=len(images),local_viewing_copies=previews,local_originals=sum(bool(x.get('local_original')) for x in images),video_records=len(videos),video_playback_verified=False,historic_distinct_views=4,external_source_pages=16,external_image_candidates=105,commons_original_bytes=sum(x['bytes'] for x in images),licenses=dict(collections.Counter(x['license'] for x in images)),unique_sha1=len(set(x['sha1'] for x in images)))
(O/'collection-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
(O/'READ-ME.txt').write_text(f'''MALADEVI TEMPLE, GYARASPUR - RESEARCH PACKAGE
Research cutoff: 27 October 2026

START HERE
Maladevi-Temple-Detailed-Report.html - readable report with source links.
pdf/Maladevi-Temple-Detailed-Report.pdf - printable detailed report.
media-catalogue.html - searchable image/video catalogue, runs locally.

COLLECTION
{len(images)} Commons files indexed, {previews} local viewing copies, two originals.
11 video records: nine search-indexed, one publisher reference, one context video.
Four distinct British Library historic views, not downloaded scans.
16 external source pages; 105 uncurated external image candidates.

CSV files open in a spreadsheet. JSON preserves structured source metadata.
Keep thumbnails/, images/ and the HTML files together when moving the folder.
Viewing copies are resized JPEGs, not full-resolution originals.
Original-file links and per-file licences are in image-catalogue.csv.
Video playback was not verified; no video files were downloaded.
External image candidates may include other monuments and duplicates.
This is a documented broad search, not a claim to all media on the internet.
No current onsite condition inspection or official opening-time verification.
research/ contains original public-source metadata, page evidence and two
downloaded ASI PDFs. Source access failures are recorded in the report.
''',encoding='utf-8')
(O/'research-checklist.txt').write_text('''COMPLETED
[x] Identify the Gyaraspur hill temple and distinguish similarly named sites.
[x] Inventory the whole live Commons category plus supplemental search result.
[x] Preserve source links, creators, rights, dates and download status.
[x] Provide public video references and historical photo catalogue records.
[x] Explain architecture, sculpture, chronology and competing origin theories.
[x] Verify ASI protection and 1991-92 conservation report text.
[x] Separate 2024 project reporting from a verified public virtual-tour launch.
[x] Produce PDF, HTML report, searchable catalogue and CSV/JSON indexes.

UNVERIFIED / PENDING EXTERNAL EVIDENCE
[ ] Internet-wide media completeness (cannot be established by finite search).
[ ] Full-resolution original downloads beyond the two successfully retrieved.
[ ] British Library high-resolution scans currently unavailable online.
[ ] Full Salomon article, definitive inscription fit and exact founding patron.
[ ] Video playback and frame-by-frame authentication.
[ ] Current site condition, interior access, hours, fees and ritual calendar.
[ ] Official public launch of the digital-heritage project.

INAPPLICABLE
[-] Application functionality, persistence, source-state migrations and deployment.
[-] Private account access, outreach, site modification or publication.
''',encoding='utf-8')
print(json.dumps(summary,indent=2))
print('REPORT_AND_CATALOGUE_CREATED')
