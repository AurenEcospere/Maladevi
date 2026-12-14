import {showTempleAR} from "./temple-ar.js?v=29";
/**
 * Maladevi Temple, Gyaraspur · Digital Museum & Continuous Historical Evolution Controller (v14)
 *
 * Integrates:
 * - Version 1: Interactive Exploration (free orbit/walk, 21-milestone continuous real-time scrubber,
 *   toggleable historical layers, same-camera two-period split comparison, architectural element inspection,
 *   Low/Medium/High/Ultra graphics quality, full v57 Research/XAI/WebXR tools)
 * - Version 2: Dedicated Cinematic Historical Documentary Journey (guided choreography, locked-view
 *   time-lapse chapters, documentary captions, manual camera override + 1-click resume, auto-hiding chrome)
 * - Strict 3-Category Provenance Honesty (Documented / Inferred / Illustrative)
 * - Opt-In Era Environmental Soundscape & Bilingual (EN / HI) Narration (zero forced autoplay)
 */
import { SpatialAudioAndTtsEngine, computeGeospatialOffset, MALADEVI_GEO } from "./audio_xr.js?v=v18d";
import { MaladeviSceneEngine } from "./scene3d.js?v=v31a";
import { GpuComputeAccelerator } from "./gpu_compute.js?v=v16";

const $ = (id) => document.getElementById(id);

const USER_ID = (() => {
  try {
    let id = localStorage.getItem("maladevi_xai_uid");
    if (!id) {
      id = "usr-" + crypto.randomUUID();
      localStorage.setItem("maladevi_xai_uid", id);
    }
    return id;
  } catch {
    return "temporary-" + crypto.randomUUID();
  }
})();
const SESSION_ID = "ses-" + Date.now().toString(36);

const FALLBACK_CINEMATIC_CHAPTERS = [
  { index: 0, id: "ch-01-establishing", num: "I", period_en: "Pre-850 CE · Geological & Early Ridge", period_hi: "850 ई. पूर्व · भूवैज्ञानिक एवं प्राचीन पहाड़ी", title_en: "The Vindhyan Ridge of Gyaraspur", title_hi: "ग्यारसपुर की विंध्यन पर्वत-श्रेणी", subtitle_en: "Before a single stone was quarried, stratified sandstone cliffs overlooked the Malwa valley.", subtitle_hi: "किसी भी मंदिर निर्माण से पूर्व, विंध्यन बलुआ पत्थर की चट्टानें मालवा घाटी के ऊपर स्थित थीं।", caption_en: "Aerial establishing view across the forested twin-hill valley of Gyaraspur and the uncut sandstone spur.", caption_hi: "ग्यारसपुर की वनाच्छादित घाटी और अछूते बलुआ पत्थर पर्वत-स्कंध का विहंगम दृश्य।", provenance: "Inferred", tStart: 0.0, tEnd: 0.075, tRange: [0.0, 0.075], isTimeLapseHold: false, lockedTimelapse: false },
  { index: 1, id: "ch-02-quarrying", num: "II", period_en: "c. 850–860 CE · Quarrying & Revetment", period_hi: "लगभग 850–860 ई. · चट्टान तराश व नींव", title_en: "Carving the Living Cliff & Platform", title_hi: "जीवंत चट्टान की तराश एवं पुश्ता चबूतरा", subtitle_en: "Builders wedge back the north escarpment and raise a massive dry-stone terrace over the slope.", subtitle_hi: "शिल्पी उत्तरी चट्टान को तराशते हैं और पूर्वी ढलान पर विशाल शुष्क-पाषाण चबूतरा खड़ा करते हैं।", caption_en: "The northwest rock ledge forms the rear wall and monolithic ceiling shelter while battered revetment courses climb from the hillside.", caption_hi: "उत्तर-पश्चिमी चट्टान गर्भगृह की छत बनाती है जबकि पुश्ता दीवार के स्तर पहाड़ी से ऊपर उठते हैं।", provenance: "Inferred", tStart: 0.075, tEnd: 0.185, tRange: [0.075, 0.185], isTimeLapseHold: false, lockedTimelapse: false },
  { index: 2, id: "ch-03-masonry-rising", num: "III", period_en: "c. 860–874 CE · Walls, Pillars & Scaffolding", period_hi: "लगभग 860–874 ई. · भित्तियाँ, स्तंभ व मचान", title_en: "Course by Course: Carved Stone & Scaffolding", title_hi: "स्तर-दर-स्तर: पाषाण चिनाई एवं काष्ठ मचान", subtitle_en: "Precision dry-jointed courses seat plinth mouldings, balconies, and ghaṭapallava columns.", subtitle_hi: "शुष्क-जोड़ पाषाण स्तरों में अधिष्ठान, वातायन और अलंकृत घटपल्लव स्तंभ स्थापित होते हैं।", caption_en: "Close-up of dressed Malwa sandstone courses seating sequentially behind lashed bamboo and timber scaffolding.", caption_hi: "बांस-काष्ठ मचान के पीछे तराशे गए बलुआ पत्थर के स्तरों की क्रमिक स्थापना का निकट दृश्य।", provenance: "Illustrative", tStart: 0.185, tEnd: 0.330, tRange: [0.185, 0.330], isTimeLapseHold: false, lockedTimelapse: false },
  { index: 3, id: "ch-04-tower-crowning", num: "IV", period_en: "c. 875–889 CE · Phāṁsanā Roof & Śikhara", period_hi: "लगभग 875–889 ई. · फांसना छत एवं शिखर", title_en: "Raising the Navāṇḍaka Śikhara", title_hi: "नवांडक शिखर एवं आमलक की प्रतिष्ठा", subtitle_en: "Curvilinear horseshoe-lattice tiers climb past 14 metres to receive the 24-ribbed āmalaka.", subtitle_hi: "गवाक्ष-जाल से अलंकृत वक्ररेखीय शिखर 14 मीटर से ऊपर उठकर 24-धारी आमलक धारण करता है।", caption_en: "Ascending crane view tracking the rising śikhara courses, crowning kalaśa finial, and top-down removal of timber scaffolding.", caption_hi: "उठते शिखर स्तरों, कलश-स्थापना और ऊपर से नीचे मचान उतरने का ऊर्ध्वगामी दृश्य।", provenance: "Inferred", tStart: 0.330, tEnd: 0.455, tRange: [0.330, 0.455], isTimeLapseHold: false, lockedTimelapse: false },
  { index: 4, id: "ch-05-completed-reveal", num: "V", period_en: "c. 890–1050 CE · Completed Pratihāra Sanctuary", period_hi: "लगभग 890–1050 ई. · पूर्ण प्रतिहार जैन तीर्थ", title_en: "A Pratihāra Masterpiece Unveiled", title_hi: "प्रतिहार स्थापत्य कला का पूर्ण वैभव", subtitle_en: "Fresh golden sandstone, sculpted pillars, and active Jaina inscriptions under clear Malwa skies.", subtitle_hi: "ताजे स्वर्णिम बलुआ पत्थर, अलंकृत स्तंभों और जैन अभिलेखों से सुशोभित पूर्ण मंदिर।", caption_en: "Revealing the completed East entrance, carved porch pillars, and South balconies before moving to the panoramic time-lapse vantage.", caption_hi: "पूर्ण पूर्वी प्रवेश द्वार, मुखमंडप स्तंभों और दक्षिणी वातायनों का सौंदर्य दर्शन।", provenance: "Documented", tStart: 0.455, tEnd: 0.585, tRange: [0.455, 0.585], isTimeLapseHold: false, lockedTimelapse: false },
  { index: 5, id: "ch-06-timelapse-decay", num: "VI", period_en: "c. 1100–1700 CE · Locked-Camera Time-Lapse", period_hi: "लगभग 1100–1700 ई. · स्थिर-कैमरा टाइम-लैप्स", title_en: "Centuries of Monsoon, Moss & Collapse", title_hi: "शताब्दियों का मानसून, काई एवं ध्वंस (टाइम-लैप्स)", subtitle_en: "From one steady vantage: damp north moss creeps first, then staggered roof failures unfold.", subtitle_hi: "एक स्थिर दृष्टिकोण से: पहले उत्तरी चट्टान पर काई उगती है, फिर क्रमशः मंडप छत ध्वस्त होती है।", caption_en: "Time-lapse hold: localized biological patina, monsoon drip streaks, East porch stripping, and Holes #1 & #2 opening into the hall.", caption_hi: "स्थिर टाइम-लैप्स: स्थानिक काई, मानसूनी धारियाँ, मुखमंडप क्षति और मंडप छत की दोनों रिक्तियाँ।", provenance: "Inferred", tStart: 0.585, tEnd: 0.765, tRange: [0.585, 0.765], isTimeLapseHold: true, lockedTimelapse: true },
  { index: 6, id: "ch-07-breaches-beglar", num: "VII", period_en: "c. 1700–1880 CE · Śikhara Breaches & Beglar", period_hi: "लगभग 1700–1880 ई. · शिखर विदरन व बेगलर सर्वेक्षण", title_en: "The Tower Breaches & Overgrown Ruin", title_hi: "शिखर विदरन एवं बेगलर का जंगल-आच्छादित स्मारक", subtitle_en: "Dry-stone masonry strips along the west and south flanks as hillside jungle overtakes the terrace.", subtitle_hi: "पश्चिमी व दक्षिणी शिखर से पाषाण झड़ते हैं और घनी झाड़ियाँ चबूतरे को ढँक लेती हैं।", caption_en: "Locked West-Southwest framing matching Beglar (1871–72) and Cunningham (1880), showing intact Rock33 cliff contact beneath the breach.", caption_hi: "बेगलर (1871–72) व कनिंघम (1880) के विवरणों के अनुरूप पश्चिमी विदरन व चट्टान संधि।", provenance: "Documented", tStart: 0.765, tEnd: 0.855, tRange: [0.765, 0.855], isTimeLapseHold: true, lockedTimelapse: true },
  { index: 7, id: "ch-08-conservation-timelapse", num: "VIII", period_en: "1932–1993 CE · Conservation Time-Lapse", period_hi: "1932–1993 ई. · संरक्षण टाइम-लैप्स", title_en: "Rescue & Structural Conservation", title_hi: "संरक्षण एवं संरचनात्मक पुनरुद्धार (1932–1993)", subtitle_en: "M. B. Garde clears the jungle and inserts ashlar piers; ASI rebuilds the 5 m wall, stairs & GI rails.", subtitle_hi: "एम. बी. गर्दे द्वारा जंगल सफ़ाई व अशलर स्तंभ; ASI द्वारा 5 मी. पुश्ता दीवार, सीढ़ियाँ व जीआई रेलिंग।", caption_en: "Steady documentary vantage watching jungle clearance, retaining-wall masonry consolidation, and the 38-step northeast stairway appear.", caption_hi: "जंगल सफ़ाई, 5 मी. पूर्वी पुश्ता दीवार और 38-पग उत्तर-पूर्वी सीढ़ियों का क्रमिक संरक्षण दृश्य।", provenance: "Documented", tStart: 0.855, tEnd: 0.962, tRange: [0.855, 0.962], isTimeLapseHold: true, lockedTimelapse: true },
  { index: 8, id: "ch-09-present-panorama", num: "IX", period_en: "2026 CE · Present-Day Gyaraspur", period_hi: "2026 ई. · वर्तमान ग्यारसपुर", title_en: "Mala Devi Today: Living Heritage Above the Valley", title_hi: "वर्तमान मालादेवी: घाटी के ऊपर जीवंत विरासत", subtitle_en: "A soaring present-day panorama faithful 1:1 to the 29 August 2026 drone and ground survey.", subtitle_hi: "29 अगस्त 2026 के प्रत्यक्ष ड्रोन एवं स्थलीय सर्वेक्षण पर आधारित वर्तमान विहंगम दृश्य।", caption_en: "Present-day protected monument (ASI CPM #177) standing anchored in the Vindhyan cliff overlooking Gyaraspur.", caption_hi: "विंध्यन चट्टान में संलग्न और ग्यारसपुर घाटी की ओर उन्मुख संरक्षित राष्ट्रीय स्मारक।", provenance: "Documented", tStart: 0.962, tEnd: 1.0, tRange: [0.962, 1.0], isTimeLapseHold: false, lockedTimelapse: false },
];

const FALLBACK_STAGE4_PHASES = [
  { index: 0, id: "stage4-p1-landscape", num: "I", timecode: "00:00", startSec: 0, endSec: 15, timelineT: 0.0, provenance: "Inferred", short_en: "Landscape", short_hi: "पहाड़ी", title_en: "Original Landscape & Ground Prep", title_hi: "मूल पहाड़ी एवं भूमि समतलीकरण", caption_en: "Natural Vindhyan sandstone hillside at Gyaraspur before masonry begins; surveyors clear the eastern slope and score bedding lines along the living rock.", caption_hi: "निर्माण से पूर्व ग्यारसपुर की विंध्यन बलुआ पत्थर पहाड़ी और जीवंत चट्टान पर प्रारंभिक रेखांकन।" },
  { index: 1, id: "stage4-p2-foundation", num: "II", timecode: "00:15", startSec: 15, endSec: 35, timelineT: 0.14, provenance: "Inferred", short_en: "Foundation", short_hi: "नींव व पुश्ता", title_en: "Foundation & Base Construction", title_hi: "नींव, पुश्ता एवं अधिष्ठान निर्माण", caption_en: "Dry-jointed retaining bastion courses climb from the hillside to anchor the leveled terrace platform and stepped adhiṣṭhāna plinth.", caption_hi: "पूर्वी ढलान पर शुष्क-जोड़ पुश्ता दीवार के स्तर और मंदिर का अधिष्ठान चबूतरा खड़ा किया जाता है।" },
  { index: 2, id: "stage4-p3-carving", num: "III", timecode: "00:35", startSec: 35, endSec: 55, timelineT: 0.24, provenance: "Illustrative", short_en: "Carving", short_hi: "पाषाण तराश", title_en: "Stone Shaping & Carving", title_hi: "पाषाण तराश एवं शिल्प उत्कीर्णन", caption_en: "Illustrative mason yard sequence: rough sandstone blocks are squared and chiseled into fluted āmalaka ribs, ghaṭapallava capitals, and gavākṣa reliefs.", caption_hi: "चित्रणात्मक शिल्प-प्रांगण: अनगढ़ बलुआ पत्थर से आमलक, घटपल्लव स्तंभ-शीर्ष और गवाक्ष अलंकरण का उत्कीर्णन।" },
  { index: 3, id: "stage4-p4-assembly", num: "IV", timecode: "00:55", startSec: 55, endSec: 80, timelineT: 0.36, provenance: "Inferred", short_en: "Assembly", short_hi: "क्रमिक चिनाई", title_en: "Progressive Assembly (Walls → Śikhara → Finial)", title_hi: "क्रमिक स्थापना (भित्ति → शिखर → कलश)", caption_en: "Course-by-course erection of walls, carved columns, cantilevered balconies, phāṁsanā mandapa roof, navāṇḍaka śikhara, and crowning kalaśa.", caption_hi: "भित्तियों, अलंकृत स्तंभों, वातायनों, फांसना मंडप छत, नवांडक शिखर और कलश की स्तर-दर-स्तर स्थापना।" },
  { index: 4, id: "stage4-p5-completed", num: "V", timecode: "01:20", startSec: 80, endSec: 90, timelineT: 0.475, provenance: "Inferred", short_en: "c. 900 Complete", short_hi: "900 ई. पूर्ण", title_en: "Original Completed Temple (c. 900 CE)", title_hi: "पूर्ण मूल प्रतिहार मंदिर (लगभग 900 ई.)", caption_en: "Completed late 9th-century Gurjara-Pratihāra temple in freshly dressed warm Malwa sandstone, keyed to Encyclopaedia of Jaina Studies Vol. 1 Fig. 58.", caption_hi: "ताजे तराशे गए मालवा बलुआ पत्थर में पूर्ण प्रतिहार मंदिर, जो जैन अध्ययन विश्वकोश खंड 1 चित्र 58 पर आधारित है।" },
  { index: 5, id: "stage4-p6-weathering", num: "VI", timecode: "01:30", startSec: 90, endSec: 110, timelineT: 0.595, provenance: "Inferred", short_en: "Weathering", short_hi: "क्षरण काल", title_en: "Passage of Time & Weathering", title_hi: "शताब्दियों का समय एवं पाषाण क्षरण", caption_en: "Asynchronous per-stone thermal patina, mineral darkening, and subtle crustose lichen appear first on damp north-facing and exposed upper courses.", caption_hi: "उत्तर-मुखी नमी वाले और ऊपरी पाषाण स्तरों पर असमान प्राकृतिक क्षरण, कालिमा और लाइकेन का क्रमशः उभरना।" },
  { index: 6, id: "stage4-p7-monsoon-jungle", num: "VII", timecode: "01:50", startSec: 110, endSec: 130, timelineT: 0.715, provenance: "Inferred", short_en: "Rain & Jungle", short_hi: "मानसून व जंगल", title_en: "Rainfall, Moss & Jungle Overgrowth", title_hi: "मानसूनी वर्षा, काई एवं जंगल विस्तार", caption_en: "Three monsoon cloudburst cycles darken wet stone, deepen ledge moss and drip streaks, and drive hillside creeper/shrub overgrowth documented by Beglar (1871).", caption_hi: "मानसूनी वर्षा-चक्रों से गीले पत्थर की चमक, दरारों में काई व धारियाँ तथा 1871 के बेगलर सर्वेक्षण जैसा जंगल विस्तार।" },
  { index: 7, id: "stage4-p8-deterioration", num: "VIII", timecode: "02:10", startSec: 130, endSec: 145, timelineT: 0.855, provenance: "Documented", short_en: "Collapse & ASI", short_hi: "ध्वंस व संरक्षण", title_en: "Asynchronous Deterioration & Conservation", title_hi: "क्रमिक पाषाण पतन एवं एएसआई संरक्षण", caption_en: "Gravity-eased localized stone loss along porch, mandapa roof, and shikhara flanks, followed by M. B. Garde (1932–36) jungle clearance and ASI masonry consolidation.", caption_hi: "मुखमंडप, मंडप छत और शिखर पार्श्व में स्थानिक पाषाण पतन, जिसके उपरांत 1932–36 व एएसआई संरक्षण कार्य हुए।" },
  { index: 8, id: "stage4-p9-present", num: "IX", timecode: "02:25", startSec: 145, endSec: 150, timelineT: 1.0, provenance: "Documented", short_en: "Present 2026", short_hi: "वर्तमान 2026", title_en: "Present-Day Monument (2026)", title_hi: "वर्तमान संरक्षित स्मारक (2026)", caption_en: "Stabilized ASI-protected monument (CPM #177) anchored into the Vindhyan cliff above Gyaraspur, matching the 2026 photographic and photogrammetric survey.", caption_hi: "ग्यारसपुर की विंध्यन चट्टान में संलग्न वर्तमान संरक्षित राष्ट्रीय स्मारक (ASI CPM #177)।" },
];

const state = {
  lang: "en",
  consented: false,
  ready: false,
  roomJoined: false,
  activeGuide: null,
  consentDecided: false,
  bootstrap: null,
  v57Graph: null,
  evidenceRegister: [],
  activePoiId: "east-entrance-south-v57",
  inspectorTab: "overview",
  xaiMethod: "SHAP",
  xaiBundle: null,
  explainedPoiId: "porch-pillar-p4",
  personaOverride: "",
  whatIfActivePacks: new Set(),

  // Continuous Timeline & Dual Experience (v14)
  experienceMode: "interactive", // "interactive" | "cinematic"
  historySession: null,
  timelineT: 1.0,
  activeMilestoneIdx: 20,
  activeEvent: null,
  timelinePlaying: false,
  timelineSpeed: 1,
  timelineDirection: 1,
  fallbackRafId: null,
  fallbackLastMs: 0,
  localizedEvents: [],
  layers: {
    originalArchitecture: true,
    deterioration: true,
    asiRestoration: true,
    constructionStaging: true,
    vegetation: true,
    vegetationScale: 1,
  },
  graphicsQuality: "medium",

  // Cinematic Documentary Mode
  cinematicChapters: FALLBACK_CINEMATIC_CHAPTERS,
  activeChapterIdx: 0,
  cinematicPlaying: false,
  cinematicManualOverride: false,
  cinematicHideTimer: null,
  pointerOverHud: false,

  // Same-Camera Split Comparison
  compareEnabled: false,
  compareRightT: 0.475,
  compareSplitRatio: 0.5,

  // Element Inspection & Overlays
  selectedElement: null,
  overlaysHidden: false,
  toolsOpen: false,
  contextOpen: false,

  // Opt-In Audio (Strictly OFF on load)
  audioAmbience: false,
  audioNarration: false,

  // Tours, Telemetry & Multi-User
  activeTourId: "linear-architectural-pilgrimage",
  activeTourIndex: 0,
  autoTourTimer: null,
  poiEnteredAt: performance.now(),
  pendingEvents: [],
  ws: null,
  selfPeerId: null,
  roster: [],
  kgNodeLayout: [],
  poiLabelEls: new Map(),
  gpuStatus: null,
  stage4Data: null,
  stage4Sync3d: true,
  stage4ActivePhaseIdx: 0,
  stage4LastSyncMs: 0,
  stage4FilmOpen: false,
};

const audioXr = new SpatialAudioAndTtsEngine();
const gpuCompute = new GpuComputeAccelerator();
let engine = null;

let _staticHostingMode = /\.aurenecosphere\.com$/i.test(window.location.hostname);
let _staticAdapterPromise = null;

function getStaticAdapter() {
  if (!_staticAdapterPromise) {
    _staticAdapterPromise = import("./static_api_adapter.js?v=v16");
  }
  return _staticAdapterPromise;
}

const PREFS_KEY = "maladevi_prefs_v14";
function loadSavedPrefs() {
  try {
    const raw = localStorage.getItem(PREFS_KEY) || localStorage.getItem("maladevi_prefs_v11");
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}
function savePrefs(patch = {}) {
  try {
    const cur = loadSavedPrefs();
    localStorage.setItem(PREFS_KEY, JSON.stringify({ ...cur, ...patch }));
  } catch {}
}

let adminKey="";
const adminHeaders=path=>adminKey && /^\/api\/(gpu\/|cdn-stats|admin$)/.test(path)?{Authorization:"Bearer "+adminKey}:{};
async function apiGet(path) {
  if (_staticHostingMode) return (await getStaticAdapter()).handleStaticApiGet(path);
  const res = await fetch(path,{headers:adminHeaders(path)});
  if (!res.ok || !(res.headers.get("content-type") || "").includes("application/json")) throw new Error("Request failed " + res.status);
  return res.json();
}

async function apiPost(path, body) {
  if (_staticHostingMode) return (await getStaticAdapter()).handleStaticApiPost(path, body);
  const res = await fetch(path, {method:"POST",headers:{"Content-Type":"application/json",...adminHeaders(path)},body:JSON.stringify(body)});
  if (!res.ok) throw new Error("Request failed " + res.status);
  return res.json();
}

/* ==========================================================================
   STRICT 3-CATEGORY PROVENANCE HELPERS
   ========================================================================== */
function normalizeProvenance(raw) {
  const s = String(raw || "").toLowerCase();
  if (s === "documented" || s === "verified_survey" || s === "documented_historical" || s === "confirmed" || s === "evidence_base") {
    return "Documented";
  }
  if (s === "illustrative" || s === "hypothetical" || s === "whatif_counterfactual" || s === "unknown") {
    return "Illustrative";
  }
  return "Inferred";
}

function provenanceClass(raw) {
  const norm = normalizeProvenance(raw);
  if (norm === "Documented") return "prov-documented";
  if (norm === "Illustrative") return "prov-illustrative";
  return "prov-inferred";
}

function provenanceLabel(raw, lang = state.lang) {
  const norm = normalizeProvenance(raw);
  if (lang === "hi") {
    if (norm === "Documented") return "प्रलेखित";
    if (norm === "Illustrative") return "चित्रात्मक";
    return "अनुमानित";
  }
  return norm;
}

function applyProvenancePill(el, raw) {
  if (!el) return;
  el.className = `prov-pill ${provenanceClass(raw)}`;
  el.textContent = provenanceLabel(raw, state.lang);
}

/* ==========================================================================
   MODALS, POIS & TELEMETRY
   ========================================================================== */
function openModal(id) {
  if(!adminKey && id==="modal-gpu-layers")return;
  setToolsDrawerOpen(false);
  if (id === "consent-modal") return showPrivacy();
  if (!state.consentDecided) return;
  if(id==="modal-xr")showTempleAR(state,pauseTimeline,era=>{
    closeAllModals();
    pauseTimeline();
    if(state.compareEnabled)setComparisonEnabled(false);
    setTimelineT(era==="complete"?.475:1,{animate:false,source:"jump"});
  });
  if (id === "modal-xai") {
    queueTelemetry("why_this",1,{poiId:state.explainedPoiId});
    if (!state.xaiBundle) refreshRecommendations();
  }
  const prevFilmOpen = state.stage4FilmOpen;
  document.querySelectorAll(".modal-backdrop").forEach((m) => {
    m.hidden = m.id !== id;
  });
  state.stage4FilmOpen = id === "modal-stage4-film";
  if (prevFilmOpen && !state.stage4FilmOpen) {
    const vid = $("stage4-film-video");
    if (vid && !vid.paused) vid.pause();
  }
  if (id === "modal-kg") {drawKnowledgeGraph();queueTelemetry("lod_depth_access",3); }
  if (id === "modal-together") {refreshKpiDashboard();updateRoomControls();}
  if (id === "modal-gpu-layers") refreshNvidiaGpuStatus();
  if (id === "modal-research") {renderResearchModal();queueTelemetry("lod_depth_access",4); }
  if (id === "modal-voice") refreshVoiceModalPreview();
  if (id === "modal-xai") renderXaiModal();
  if (id === "modal-register") renderEvidenceRegisterModal();
  if (id === "modal-stage4-film") renderStage4FilmModal();

}

function closeAllModals() {
  $("research-video-player")?.pause();
  const vid = $("stage4-film-video");
  if (vid && !vid.paused) vid.pause();
  state.stage4FilmOpen = false;
  document.querySelectorAll(".modal-backdrop").forEach((m) => {
    m.hidden = true;
  });
}

/* ==========================================================================
   STAGE 4 150-SECOND 1080p EVOLUTION FILM & 3D TIMELINE SYNCHRONIZATION
   ========================================================================== */
function getStage4Phases() {
  return Array.isArray(state.stage4Data?.phases) && state.stage4Data.phases.length === 9
    ? state.stage4Data.phases
    : FALLBACK_STAGE4_PHASES;
}

function formatStage4Timecode(sec) {
  const s = Math.max(0, Math.min(150, Math.floor(Number(sec) || 0)));
  const mm = String(Math.floor(s / 60)).padStart(2, "0");
  const ss = String(s % 60).padStart(2, "0");
  return `${mm}:${ss}`;
}

function stage4VideoSecToTimelineT(sec) {
  const phases = getStage4Phases();
  const clamped = Math.max(0, Math.min(150, Number(sec) || 0));
  if (clamped >= phases[phases.length - 1].startSec) return 1.0;
  for (let i = 0; i < phases.length - 1; i++) {
    const a = phases[i];
    const b = phases[i + 1];
    if (clamped >= a.startSec && clamped <= b.startSec) {
      const span = Math.max(1e-5, b.startSec - a.startSec);
      const u = (clamped - a.startSec) / span;
      return Math.max(0, Math.min(1, a.timelineT + (b.timelineT - a.timelineT) * u));
    }
  }
  return 0.0;
}

function timelineTToStage4VideoSec(tVal) {
  const phases = getStage4Phases();
  const t = Math.max(0, Math.min(1, Number(tVal) || 0));
  if (t >= 0.999) return phases[phases.length - 1].startSec;
  for (let i = 0; i < phases.length - 1; i++) {
    const a = phases[i];
    const b = phases[i + 1];
    if (t >= a.timelineT && t <= b.timelineT) {
      const span = Math.max(1e-5, b.timelineT - a.timelineT);
      const u = (t - a.timelineT) / span;
      return a.startSec + (b.startSec - a.startSec) * u;
    }
  }
  return 0;
}

function findStage4PhaseForSec(sec) {
  const phases = getStage4Phases();
  const s = Math.max(0, Math.min(150, Number(sec) || 0));
  for (let i = phases.length - 1; i >= 0; i--) {
    if (s >= phases[i].startSec - 0.05) return i;
  }
  return 0;
}

async function loadStage4EvolutionData() {
  try {
    const res = await fetch("/assets/timeline-v2/stage4-evolution-data.json?v=v16");
    if (!res.ok) return null;
    const data = await res.json();
    if (data && Array.isArray(data.phases) && data.phases.length === 9) {
      state.stage4Data = data;
      const vid = $("stage4-film-video");
      if (vid && data.video?.url && !vid.getAttribute("src")) {
        vid.src = data.video.url;
      }
      renderStage4Chapters();
      syncStage4FilmUI({ sync3d: false });
      return data;
    }
  } catch (err) {
    console.warn("Stage 4 metadata fallback active:", err?.message || err);
  }
  return null;
}

function renderStage4Chapters() {
  const grid = $("stage4-chapters-grid");
  if (!grid) return;
  const phases = getStage4Phases();
  const isHi = state.lang === "hi";
  grid.innerHTML = "";
  phases.forEach((ph, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "stage4-ch-btn" + (idx === state.stage4ActivePhaseIdx ? " active" : "");
    btn.dataset.phaseIdx = String(idx);
    btn.setAttribute("role", "listitem");
    const title = isHi ? ph.title_hi || ph.title_en : ph.title_en;
    const provCls = provenanceClass(ph.provenance);
    btn.innerHTML = `
      <span class="stage4-ch-top">
        <span>${ph.num} · ${ph.timecode}</span>
        <span class="stage4-ch-dot ${provCls}" title="${provenanceLabel(ph.provenance, state.lang)}"></span>
      </span>
      <span class="stage4-ch-name">${title}</span>
    `;
    btn.onclick = () => seekStage4Phase(idx, { sync3d: true });
    grid.appendChild(btn);
  });

  const metricsEl = $("stage4-sim-metrics");
  const sim = state.stage4Data?.simulations_summary;
  if (metricsEl && sim) {
    const objs = Number(sim.construction?.total_scheduled_objects || 3728).toLocaleString();
    const showers = (sim.weathering?.monsoon_showers || []).length || 3;
    const blocks = Number(sim.collapse?.falling_blocks_count || 64);
    metricsEl.textContent = isHi
      ? `${objs} चरणबद्ध अंग · ${showers} मानसून चक्र · ${blocks} पतन खंड · 1080p H.264`
      : `${objs} scheduled objects · ${showers} monsoon cycles · ${blocks} collapse blocks · 1080p H.264`;
  }
}

function syncStage4FilmUI({ sync3d = false, force3d = false } = {}) {
  const vid = $("stage4-film-video");
  const phases = getStage4Phases();
  const isHi = state.lang === "hi";
  const curSec = Number.isFinite(vid?.currentTime) ? vid.currentTime : 0;
  const durSec = Number.isFinite(vid?.duration) && vid.duration > 1 ? vid.duration : 150;
  const pIdx = findStage4PhaseForSec(curSec);
  state.stage4ActivePhaseIdx = pIdx;
  const ph = phases[pIdx] || phases[0];
  const title = isHi ? ph.title_hi || ph.title_en : ph.title_en;
  const caption = isHi ? ph.caption_hi || ph.caption_en : ph.caption_en;

  if ($("stage4-timecode")) {
    $("stage4-timecode").textContent = `${formatStage4Timecode(curSec)} / ${formatStage4Timecode(durSec)}`;
  }
  if ($("stage4-overlay-num")) $("stage4-overlay-num").textContent = ph.num;
  if ($("stage4-overlay-tc")) $("stage4-overlay-tc").textContent = formatStage4Timecode(curSec);
  if ($("stage4-overlay-title")) $("stage4-overlay-title").textContent = title;
  if ($("stage4-phase-heading")) {
    $("stage4-phase-heading").textContent = isHi
      ? `चरण ${ph.num} (${ph.timecode}) · ${title}`
      : `Phase ${ph.num} (${ph.timecode}) · ${title}`;
  }
  if ($("stage4-phase-caption")) $("stage4-phase-caption").textContent = caption;
  applyProvenancePill($("stage4-phase-prov"), ph.provenance);

  const discEl = $("stage4-disclaimer");
  if (discEl && state.stage4Data?.video) {
    discEl.textContent = isHi
      ? state.stage4Data.video.disclaimer_hi || discEl.textContent
      : state.stage4Data.video.disclaimer_en || discEl.textContent;
  }

  const playBtn = $("btn-stage4-play");
  if (playBtn && vid) {
    const playing = !vid.paused && !vid.ended;
    playBtn.classList.toggle("is-playing", playing);
    playBtn.setAttribute("aria-pressed", playing ? "true" : "false");
    playBtn.textContent = playing ? (isHi ? "⏸ रोकें" : "⏸ Pause Film") : isHi ? "▶ फ़िल्म चलाएँ" : "▶ Play Film";
  }

  if ($("chk-stage4-sync-3d")) {
    $("chk-stage4-sync-3d").checked = state.stage4Sync3d;
  }

  document.querySelectorAll("#stage4-chapters-grid .stage4-ch-btn").forEach((b, i) => {
    b.classList.toggle("active", i === pIdx);
  });

  if (sync3d && state.stage4Sync3d) {
    const now = performance.now();
    if (force3d || now - state.stage4LastSyncMs >= 65) {
      state.stage4LastSyncMs = now;
      const mappedT = stage4VideoSecToTimelineT(curSec);
      if (Math.abs(mappedT - state.timelineT) > 0.0008 || force3d) {
        setTimelineT(mappedT, { animate: false, source: "stage4-video" });
      }
    }
  }
}

function renderStage4FilmModal() {
  renderStage4Chapters();
  syncStage4FilmUI({ sync3d: false });
}

function openStage4Film({ seekToCurrentT = true, autoPlay = false, phaseIdx = null } = {}) {
  if (state.timelinePlaying) pauseTimeline();
  openModal("modal-stage4-film");
  const vid = $("stage4-film-video");
  if (vid) {
    if (typeof phaseIdx === "number") {
      seekStage4Phase(phaseIdx, { sync3d: state.stage4Sync3d, autoPlay });
      return;
    }
    if (seekToCurrentT && vid.paused) {
      const targetSec = timelineTToStage4VideoSec(state.timelineT);
      const applySeek = () => {
        try {
          vid.currentTime = Math.max(0, Math.min(149.8, targetSec));
        } catch {}
        syncStage4FilmUI({ sync3d: false });
      };
      if (vid.readyState >= 1) applySeek();
      else vid.addEventListener("loadedmetadata", applySeek, { once: true });
    }
    if (autoPlay) vid.play().catch(() => {});
  }
  syncStage4FilmUI({ sync3d: false });
}

function closeStage4Film() {
  const vid = $("stage4-film-video");
  if (vid && !vid.paused) vid.pause();
  state.stage4FilmOpen = false;
  const modal = $("modal-stage4-film");
  if (modal) modal.hidden = true;
}

function toggleStage4Play() {
  const vid = $("stage4-film-video");
  if (!vid) return;
  if (vid.paused || vid.ended) {
    if (vid.ended) {
      try {
        vid.currentTime = 0;
      } catch {}
    }
    const p = vid.play();
    if (p && typeof p.then === "function") {
      p.then(() => syncStage4FilmUI({ sync3d: true, force3d: true }))
        .catch(() => syncStage4FilmUI({ sync3d: false }));
    }
  } else {
    vid.pause();
  }
  syncStage4FilmUI({ sync3d: false });
}

function restartStage4Film({ autoPlay = false } = {}) {
  const vid = $("stage4-film-video");
  state.stage4ActivePhaseIdx = 0;
  if (vid) {
    if (!autoPlay && !vid.paused) vid.pause();
    const applyReset = () => {
      try {
        vid.currentTime = 0;
      } catch {}
      if (autoPlay) {
        const p = vid.play();
        if (p && typeof p.then === "function") {
          p.then(() => syncStage4FilmUI({ sync3d: true, force3d: true }))
            .catch(() => syncStage4FilmUI({ sync3d: true, force3d: true }));
        }
      } else if (!vid.paused) {
        vid.pause();
      }
      syncStage4FilmUI({ sync3d: true, force3d: true });
    };
    if (vid.readyState >= 1) {
      applyReset();
    } else {
      vid.addEventListener("loadedmetadata", applyReset, { once: true });
      vid.load();
    }
  }
  if (state.stage4Sync3d) {
    setTimelineT(0, { animate: false, source: "stage4-video" });
  }
  syncStage4FilmUI({ sync3d: false });
}

function seekStage4Phase(phaseIdx, { sync3d = true, autoPlay = false } = {}) {
  const phases = getStage4Phases();
  const clampedIdx = Math.max(0, Math.min(phases.length - 1, Number(phaseIdx) || 0));
  const ph = phases[clampedIdx];
  state.stage4ActivePhaseIdx = clampedIdx;
  const vid = $("stage4-film-video");
  if (vid && ph) {
    const applySeek = () => {
      try {
        vid.currentTime = ph.startSec;
      } catch {}
      if (autoPlay) {
        const p = vid.play();
        if (p && typeof p.then === "function") {
          p.then(() => syncStage4FilmUI({ sync3d, force3d: true }))
            .catch(() => syncStage4FilmUI({ sync3d, force3d: true }));
        }
      }
      syncStage4FilmUI({ sync3d, force3d: true });
    };
    if (vid.readyState >= 1) applySeek();
    else {
      vid.addEventListener("loadedmetadata", applySeek, { once: true });
      vid.load();
    }
  }
  if (sync3d && state.stage4Sync3d && ph) {
    setTimelineT(ph.timelineT, { animate: false, source: "stage4-video" });
  }
  syncStage4FilmUI({ sync3d: false });
  return ph;
}

function setStage4Sync3d(enabled) {
  state.stage4Sync3d = Boolean(enabled);
  if ($("chk-stage4-sync-3d")) $("chk-stage4-sync-3d").checked = state.stage4Sync3d;
  if (state.stage4Sync3d && state.stage4FilmOpen) {
    syncStage4FilmUI({ sync3d: true, force3d: true });
  }
}

function getStage4State() {
  const vid = $("stage4-film-video");
  const phases = getStage4Phases();
  const activePhase = phases[state.stage4ActivePhaseIdx] || phases[0];
  return {
    open: Boolean(state.stage4FilmOpen && !$("modal-stage4-film")?.hidden),
    metadataLoaded: Boolean(state.stage4Data),
    sync3d: state.stage4Sync3d,
    videoSrc: vid?.getAttribute("src") || "/assets/videos/maladevi-stage4-evolution-1080p.mp4",
    currentTime: Number((vid?.currentTime || 0).toFixed(3)),
    duration: Number((Number.isFinite(vid?.duration) ? vid.duration : 150).toFixed(3)),
    paused: vid ? vid.paused : true,
    playbackRate: vid ? vid.playbackRate : 1,
    readyState: vid ? vid.readyState : 0,
    activePhaseIdx: state.stage4ActivePhaseIdx,
    activePhaseId: activePhase?.id || null,
    phaseCount: phases.length,
    mappedTimelineT: Number(stage4VideoSecToTimelineT(vid?.currentTime || 0).toFixed(4)),
  };
}

function getPoi(poiId) {
  return (state.bootstrap?.pois || []).find((p) => p.id === poiId) || state.bootstrap?.pois?.[0];
}

function shortTitle(poi, lang = state.lang) {
  if (!poi) return "";
  const full = lang === "hi" ? poi.title_hi || poi.title_en : poi.title_en;
  return String(full || "").split("—")[0].trim();
}

function queueTelemetry(eventType, value = 1, extra = {}) {
  if (!state.consented || !state.ready || document.hidden || document.querySelector("dialog[open]")) return;
  state.pendingEvents.push({
    sessionId: SESSION_ID,
    eventType,
    poiId: extra.poiId ?? state.activePoiId,
    v57Object: extra.v57Object ?? null,
    value,
    meta: extra.meta ?? null,
  });
}

async function flushTelemetryAndRefreshXai() {
  if (!state.ready || document.hidden || document.querySelector("dialog[open]")) { state.poiEnteredAt=performance.now(); return; }
  if (state.consented) {
    const now = performance.now();
    const dwellSec = (now - state.poiEnteredAt) / 1000;
    if (dwellSec >= 2.0) {
      queueTelemetry("dwell", Number(dwellSec.toFixed(1)), { poiId: state.activePoiId });
      state.poiEnteredAt = now;
    }
    if (state.pendingEvents.length > 0) {
      const batch = state.pendingEvents.splice(0, 35);
      await apiPost("/api/telemetry", { userId: USER_ID, events: batch }).catch(() => {});
    }
  }
  await refreshRecommendations();
}

/* ==========================================================================
   MILESTONES & CONTINUOUS TIMELINE ENGINE (21 MILESTONES, t ∈ [0.000, 1.000])
   ========================================================================== */
function getMilestones() {
  const list = state.bootstrap?.continuous_timeline || state.bootstrap?.historical_epochs || [];
  if (!list.length) return [];
  return list.map((m, idx) => {
    const fallbackT = list.length > 1 ? idx / (list.length - 1) : 1;
    const t = typeof m.t === "number" && Number.isFinite(m.t) ? Math.max(0, Math.min(1, m.t)) : fallbackT;
    return {
      ...m,
      idx,
      t,
      provenance: normalizeProvenance(m.provenance || m.provenance_type || m.confidence),
    };
  });
}

function findNearestMilestoneIndex(t) {
  const ms = getMilestones();
  if (!ms.length) return 0;
  let bestIdx = 0;
  let bestDist = Infinity;
  for (let i = 0; i < ms.length; i++) {
    const d = Math.abs(ms[i].t - t);
    if (d < bestDist) {
      bestDist = d;
      bestIdx = i;
    }
  }
  return bestIdx;
}

function resolveMilestoneIndex(idxOrKey) {
  const ms = getMilestones();
  if (!ms.length) return 0;
  if (typeof idxOrKey === "number" && Number.isFinite(idxOrKey)) {
    return Math.max(0, Math.min(ms.length - 1, Math.trunc(idxOrKey)));
  }
  if (typeof idxOrKey === "string" && idxOrKey.trim()) {
    const key = idxOrKey.trim();
    const byId = ms.findIndex((e) => e.id === key || e.legacyEpochId === key);
    if (byId >= 0) return byId;
    // Legacy v13 epoch/stage ID mapping
    const legacyMap = {
      "epoch-preconstruction": "ms-01-natural-ridge",
      "stage-01-preconstruction": "ms-01-natural-ridge",
      "epoch-construction-begins": "ms-04-cliff-quarrying",
      "stage-02-construction-begins": "ms-04-cliff-quarrying",
      "epoch-construction-progress": "ms-07-walls-pillars",
      "stage-03-construction-progress": "ms-07-walls-pillars",
      "epoch-completed-original": "ms-12-completed-original",
      "stage-04-completed-original": "ms-12-completed-original",
      "epoch-deterioration": "ms-17-shikhara-breaches",
      "stage-05-deterioration": "ms-17-shikhara-breaches",
      "epoch-2026-present": "ms-21-present-2026",
      "stage-06-present-day": "ms-21-present-2026",
    };
    if (legacyMap[key]) {
      const mapped = ms.findIndex((e) => e.id === legacyMap[key]);
      if (mapped >= 0) return mapped;
    }
    const byPrimary = ms.findIndex((e) => e.stageId === key && e.isPrimaryStage);
    if (byPrimary >= 0) return byPrimary;
    const byStage = ms.findIndex((e) => e.stageId === key);
    if (byStage >= 0) return byStage;
  }
  return Math.max(0, Math.min(ms.length - 1, state.activeMilestoneIdx));
}

function findActiveLocalizedEvent(t) {
  const events = state.localizedEvents || [];
  for (const ev of events) {
    const t0 = typeof ev.tStart === "number" ? ev.tStart : ev.t ?? -1;
    const t1 = typeof ev.tEnd === "number" ? ev.tEnd : t0 + 0.035;
    if (t >= t0 && t <= t1) return ev;
  }
  return null;
}

function buildTimelineTicks() {
  const ticksWrap = $("tl-milestone-ticks");
  const evWrap = $("tl-event-ticks");
  const ms = getMilestones();
  const isHi = state.lang === "hi";
  const track = $("date-track");
  const picker = $("date-index");
  picker.replaceChildren();
  track.replaceChildren();
  picker.setAttribute("aria-label", isHi ? "सभी ऐतिहासिक काल" : "All historical dates");
  $("date-back").setAttribute("aria-label", isHi ? "पिछला काल" : "Previous date");
  $("date-forward").setAttribute("aria-label", isHi ? "अगला काल" : "Next date");
  ms.forEach((m, i) => {
    const date = (isHi && m.period_hi) || m.period_en || String(m.year);
    const title = date + " · " + ((isHi && m.label_hi) || m.label_en);
    picker.add(new Option(title, String(i)));
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = date;
    button.title = title;
    button.setAttribute("aria-label", title);
    button.onclick = () => selectDate(i);
    track.append(button);
  });
  if (ticksWrap) {
    ticksWrap.innerHTML = "";
    ms.forEach((m, i) => {
      const dot = document.createElement("button");
      dot.tabIndex = -1;
      dot.type = "button";
      const isMajor = Boolean(m.isPrimaryStage || i === 0 || i === ms.length - 1 || i % 4 === 0);
      dot.className = "tl-ms-dot" + (isMajor ? " is-major" : "") + (i === state.activeMilestoneIdx ? " active" : "");
      dot.style.left = `${(m.t * 100).toFixed(2)}%`;
      dot.dataset.msIdx = String(i);
      const lbl = isHi ? m.label_hi || m.label_en : m.label_en;
      const per = isHi ? m.period_hi || m.period_en : m.period_en;
      dot.title = `${per} · ${lbl} (${provenanceLabel(m.provenance)})`;
      dot.setAttribute("aria-label", dot.title);
      dot.onclick = (e) => {
        e.stopPropagation();
        selectDate(i);
      };
      ticksWrap.appendChild(dot);
    });
  }
  if (evWrap) {
    evWrap.innerHTML = "";
    for (const ev of state.localizedEvents || []) {
      const t0 = typeof ev.tStart === "number" ? ev.tStart : ev.t;
      if (typeof t0 !== "number") continue;
      const tick = document.createElement("span");
      tick.className = "tl-event-tick";
      tick.style.left = `${(Math.max(0, Math.min(1, t0)) * 100).toFixed(2)}%`;
      evWrap.appendChild(tick);
    }
  }
}

function selectDate(index) {
  if (state.timelinePlaying) pauseTimeline();
  jumpToMilestone(index, { animate: false });
}

function syncTimelineUI({ updateScrubber = true } = {}) {
  const ms = getMilestones();
  const m = ms[state.activeMilestoneIdx] || ms[ms.length - 1];
  const isHi = state.lang === "hi";
  const t = Math.max(0, Math.min(1, state.timelineT));
  $("hall-study").textContent=state.historySession?.hall?(isHi?"परिदृश्य":"Landscape"):(isHi?"मंडप · 900":"Hall · 900");

  if (updateScrubber && $("tl-scrubber")) {
    $("tl-scrubber").value = String(Math.round(t * 1000));
  }
  if ($("tl-progress-fill")) {
    $("tl-progress-fill").style.width = `${(t * 100).toFixed(2)}%`;
  }

  if (m) {
    if(engine?.xrController?.active && engine._lastVrMark!==m.id){
      engine._lastVrMark=m.id;
      engine.showVrDate((isHi?m.period_hi||m.period_en:m.period_en)+" · "+(isHi?m.label_hi:m.label_en));
    }
    if ($("tl-period")) $("tl-period").textContent = (isHi ? m.period_hi || m.period_en : m.period_en) || String(m.year || "");
    syncLens(ms, m);
    const idx = state.activeMilestoneIdx;
    const track = $("date-track");
    const current = track.children[idx];
    if (current && !current.hasAttribute("aria-current")) {
      track.querySelector("[aria-current]")?.removeAttribute("aria-current");
      current.setAttribute("aria-current", "date");
      $("date-count").textContent = (isHi ? "काल " : "Dates ") + (idx + 1) + " / " + ms.length + " ▾";
      $("date-index").selectedIndex = idx;
      $("date-back").disabled = idx === 0;
      $("date-forward").disabled = idx === ms.length - 1;
      $("tl-scrubber").setAttribute("aria-valuetext", current.title);
      track.scrollLeft = current.offsetLeft - (track.clientWidth - current.offsetWidth) / 2;
    }
    applyProvenancePill($("tl-provenance"), m.provenance);
    if ($("tl-title")) $("tl-title").textContent = m.t === 1
      ? (isHi ? "वर्तमान मंदिर और संरक्षण" : "Present-day temple and conservation")
      : isHi ? m.label_hi || m.label_en : m.label_en;
    if ($("tl-stage-badge")) {
      const sLbl = isHi ? m.stage_label_hi || m.stage_label_en || "" : m.stage_label_en || "";
      $("tl-stage-badge").textContent = isHi
        ? `पड़ाव ${state.activeMilestoneIdx + 1}/${ms.length}${sLbl ? ` · ${sLbl}` : ""}`
        : `Milestone ${state.activeMilestoneIdx + 1}/${ms.length}${sLbl ? ` · ${sLbl}` : ""}`;
    }
    if ($("tl-dynasty")) $("tl-dynasty").textContent = isHi ? m.dynasty_hi || m.dynasty_en || "" : m.dynasty_en || "";
    if ($("tl-summary")) $("tl-summary").textContent = isHi ? m.summary_hi || m.summary_en || "" : m.summary_en || "";
    if ($("tl-detail")) $("tl-detail").textContent = isHi ? m.detail_hi || m.detail_en || "" : m.detail_en || "";
    if ($("tl-affected-section")) {
      $("tl-affected-section").textContent =
        (isHi ? m.affected_section_hi || m.affected_section_en : m.affected_section_en) ||
        (isHi ? m.stage_label_hi || "संपूर्ण मंदिर परिसर" : m.stage_label_en || "Full temple complex");
    }
    if ($("tl-evidence")) $("tl-evidence").textContent = isHi ? m.evidence_hi || m.evidence_en || "" : m.evidence_en || "";
    if ($("tl-citation")) $("tl-citation").textContent = m.source_citation || "Maladevi v57 & Deep Historical Research";
  }

  // Highlight active milestone dot & nearest era phase button
  document.querySelectorAll(".tl-ms-dot").forEach((d, idx) => {
    d.classList.toggle("active", idx === state.activeMilestoneIdx);
  });
  let nearestPhase = null;
  let nearestPhaseDist = Infinity;
  document.querySelectorAll(".tl-phase-btn").forEach((b) => {
    const jt = Number(b.dataset.jumpT);
    const d = Math.abs(jt - t);
    if (d < nearestPhaseDist) {
      nearestPhaseDist = d;
      nearestPhase = b;
    }
  });
  document.querySelectorAll(".tl-phase-btn").forEach((b) => b.classList.toggle("active", b === nearestPhase));

  // Localized event badge
  const ev = state.activeEvent || findActiveLocalizedEvent(t);
  const evPill = $("tl-event-pill");
  if (evPill) {
    if (ev) {
      const evLabel = isHi ? ev.label_hi || ev.title_hi || ev.label_en || ev.title_en : ev.label_en || ev.title_en;
      evPill.textContent = evLabel ? `• ${evLabel}` : "";
      evPill.hidden = !evLabel;
    } else {
      evPill.hidden = true;
    }
  }

  // Playback buttons state
  const isPlaying = state.experienceMode === "cinematic" ? state.cinematicPlaying : state.timelinePlaying;
  const playBtn = $("tl-play");
  if (playBtn) {
    playBtn.classList.toggle("is-playing", isPlaying);
    playBtn.dataset.icon=isPlaying?"⏸":"▶";
    playBtn.textContent = isPlaying ? (isHi ? "⏸ रोकें" : "⏸ Pause") : isHi ? "▶ चलाएँ" : "▶ Play";
  }
  const revBtn = $("tl-reverse");
  if (revBtn) {
    revBtn.classList.toggle("active", state.timelineDirection < 0);
    revBtn.setAttribute("aria-pressed", state.timelineDirection < 0 ? "true" : "false");
  }
  if ($("tl-speed-select")) {
    $("tl-speed-select").value = String(state.timelineSpeed);
  }

  // Sync variant quick buttons in Tools drawer
  if (m) {
    const isRestored = t >= 0.45 && t <= 0.56;
    const isPresent = t >= 0.94;
    document.querySelectorAll("#variant-mode-group button").forEach((b) => {
      if (isRestored) b.classList.toggle("active", b.dataset.variant === "restored");
      else if (isPresent) b.classList.toggle("active", b.dataset.variant === "evidence");
      else b.classList.remove("active");
    });
  }

  // Sync Split Comparison Left dropdown if active
  if (state.compareEnabled) {
    syncCompareOverlayUI();
  }
}

function updateStageLoadingIndicator(info) {
  const pill = $("tl-loading-pill");
  if (!pill) return;
  const isHi = state.lang === "hi";
  if (!info || (!info.loading && !info.error)) {
    pill.hidden = true;
    pill.classList.remove("is-error");
    return;
  }
  pill.hidden = false;
  if (info.error) {
    pill.classList.add("is-error");
    pill.textContent = isHi ? `3D लोड त्रुटि (${info.stageId || ""})` : `Asset error (${info.stageId || ""})`;
    return;
  }
  pill.classList.remove("is-error");
  const prog = info.total > 0 ? ` ${info.loaded}/${info.total}` : "";
  pill.textContent = isHi ? `3D लोड हो रहा है${prog}…` : `Streaming${prog}…`;
}

function maybeNarrateCurrentMilestone() {
  if (!state.audioNarration) return;
  const ms = getMilestones();
  const m = ms[state.activeMilestoneIdx];
  if (!m) return;
  const isHi = state.lang === "hi";
  const text = `${isHi ? m.period_hi || m.period_en : m.period_en}. ${isHi ? m.label_hi : m.label_en}. ${
    isHi ? m.summary_hi : m.summary_en
  }`;
  audioXr.narrateMilestone(text, state.lang, `ms-${m.id}-${state.lang}`);
}

function applyTimelineTInternal(t, { fromEngine = false, opts = {} } = {}) {
  const clamped = Math.max(0, Math.min(1, Number(t) || 0));
  const prevIdx = state.activeMilestoneIdx;
  state.timelineT = clamped;
  $("view-now").setAttribute("aria-pressed",String(clamped>.99));
  $("view-complete").setAttribute("aria-pressed",String(clamped>=.455&&clamped<.54));
  const nextIdx = findNearestMilestoneIndex(clamped);
  state.activeMilestoneIdx = nextIdx;
  state.activeEvent = findActiveLocalizedEvent(clamped);

  if (!fromEngine && engine) {
    if (typeof engine.setTimelineT === "function") {
      engine.setTimelineT(clamped, opts);
    } else {
      const m = getMilestones()[nextIdx];
      if (m && typeof engine.setHistoricalEpoch === "function") {
        engine.setHistoricalEpoch(m);
      }
    }
    if (state.compareEnabled) {
      pushComparisonStateToEngine();
    }
  }

  if (state.audioAmbience) {
    audioXr.setTimelineAmbience(clamped);
  }
  if (nextIdx !== prevIdx) {
    maybeNarrateCurrentMilestone();
  }

  // Update cinematic chapter UI if in cinematic mode and engine didn't push a chapter explicitly
  if (state.experienceMode === "cinematic") {
    syncCinematicChapterFromT(clamped);
  }

  syncTimelineUI({ updateScrubber: true });
  refreshPerfReadout();
}

function setTimelineT(t, opts = {}) {
  const clamped = Math.max(0, Math.min(1, Number(t) || 0));
  if (opts.animate && typeof engine?.setTimelineT === "function") {
    engine.setTimelineT(clamped, {
      ...opts,
      animate: true,
      updateCamera: state.experienceMode === "cinematic",
    });
    return state.timelineT;
  }
  if (state.experienceMode === "cinematic" && typeof engine?.cinematicSeekT === "function") {
    engine.cinematicSeekT(clamped);
    applyTimelineTInternal(clamped, { fromEngine: true, opts });
    return state.timelineT;
  }
  applyTimelineTInternal(clamped, { fromEngine: false, opts });
  return state.timelineT;
}

function jumpToMilestone(idxOrKey, opts = {}) {
  const idx = resolveMilestoneIndex(idxOrKey);
  const ms = getMilestones();
  const m = ms[idx];
  if (!m) return Promise.resolve(null);
  queueTelemetry("timeslider", m.year || Math.round(m.t * 1000));
  const shouldAnimate = opts.animate !== false;
  if (typeof engine?.jumpToMilestone === "function") {
    engine.jumpToMilestone(m.id || idx, {
      ...opts,
      animate: shouldAnimate,
      updateCamera: state.experienceMode === "cinematic",
    });
    if (!shouldAnimate || Math.abs(m.t - state.timelineT) <= 1e-4) {
      applyTimelineTInternal(m.t, { fromEngine: true, opts });
    }
    return Promise.resolve(m);
  }
  if (state.experienceMode === "cinematic" && typeof engine?.cinematicSeekT === "function") {
    engine.cinematicSeekT(m.t);
    applyTimelineTInternal(m.t, { fromEngine: true, opts });
    return Promise.resolve(m);
  }
  applyTimelineTInternal(m.t, { fromEngine: false, opts });
  return Promise.resolve(m);
}

function stepMilestone(delta) {
  const ms = getMilestones();
  if (!ms.length) return;
  const next = Math.max(0, Math.min(ms.length - 1, state.activeMilestoneIdx + (delta >= 0 ? 1 : -1)));
  jumpToMilestone(next);
}

/* Fallback RAF loop ONLY if engine does not provide native continuous playback */
function stopFallbackPlaybackLoop() {
  if (state.fallbackRafId) {
    cancelAnimationFrame(state.fallbackRafId);
    state.fallbackRafId = null;
  }
}

function startFallbackPlaybackLoop() {
  stopFallbackPlaybackLoop();
  state.fallbackLastMs = performance.now();
  const tick = (now) => {
    if (!state.timelinePlaying) {
      state.fallbackRafId = null;
      return;
    }
    const dt = Math.min(0.1, (now - state.fallbackLastMs) / 1000);
    state.fallbackLastMs = now;
    const rate = (1/90) * state.timelineSpeed * state.timelineDirection;
    let nextT = state.timelineT + dt * rate;
    if (nextT >= 1) {
      nextT = 1;
      state.timelinePlaying = false;
    } else if (nextT <= 0) {
      nextT = 0;
      state.timelinePlaying = false;
    }
    applyTimelineTInternal(nextT, { fromEngine: false });
    if (state.timelinePlaying) {
      state.fallbackRafId = requestAnimationFrame(tick);
    } else {
      state.fallbackRafId = null;
      syncTimelineUI();
    }
  };
  state.fallbackRafId = requestAnimationFrame(tick);
}

function playTimeline() {
  if (state.experienceMode === "cinematic") return cinematicPlay();
  if (state.timelineDirection > 0 && state.timelineT >= 0.999) {
    setTimelineT(0);
  } else if (state.timelineDirection < 0 && state.timelineT <= 0.001) {
    setTimelineT(1);
  }
  state.timelinePlaying = true;
  if (typeof engine?.playTimeline === "function") {
    engine.playTimeline({ speed: state.timelineSpeed, direction: state.timelineDirection });
  } else if (typeof engine?.setPlaybackState === "function") {
    engine.setPlaybackState({ playing: true, speed: state.timelineSpeed, direction: state.timelineDirection });
  } else {
    startFallbackPlaybackLoop();
  }
  syncTimelineUI();
}

function pauseTimeline() {
  if (state.experienceMode === "cinematic") return cinematicPause();
  state.timelinePlaying = false;
  stopFallbackPlaybackLoop();
  if (typeof engine?.pauseTimeline === "function") {
    engine.pauseTimeline();
  } else if (typeof engine?.setPlaybackState === "function") {
    engine.setPlaybackState({ playing: false });
  }
  syncTimelineUI();
}

function toggleTimelinePlay() {
  if (state.experienceMode === "cinematic") return cinematicTogglePlay();
  if (state.timelinePlaying) pauseTimeline();
  else playTimeline();
}

function restartTimeline() {
  if (state.experienceMode === "cinematic") return cinematicRestart();
  state.timelineDirection = 1;
  if (typeof engine?.restartTimeline === "function") {
    engine.restartTimeline();
  } else if (typeof engine?.restartPlayback === "function") {
    engine.restartPlayback();
  } else {
    setTimelineT(0);
    playTimeline();
  }
  state.timelinePlaying = true;
  syncTimelineUI();
}

function setTimelineSpeed(speed) {
  const s = [0.25, 0.5, 1, 2, 4].includes(Number(speed)) ? Number(speed) : 1;
  state.timelineSpeed = s;
  if (state.experienceMode === "cinematic") {
    engine?.cinematicSetSpeed?.(s);
    engine?.setPlaybackState?.({ speed: s });
  } else {
    engine?.setTimelineSpeed?.(s);
    engine?.setPlaybackState?.({ speed: s });
  }
  syncTimelineUI();
}

function setTimelineDirection(dir) {
  const d = dir < 0 ? -1 : 1;
  state.timelineDirection = d;
  if (state.experienceMode === "cinematic") {
    engine?.cinematicSetDirection?.(d);
    engine?.setPlaybackState?.({ direction: d });
  } else {
    engine?.setTimelineDirection?.(d);
    engine?.setPlaybackState?.({ direction: d });
  }
  syncTimelineUI();
}

/* ==========================================================================
   VERSION 2: DEDICATED CINEMATIC HISTORICAL DOCUMENTARY MODE
   ========================================================================== */
function clearCinematicAutoHide() {
  if (state.cinematicHideTimer) {
    clearTimeout(state.cinematicHideTimer);
    state.cinematicHideTimer = null;
  }
  document.body.classList.remove("cinematic-controls-hidden");
}

function bumpCinematicUiActivity() {
  if (state.experienceMode !== "cinematic") {
    clearCinematicAutoHide();
    return;
  }
  document.body.classList.remove("cinematic-controls-hidden");
  if (state.cinematicHideTimer) clearTimeout(state.cinematicHideTimer);
  if (state.cinematicPlaying && !state.pointerOverHud && !state.contextOpen) {
    state.cinematicHideTimer = setTimeout(() => {
      if (state.experienceMode === "cinematic" && state.cinematicPlaying && !state.pointerOverHud && !state.contextOpen) {
        document.body.classList.add("cinematic-controls-hidden");
      }
    }, 3500);
  }
}

const ROMAN_NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"];

function renderCinematicChapterPills() {
  const wrap = $("tl-quick-chapters");
  if (!wrap) return;
  wrap.hidden = state.experienceMode !== "cinematic";
  wrap.innerHTML = "";
  const chapters = state.cinematicChapters || FALLBACK_CINEMATIC_CHAPTERS;
  chapters.forEach((ch, idx) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "tl-ch-pill" + (idx === state.activeChapterIdx ? " active" : "");
    b.textContent = ch.num || ROMAN_NUMERALS[idx] || String(idx + 1);
    b.title = state.lang === "hi" ? ch.title_hi || ch.title_en : ch.title_en;
    b.onclick = () => cinematicJumpToChapter(idx);
    wrap.appendChild(b);
  });
}

function renderCinematicHud() {
  const isCin = state.experienceMode === "cinematic";
  if ($("cinematic-chapter-card")) $("cinematic-chapter-card").hidden = !isCin;
  if ($("cinematic-cam-pill")) $("cinematic-cam-pill").hidden = !isCin;
  if ($("cinematic-caption-bar")) $("cinematic-caption-bar").hidden = !isCin;
  if (!isCin) return;

  const isHi = state.lang === "hi";
  const chapters = state.cinematicChapters || FALLBACK_CINEMATIC_CHAPTERS;
  const ch = chapters[state.activeChapterIdx] || chapters[0];
  if (ch) {
    const numStr = ch.num || ROMAN_NUMERALS[state.activeChapterIdx] || String(state.activeChapterIdx + 1);
    const totalNum = ROMAN_NUMERALS[chapters.length - 1] || String(chapters.length);
    if ($("cin-chapter-num")) {
      $("cin-chapter-num").textContent = isHi
        ? `अध्याय ${numStr} / ${chapters.length}`
        : `CHAPTER ${numStr} / ${totalNum}`;
    }
    if ($("cin-chapter-period")) {
      $("cin-chapter-period").textContent = (isHi ? ch.period_hi || ch.period_en : ch.period_en) || "";
    }
    applyProvenancePill($("cin-chapter-prov"), ch.provenance || "Inferred");
    const isTlHold = Boolean(ch.isTimeLapseHold || ch.lockedTimelapse);
    if ($("cin-timelapse-badge")) {
      $("cin-timelapse-badge").hidden = !isTlHold;
      $("cin-timelapse-badge").textContent = isHi ? "टाइम-लैप्स · स्थिर कैमरा" : "TIME-LAPSE · LOCKED VIEW";
    }
    if ($("cin-chapter-title")) {
      $("cin-chapter-title").textContent = (isHi ? ch.title_hi || ch.title_en : ch.title_en) || "";
    }
    if ($("cin-chapter-subtitle")) {
      $("cin-chapter-subtitle").textContent = (isHi ? ch.subtitle_hi || ch.subtitle_en : ch.subtitle_en) || "";
    }
  }

  // Documentary caption synced to active localized event -> chapter caption -> active milestone summary
  const ms = getMilestones()[state.activeMilestoneIdx];
  const ev = state.activeEvent;
  const capEl = $("cin-caption-text");
  if (capEl) {
    if (ev && (isHi ? ev.description_hi || ev.title_hi || ev.label_hi : ev.description_en || ev.title_en || ev.label_en)) {
      capEl.textContent = isHi
        ? ev.description_hi || ev.title_hi || ev.label_hi
        : ev.description_en || ev.title_en || ev.label_en;
    } else if (ch && (isHi ? ch.caption_hi || ch.caption_en : ch.caption_en)) {
      capEl.textContent = isHi ? ch.caption_hi || ch.caption_en : ch.caption_en;
    } else if (ms) {
      capEl.textContent = isHi ? ms.summary_hi || ms.summary_en : ms.summary_en;
    } else if (ch) {
      capEl.textContent = isHi ? ch.subtitle_hi || ch.subtitle_en : ch.subtitle_en;
    }
  }

  // Camera status pill (Auto vs Manual Override)
  const camPill = $("cinematic-cam-pill");
  if (camPill) {
    camPill.classList.toggle("is-manual", state.cinematicManualOverride);
    if ($("cin-cam-status-text")) {
      $("cin-cam-status-text").textContent = state.cinematicManualOverride
        ? isHi
          ? "मैनुअल कैमरा नियंत्रण"
          : "Manual Camera Override"
        : isHi
        ? "स्वचालित वृत्तचित्र कैमरा"
        : "Auto Documentary Camera";
    }
    if ($("btn-cinematic-resume-cam")) {
      $("btn-cinematic-resume-cam").hidden = !state.cinematicManualOverride;
      $("btn-cinematic-resume-cam").textContent = isHi ? "ऑटो कैमरा पुनः प्रारंभ करें" : "Resume Auto Camera";
    }
  }

  renderCinematicChapterPills();
}

function syncCinematicChapterFromT(t) {
  const chapters = state.cinematicChapters || FALLBACK_CINEMATIC_CHAPTERS;
  const idx = chapters.findIndex((c, i) => {
    const start = Array.isArray(c.tRange) ? c.tRange[0] : typeof c.tStart === "number" ? c.tStart : i / chapters.length;
    const end = Array.isArray(c.tRange) ? c.tRange[1] : typeof c.tEnd === "number" ? c.tEnd : (i + 1) / chapters.length;
    return t >= start && (t < end || i === chapters.length - 1);
  });
  if (idx >= 0 && idx !== state.activeChapterIdx) {
    state.activeChapterIdx = idx;
  }
  renderCinematicHud();
}

function setExperienceMode(mode, opts = {}) {
  const next = mode === "cinematic" ? "cinematic" : "interactive";
  const fromEngine = Boolean(opts.fromEngine);
  state.experienceMode = next;
  const isCin = next === "cinematic";

  document.body.classList.toggle("mode-cinematic", isCin);
  document.body.classList.toggle("mode-interactive", !isCin);
  $("mode-interactive-btn")?.classList.toggle("active", !isCin);
  $("mode-interactive-btn")?.setAttribute("aria-selected", !isCin ? "true" : "false");
  $("mode-cinematic-btn")?.classList.toggle("active", isCin);
  $("mode-cinematic-btn")?.setAttribute("aria-selected", isCin ? "true" : "false");

  if (isCin) {
    setToolsDrawerOpen(false);
    closeElementInspector({ notifyEngine: !fromEngine });
    if ($("right-inspector")) $("right-inspector").hidden = true;
    if (state.compareEnabled) setComparisonEnabled(false);
    closeAllModals();

    const engineChapters = engine?.getCinematicChapters?.();
    if (Array.isArray(engineChapters) && engineChapters.length > 0) {
      state.cinematicChapters = engineChapters;
    }
    state.cinematicManualOverride = false;
    state.cinematicPlaying = opts.autoPlay !== false;
    if (!fromEngine) {
      if (typeof engine?.setExperienceMode === "function") {
        engine.setExperienceMode("cinematic", opts);
      } else if (opts.autoPlay !== false) {
        state.timelineT = 0;
        state.timelinePlaying = true;
        startFallbackPlaybackLoop();
      }
    }
    renderCinematicHud();
    bumpCinematicUiActivity();
  } else {
    clearCinematicAutoHide();
    state.cinematicPlaying = false;
    state.cinematicManualOverride = false;
    stopFallbackPlaybackLoop();
    if (!fromEngine) {
      engine?.setExperienceMode?.("interactive", opts);
    }
    renderCinematicHud();
  }
  syncTimelineUI();
  syncMuseum();
}

function cinematicPlay() {
  state.cinematicPlaying = true;
  if (typeof engine?.cinematicPlay === "function") engine.cinematicPlay();
  else {
    state.timelinePlaying = true;
    startFallbackPlaybackLoop();
  }
  syncTimelineUI();
  bumpCinematicUiActivity();
}

function cinematicPause() {
  state.cinematicPlaying = false;
  stopFallbackPlaybackLoop();
  if (typeof engine?.cinematicPause === "function") engine.cinematicPause();
  clearCinematicAutoHide();
  syncTimelineUI();
}

function cinematicTogglePlay() {
  if (state.cinematicPlaying) cinematicPause();
  else cinematicPlay();
}

function cinematicRestart() {
  state.timelineDirection = 1;
  state.cinematicPlaying = true;
  state.cinematicManualOverride = false;
  if (typeof engine?.cinematicRestart === "function") {
    engine.cinematicRestart();
  } else if (typeof engine?.restartPlayback === "function") {
    engine.restartPlayback();
  } else {
    setTimelineT(0);
    cinematicPlay();
  }
  renderCinematicHud();
  syncTimelineUI();
  bumpCinematicUiActivity();
}

function cinematicJumpToChapter(idxOrId) {
  const chapters = state.cinematicChapters || FALLBACK_CINEMATIC_CHAPTERS;
  let idx = typeof idxOrId === "number" ? idxOrId : chapters.findIndex((c) => c.id === idxOrId);
  if (idx < 0 || idx >= chapters.length) idx = 0;
  state.activeChapterIdx = idx;
  if (typeof engine?.cinematicJumpToChapter === "function") {
    engine.cinematicJumpToChapter(idx);
  } else {
    const ch = chapters[idx];
    if (ch && typeof ch.tStart === "number") applyTimelineTInternal(ch.tStart);
  }
  renderCinematicHud();
  bumpCinematicUiActivity();
}

function cinematicSetManualOverride(isManual) {
  state.cinematicManualOverride = Boolean(isManual);
  engine?.cinematicSetManualOverride?.(state.cinematicManualOverride);
  engine?.setCinematicCameraMode?.(state.cinematicManualOverride ? "manual" : "auto");
  renderCinematicHud();
}

/* ==========================================================================
   SAME-CAMERA TWO-PERIOD SPLIT COMPARISON
   ========================================================================== */
function populateCompareSelects() {
  const ms = getMilestones();
  const isHi = state.lang === "hi";
  const leftSel = $("compare-left-select");
  const rightSel = $("compare-right-select");
  if (!leftSel || !rightSel || !ms.length) return;

  const buildOpts = (sel) => {
    sel.innerHTML = "";
    ms.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = String(m.t);
      const per = isHi ? m.period_hi || m.period_en : m.period_en;
      const sh = isHi ? m.short_label_hi || m.label_hi : m.short_label_en || m.label_en;
      opt.textContent = `${per} · ${sh}`;
      sel.appendChild(opt);
    });
  };
  buildOpts(leftSel);
  buildOpts(rightSel);
  syncCompareOverlayUI();
}

function syncCompareOverlayUI() {
  const ms = getMilestones();
  if (!ms.length) return;
  const leftIdx = findNearestMilestoneIndex(state.timelineT);
  const rightIdx = findNearestMilestoneIndex(state.compareRightT);
  const leftM = ms[leftIdx];
  const rightM = ms[rightIdx];

  if ($("compare-left-select") && leftM) $("compare-left-select").value = String(leftM.t);
  if ($("compare-right-select") && rightM) $("compare-right-select").value = String(rightM.t);
  if (leftM) applyProvenancePill($("compare-left-prov"), leftM.provenance);
  if (rightM) applyProvenancePill($("compare-right-prov"), rightM.provenance);

  const div = $("compare-divider");
  if (div) {
    const pct = Math.round(state.compareSplitRatio * 100);
    div.style.left = `${(state.compareSplitRatio * 100).toFixed(2)}%`;
    div.setAttribute("aria-valuenow", String(pct));
  }
}

function pushComparisonStateToEngine() {
  engine?.setComparisonState?.({
    enabled: state.compareEnabled,
    leftT: state.timelineT,
    rightT: state.compareRightT,
    compareT: state.compareRightT,
    splitRatio: state.compareSplitRatio,
  });
}

function setComparisonEnabled(enabled, opts = {}) {
  const next = Boolean(enabled);
  if (next && state.experienceMode === "cinematic") {
    setExperienceMode("interactive");
  }
  if (!next && state.whatIfView) {
    const previous=state.whatIfView.t;
    state.whatIfView=null;
    $("condition-return").hidden=true;
    setTimelineT(previous);
  }
  state.compareEnabled = next;
  if (typeof opts.compareT === "number") state.compareRightT = Math.max(0, Math.min(1, opts.compareT));
  else if (typeof opts.rightT === "number") state.compareRightT = Math.max(0, Math.min(1, opts.rightT));
  else if (next) {
    // Smart default comparison pair: Present Day (1.0) vs Completed Original (0.475)
    state.compareRightT = state.timelineT > 0.7 ? 0.475 : 1.0;
  }
  if (typeof opts.leftT === "number") {
    setTimelineT(opts.leftT);
  }
  if (typeof opts.splitRatio === "number") {
    state.compareSplitRatio = Math.max(0.05, Math.min(0.95, opts.splitRatio));
  }

  if ($("compare-overlay")) $("compare-overlay").hidden = !state.compareEnabled;
  $("btn-toggle-compare")?.classList.toggle("active", state.compareEnabled);
  if (state.compareEnabled) {
    populateCompareSelects();
    syncCompareOverlayUI();
  }
  pushComparisonStateToEngine();
}

/* ==========================================================================
   ARCHITECTURAL ELEMENT INSPECTION CARD (Click 3D Elements)
   ========================================================================== */
function resolveElementReferencePhoto(el) {
  const rawUrl = String(el?.photoUrl || "");
  const isMaterialSwatch = !rawUrl || /\/textures\//i.test(rawUrl);
  const photosMap = state.bootstrap?.photos || {};
  const hay = `${el?.id || ""} ${el?.category || ""} ${el?.name_en || ""}`.toLowerCase();

  const pickSitePhoto = (imgId, fallbackTarget, defaultCaptionEn, defaultCaptionHi) => {
    const meta = photosMap[imgId];
    const isHi = state.lang === "hi";
    if (meta?.url) {
      return {
        url: meta.url,
        caption: isHi
          ? `स्थल छायाचित्र · ${meta.id} (${meta.license || "CC BY-SA 4.0"})`
          : `Site Reference Photo · ${meta.id} (${meta.license || "CC BY-SA 4.0"})`,
      };
    }
    return {
      url: fallbackTarget,
      caption: isHi ? defaultCaptionHi : defaultCaptionEn,
    };
  };

  if (!isMaterialSwatch) {
    return { url: rawUrl, caption: el?.photoCaption || "" };
  }
  if (/shikhara|amalaka|sukanasa|tower|spire|kalasha|karna|breach/.test(hay)) {
    return pickSitePhoto("IMG-077", "/assets/targets/target-05-west-rear.jpg", "Navāṇḍaka Śikhara & West Flank Study", "नवांडक शिखर एवं पश्चिमी भाग");
  }
  if (/sanctum|garbhagriha|doorway|jina|iron|rail|strut|shrine/.test(hay)) {
    return pickSitePhoto("IMG-015", "/assets/targets/target-02-interior-hall.jpg", "Garbhagṛha Sanctum & Doorway", "गर्भगृह एवं प्रवेश द्वार");
  }
  if (/pillar|column|capital|p1|p2|p3|p4/.test(hay)) {
    return pickSitePhoto("IMG-014", "/assets/targets/target-01-east-front.jpg", "Carved Ghaṭa-Pallava Pillar Detail", "उत्कीर्ण घट-पल्लव स्तंभ");
  }
  if (/balcon|south|jali|bhadra|crest|jangha|wall|plinth/.test(hay)) {
    return pickSitePhoto("IMG-063", "/assets/targets/target-03-south-elevation.jpg", "South Elevation, Balconies & Plinth", "दक्षिणी भित्ति, वातायन एवं अधिष्ठान");
  }
  if (/hall|mandapa|pier|interior|ceiling|dome|antarala|lintel|rubble/.test(hay)) {
    return pickSitePhoto("IMG-018", "/assets/targets/target-02-interior-hall.jpg", "Gūḍhamaṇḍapa Hall Interior & Conservation Piers", "गूढ़मंडप आंतरिक कक्ष एवं संरक्षण स्तंभ");
  }
  if (/rock|cliff|terrace|revetment|retaining|stair|step|railing|courtyard|parapet|quarry|kiosk|number/.test(hay)) {
    return pickSitePhoto("IMG-168", "/assets/targets/target-04-southeast-aerial.jpg", "Hillside Cliff, Retaining Wall & Approach Terrace", "विंध्यन चट्टान, पुश्ता दीवार एवं चबूतरा");
  }
  if (/porch|entrance|grille|portal|east|front|scaffold|hoist|ramp/.test(hay)) {
    return pickSitePhoto("IMG-109", "/assets/targets/target-01-east-front.jpg", "East Entrance & Mukhamandapa Porch", "पूर्वी प्रवेश एवं मुखमंडप");
  }
  return pickSitePhoto("IMG-109", "/assets/targets/target-04-southeast-aerial.jpg", "Maladevi Temple, Gyaraspur", "मालादेवी मंदिर, ग्यारसपुर");
}

function openElementInspector(el) {
  if (!el) {
    closeElementInspector({ notifyEngine: false });
    return;
  }
  state.selectedElement = el;
  const isHi = state.lang === "hi";
  const card = $("element-inspector-card");
  if (!card) return;

  // Avoid overlapping Station Details drawer
  if ($("right-inspector")) $("right-inspector").hidden = true;

  if ($("ei-category")) {
    $("ei-category").textContent = String(el.category || "ARCHITECTURAL ELEMENT").replace(/_/g, " ").toUpperCase();
  }
  applyProvenancePill($("ei-provenance"), el.provenance || el.provenance_layer || "Documented");
  if ($("ei-name")) $("ei-name").textContent = (isHi ? el.name_hi || el.name_en : el.name_en) || el.title || el.id;

  const photoWrap = $("ei-photo-wrap");
  const photoImg = $("ei-photo-img");
  if (photoWrap && photoImg) {
    const resolvedPhoto = resolveElementReferencePhoto(el);
    if (resolvedPhoto?.url) {
      photoImg.src = resolvedPhoto.url;
      photoWrap.hidden = false;
      if ($("ei-photo-caption")) $("ei-photo-caption").textContent = resolvedPhoto.caption || el.photoCaption || "";
    } else {
      photoWrap.hidden = true;
    }
  }

  if ($("ei-significance")) {
    $("ei-significance").textContent =
      (isHi ? el.significance_hi || el.significance_en : el.significance_en) ||
      el.observable_motif ||
      "Architectural component of the c. late 9th-century CE Maladevi Temple at Gyaraspur.";
  }
  if ($("ei-period")) $("ei-period").textContent = (isHi ? el.period_hi || el.period_en : el.period_en) || "c. 850–900 CE";
  if ($("ei-material")) {
    $("ei-material").textContent = (isHi ? el.material_hi || el.material_en : el.material_en) || "Vindhyan buff sandstone (dry-masonry ashlar)";
  }
  if ($("ei-original")) {
    $("ei-original").textContent = (isHi ? el.original_condition_hi || el.original_condition_en : el.original_condition_en) || "Carved Pratihāra stonework";
  }
  if ($("ei-damage")) {
    $("ei-damage").textContent =
      (isHi ? el.damage_restoration_hi || el.damage_restoration_en : el.damage_restoration_en) ||
      el.open_gap ||
      "Monitored under ASI conservation";
  }
  if ($("ei-citation")) {
    $("ei-citation").textContent = el.citation || "29 Aug 2026 Photogrammetric Survey & Encyclopaedia of Jaina Studies Vol. 1";
  }

  card.hidden = false;
}

function closeElementInspector({ notifyEngine = true } = {}) {
  state.selectedElement = null;
  if ($("element-inspector-card")) $("element-inspector-card").hidden = true;
  if (notifyEngine) engine?.clearElementSelection?.();
}

function updateElementHoverHint(el) {
  const pill = $("element-hover-pill");
  if (!pill) return;
  if (!el || state.experienceMode === "cinematic" || state.overlaysHidden) {
    pill.hidden = true;
    return;
  }
  const isHi = state.lang === "hi";
  const name = isHi ? el.name_hi || el.name_en : el.name_en;
  pill.textContent = isHi ? `निरीक्षण के लिए क्लिक करें · ${name}` : `Click to inspect · ${name}`;
  pill.hidden = false;
}

/* ==========================================================================
   TOOLS DRAWER, LAYERS, QUALITY, OVERLAYS & OPT-IN AUDIO
   ========================================================================== */
function setToolsDrawerOpen(open) {
  state.toolsOpen = Boolean(open);
  $("visit-button").setAttribute("aria-expanded",String(state.toolsOpen));
  $("visit-button").hidden=state.toolsOpen;
  if(!open && $("tools-drawer").contains(document.activeElement)) $("visit-button").focus({preventScroll:true});
  if ($("tools-drawer")) $("tools-drawer").hidden = !state.toolsOpen;
  const btn = $("btn-toggle-tools");
  if (btn) {
    btn.classList.toggle("active", state.toolsOpen);
    btn.setAttribute("aria-expanded", state.toolsOpen ? "true" : "false");
  }
}

function setContextDrawerOpen(open) {
  state.contextOpen = Boolean(open);
  if ($("tl-context-drawer")) $("tl-context-drawer").hidden = !state.contextOpen;
  $("tl-context-toggle")?.setAttribute("aria-expanded", state.contextOpen ? "true" : "false");
  if (state.contextOpen) clearCinematicAutoHide();
  else bumpCinematicUiActivity();
}

function setOverlaysHidden(hidden) {
  state.overlaysHidden = Boolean(hidden);
  document.body.classList.toggle("overlays-hidden", state.overlaysHidden);
  if ($("btn-show-overlays")) $("btn-show-overlays").hidden = !state.overlaysHidden;
}

function syncCover(){
  const hi=state.lang==="hi";
  const level=state.layers.vegetation?Math.round(state.layers.vegetationScale*100):0;
  $("plant-label").textContent=hi?"वनस्पति":"Vegetation";
  $("plant-value").textContent=level+"%";
  $("chk-layer-vegetation").checked=level>0;
  document.querySelectorAll("#plant-levels button").forEach((b,i)=>{
    const active=Number(b.dataset.cover)===level;
    b.textContent=(hi?["बंद","कम","आधी","पूरी"]:["Off","Sparse","Half","Full"])[i];
    b.classList.toggle("active",active);
    b.setAttribute("aria-pressed",String(active));
  });
}
function setLayerVisibility(patch = {}) {
  state.layers = { ...state.layers, ...patch };
  const map = {
    originalArchitecture: "chk-layer-original",
    deterioration: "chk-layer-deterioration",
    asiRestoration: "chk-layer-asi",
    constructionStaging: "chk-layer-construction",
    vegetation: "chk-layer-vegetation",
  };
  for (const [k, id] of Object.entries(map)) {
    if ($(id)) $(id).checked = Boolean(state.layers[k]);
  }
  if("vegetation" in patch || "vegetationScale" in patch){
    syncCover();
    savePrefs({vegetation:state.layers.vegetation,vegetationScale:state.layers.vegetationScale});
  }
  engine?.setLayerVisibility?.({ ...state.layers });
}

function setGraphicsQuality(preset, { persist = true } = {}) {
  const next = String(preset).toLowerCase()==="low"?"low":"medium";
  state.graphicsQuality = next;
  if(engine)engine.lotusMedium=next==="medium";
  document.querySelectorAll("#quality-preset-group button").forEach((b) => {
    b.classList.toggle("active", b.dataset.quality === next);
  });
  if ($("quality-active-label")) {
    $("quality-active-label").textContent = next.charAt(0).toUpperCase() + next.slice(1);
  }
  if(engine?.xrController?.active){
    // Retain XR framebuffer and scene budgets, restore the selected tier on exit.
    const snapshot=engine.xrController.desktopSnapshot;
    if(snapshot)snapshot.qualityKey=next==="medium"?"ultra":"low";
    engine.markDirty();
  }else engine?.setQualityPreset?.(next==="medium" ? "ultra" : "low");
  if (persist) savePrefs({ graphicsQuality: next });
  refreshPerfReadout();
}

function syncAudioUI() {
  const isHi = state.lang === "hi";
  const anyOn = state.audioAmbience || state.audioNarration;
  if ($("chk-audio-ambience")) $("chk-audio-ambience").checked = state.audioAmbience;
  if ($("chk-audio-narration")) $("chk-audio-narration").checked = state.audioNarration;
  const btn = $("btn-sound-toggle");
  if (btn) {
    btn.classList.toggle("active", anyOn);
    btn.setAttribute("aria-pressed", anyOn ? "true" : "false");
  }
  if ($("lbl-btn-sound")) {
    $("lbl-btn-sound").textContent = anyOn ? (isHi ? "ध्वनि सक्रिय" : "Sound On") : isHi ? "ध्वनि बंद" : "Sound Off";
  }
  if ($("sound-wave-path")) {
    $("sound-wave-path").setAttribute("opacity", anyOn ? "1" : "0.28");
  }
}

function setAudioAmbience(enabled) {
  state.audioAmbience = Boolean(enabled);
  audioXr.setAmbienceEnabled(state.audioAmbience, state.timelineT);
  syncAudioUI();
}

function setAudioNarration(enabled) {
  state.audioNarration = Boolean(enabled);
  audioXr.setNarrationEnabled(state.audioNarration);
  if (state.audioNarration) maybeNarrateCurrentMilestone();
  syncAudioUI();
}

/* ==========================================================================
   TELEMETRY READOUT, POI RAIL & STATION INSPECTOR
   ========================================================================== */
function formatProximityReadout(fps, lod) {
  const prox = lod?.proximity || engine?.getProximityState?.();
  const qTag = state.graphicsQuality.toUpperCase();
  if (prox) {
    const lbl = state.lang === "hi" ? prox.tierLabelHi : prox.tierLabel;
    return `${fps} FPS · ${qTag} · T${prox.tier} ${lbl} (${prox.templeSurfaceDistM}m)`;
  }
  return `${fps} FPS · ${qTag} · ${((lod?.totalEffectiveV57Triangles || 0) / 1e6).toFixed(1)}M v57`;
}

function refreshPerfReadout() {
  const el = $("status-perf-readout");
  if (!el || !engine) return;
  el.textContent = formatProximityReadout(engine.metrics?.fps || 60, engine.getLodSummary?.());
}

function buildPoiRailAndLabels() {
  const rail = $("poi-rail-list");
  const layer = $("poi-labels-layer");
  if (!rail || !layer || !state.bootstrap?.pois) return;
  rail.innerHTML = "";
  layer.innerHTML = "";
  state.poiLabelEls.clear();

  for (const poi of state.bootstrap.pois) {
    const num = String(poi.order).padStart(2, "0");
    const title = shortTitle(poi);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "poi-rail-item" + (poi.id === state.activePoiId ? " active" : "");
    btn.dataset.poi = poi.id;
    btn.innerHTML = `<span class="poi-num">${num}</span><span>${title}</span>`;
    btn.onclick = () => {
      selectPoi(poi.id, { fly: true, isDeviation: true });
      closeElementInspector({ notifyEngine: false });
      if ($("right-inspector")) $("right-inspector").hidden = false;
    };
    rail.appendChild(btn);

    const pin = document.createElement("button");
    pin.type = "button";
    pin.className = "temple-label" + (poi.id === state.activePoiId ? " active" : "");
    pin.innerHTML = `<span>${num}</span><span class="pin-text">${title}</span>`;
    pin.onclick = () => {
      selectPoi(poi.id, { fly: true, isDeviation: true });
      closeElementInspector({ notifyEngine: false });
      if ($("right-inspector")) $("right-inspector").hidden = false;
    };
    layer.appendChild(pin);
    state.poiLabelEls.set(poi.id, pin);
  }
}

function renderInspector() {
  const poi = getPoi(state.activePoiId);
  if (!poi) return;
  const isHi = state.lang === "hi";

  if ($("inspector-plate-img")) $("inspector-plate-img").src = poi.diagram || "/assets/gpu-renders/rtx-target1-east-front.png";
  if ($("inspector-plate-caption")) {
    $("inspector-plate-caption").textContent = state.bootstrap?.static_hosting
      ? "PRE-RENDERED STUDY PLATE"
      : poi.diagram?.includes("gpu-renders")
      ? "RTX 3050 OPTIX RAY-TRACED PLATE"
      : "v57 INSPECTION ARCHIVE";
  }
  if ($("inspector-eyebrow")) $("inspector-eyebrow").textContent = isHi ? "प्रतिहार स्थापत्य · v57 अध्ययन" : `ARCHITECTURE · ${poi.period.toUpperCase()}`;
  if ($("inspector-title")) $("inspector-title").textContent = shortTitle(poi);
  if ($("inspector-subtitle")) {
    $("inspector-subtitle").textContent = isHi
      ? `${(poi.v57_triangles / 1e6).toFixed(2)}M v57 स्रोत त्रिभुज · ${poi.v57_collections.length} संग्रह`
      : `${(poi.v57_triangles / 1e6).toFixed(2)}M v57 source triangles · ${poi.v57_collections.length} collections`;
  }

  document.querySelectorAll(".u-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.itab === state.inspectorTab);
  });

  const body = $("inspector-body");
  if (!body) return;
  if (state.inspectorTab === "overview") {
    body.innerHTML = `
      <p style="margin:0 0 9px">${isHi ? poi.depth.d1_hi : poi.depth.d1_en}</p>
      <p style="margin:0">${isHi ? poi.depth.d2_hi : poi.depth.d2_en}</p>
    `;
  } else if (state.inspectorTab === "deeper") {
    body.innerHTML = `
      <p style="margin:0 0 9px">${isHi ? poi.depth.d3_hi : poi.depth.d3_en}</p>
      <p style="margin:0 0 8px;color:var(--ink)">${isHi ? poi.depth.d4_hi : poi.depth.d4_en}</p>
      <div style="font-size:10px;color:var(--quiet)">Collections: <code>${poi.v57_collections.join(", ")}</code></div>
    `;
  } else {
    body.innerHTML = `
      <p style="margin:0 0 8px">${isHi ? poi.depth.d3_hi : poi.depth.d3_en}</p>
      <button class="secondary-btn" type="button" id="btn-inline-open-research" style="width:100%">
        Open Photo Split, Video &amp; Archive Search
      </button>
    `;
    $("btn-inline-open-research").onclick = () => openModal("modal-research");
  }

  const labels=isHi ? ["परिचय","तकनीक","स्रोत"] : ["Overview","Technical","Sources"];
  document.querySelectorAll(".u-tab").forEach((b,i)=>{b.textContent=labels[i];b.setAttribute("aria-pressed",String(b.dataset.itab===state.inspectorTab));});
  $("btn-why-rec").textContent=tr("Why this recommendation?","यह सुझाव क्यों?");
  $("btn-open-voice-modal").textContent=tr("Narrator and reading level ›","वाचक और विवरण स्तर ›");
  if ($("lbl-listen-btn")) $("lbl-listen-btn").textContent = isHi ? "इस स्थान का विवरण सुनें" : "Listen to narration";
}

function selectPoi(poiId, { fly = true, isDeviation = false } = {}) {
  const prevDwell = (performance.now() - state.poiEnteredAt) / 1000;
  if (prevDwell >= 1.5) {
    queueTelemetry("dwell", Number(prevDwell.toFixed(1)), { poiId: state.activePoiId });
  }
  if(isDeviation && state.activeGuide && !state.activeGuide.stops.includes(poiId)) endGuide();
  if (isDeviation && state.activeGuide && state.activeGuide.stops[state.activeTourIndex]!==poiId) queueTelemetry("path_deviation",1,{poiId});
  queueTelemetry("visit",1,{poiId});

  state.activePoiId = poiId;
  state.poiEnteredAt = performance.now();

  document.querySelectorAll(".poi-rail-item").forEach((el) => {
    el.classList.toggle("active", el.dataset.poi === poiId);
  });
  for (const [id, pin] of state.poiLabelEls.entries()) {
    pin.classList.toggle("active", id === poiId);
  }

  const poi = getPoi(poiId);
  if (fly && engine && poi) {
    engine.flyToPoi(poi);
    if (state.audioAmbience) audioXr.playSpatialChimeAt(poi.position);
  }
  renderInspector();
  broadcastPose();
  flushTelemetryAndRefreshXai();
}

/* ==========================================================================
   XAI, RESEARCH ARCHIVE, VOICE, GPU, KNOWLEDGE GRAPH & MULTI-USER SYNC
   ========================================================================== */
let recGeneration=0;
async function refreshRecommendations() {
  const generation=++recGeneration, permission=state.consented;
  try {
    const bundle = await apiPost("/api/recommend", {
      userId: USER_ID,
      lang: state.lang,
      method: state.xaiMethod,
      currentPoiId: state.activePoiId,
    });
    if (generation !== recGeneration || permission !== state.consented) return;
    if (state.consented && !bundle.personalized) {
      state.consented=false;
      state.pendingEvents=[];
      state.consentDecided=false;
      if (!$("museum-menu").open && !$("consent-modal").open) showPrivacy();
    }
    state.xaiBundle = bundle;
    const list = bundle.recommendations;
    const nextRec = bundle.personalized ? list.find(r=>r.poi_id!==state.activePoiId) || list[0] :
      list[(list.findIndex(r=>r.poi_id===state.activePoiId)+1)%list.length];
    if (nextRec) {
      if ($("modal-xai").hidden) state.explainedPoiId = nextRec.poi_id;
      state.nextPoiId=nextRec.poi_id;
      const p = getPoi(nextRec.poi_id);
      if ($("next-rec-title")) $("next-rec-title").textContent = shortTitle(p);
      if ($("next-rec-sub")) {
        $("next-rec-sub").textContent = !bundle.personalized ? tr("Curated route · private","निजी निर्देशित यात्रा") : `${Math.round(nextRec.score * 100)}% match · ${
          state.lang === "hi" ? bundle.narrative_depth.label_hi : bundle.narrative_depth.label_en
        }`;
      }
    }
    if ($("modal-xai") && !$("modal-xai").hidden) renderXaiModal();
  } catch {}
}

function renderXaiModal() {
  const b = state.xaiBundle;
  if (!b) return;
  const isHi = state.lang === "hi";
  const rec = b.recommendations.find((r) => r.poi_id === state.explainedPoiId) || b.recommendations[0];
  if (!rec) return;
  const xai = rec.xai;
  const poi = getPoi(rec.poi_id);

  $("xai-modal-poi-title").textContent = shortTitle(poi);
  $("xai-modal-nlg").textContent = xai.active_explanation;
  $("modal-xai").classList.toggle("baseline-only",!b.personalized);
  $("xai-depth").textContent=b.personalized ? tr("Narrative depth","विवरण स्तर")+" · "+Math.round(b.narrative_depth.narrative_depth_score*100)+"/100" : tr("Private visit · curated order","निजी यात्रा · निर्धारित क्रम");
  $("btn-xai-shap").classList.toggle("active", state.xaiMethod === "SHAP");
  $("btn-xai-lime").classList.toggle("active", state.xaiMethod === "LIME");
  $("xai-persona-tag").textContent = isHi ? b.narrative_depth.label_hi : b.narrative_depth.label_en;

  const basePts = (xai.base_value ?? 0.5) * 100;
  const totalPts = (xai.prediction ?? rec.score) * 100;
  const deltaPts = totalPts - basePts;
  $("xai-metric-base").textContent = basePts.toFixed(1);
  $("xai-metric-delta").textContent = `${deltaPts >= 0 ? "+" : ""}${deltaPts.toFixed(1)}`;
  $("xai-metric-total").textContent = totalPts.toFixed(1);
  $("xai-equation-banner").textContent = `${basePts.toFixed(2)} ${deltaPts >= 0 ? "+" : "-"} ${Math.abs(deltaPts).toFixed(2)} = ${totalPts.toFixed(2)}${
    xai.local_fidelity_r2 ? `   (LIME Local R² = ${xai.local_fidelity_r2.toFixed(3)})` : ""
  }`;

  const barsEl = $("xai-modal-bars");
  barsEl.innerHTML = "";
  for (const f of (xai.features || []).slice(0, 6)) {
    const pts = f.impact * 100;
    const widthPct = Math.min(100, Math.max(3, Math.abs(pts) * 3.4));
    const item = document.createElement("div");
    item.innerHTML = `
      <div class="bar-item-top">
        <span>${isHi ? f.label_hi : f.label_en}</span>
        <strong>${pts >= 0 ? "+" : ""}${pts.toFixed(2)}</strong>
      </div>
      <div class="bar-track">
        <div class="bar-fill ${pts < 0 ? "negative" : ""}" style="width:${widthPct}%"></div>
      </div>
    `;
    barsEl.appendChild(item);
  }

  const wi = xai.what_if_suggestion;
  const focus = b.user_features?.find(f=>/decay|conserv/i.test(f.key));
  const suggested = focus?.value>=.34 || wi;
  const target = suggested ? (wi?.poi_id || "gudhamandapa-hall") : state.activePoiId;
  $("xai-whatif-card").hidden=false;
  $("xai-whatif-text").textContent=(suggested
    ? tr("Your conservation or construction signals suggest this comparison. ","संरक्षण या निर्माण में आपकी रुचि से यह तुलना सुझाई गई है। ")
    : tr("Optional study. ","वैकल्पिक अध्ययन। "))+
    shortTitle(getPoi(target))+" · "+(wi ? tr(wi.narrative_en,wi.narrative_hi) : tr("Compare surviving masonry and roof losses with an inferred intact state. A specific cause of collapse is not established.","बची हुई चिनाई और छत की क्षति की तुलना अनुमानित पूर्ण रूप से करें। ध्वंस का निश्चित कारण ज्ञात नहीं है।"));
  $("btn-xai-apply-whatif").textContent=tr("Compare present and reconstructed views","वर्तमान और अनुमानित रूप की तुलना");
  $("btn-xai-apply-whatif").onclick=()=>{closeAllModals();compareCondition(target);};

  const allGrid = $("xai-ranked-all");
  allGrid.innerHTML = "";
  b.recommendations.forEach((r, i) => {
    const rp = getPoi(r.poi_id);
    const card = document.createElement("div");
    card.className = "white-card";
    card.style.padding = "11px 13px";
    card.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center">
        <strong>#${i + 1} · ${shortTitle(rp)}</strong>
        <span class="status-pill-rust">${b.personalized ? Math.round(r.score*100)+" pts" : tr("Tour","यात्रा")}</span>
      </div>
      <div style="display:flex;gap:8px;margin-top:8px">
        <button class="choice-button" type="button" data-visit="${r.poi_id}">Visit in 3D ↗</button>
        <button class="choice-button" type="button" data-explain="${r.poi_id}">Inspect XAI</button>
      </div>
    `;
    card.querySelector(`[data-visit="${r.poi_id}"]`).onclick = () => {
      closeAllModals();
      selectPoi(r.poi_id, { fly: true });
    };
    card.querySelector(`[data-explain="${r.poi_id}"]`).onclick = () => {
      state.explainedPoiId = r.poi_id;
      queueTelemetry("why_this",1,{poiId:r.poi_id});
      document.querySelector("#modal-xai .modal-body")?.scrollTo?.(0,0);
      renderXaiModal();
    };
    allGrid.appendChild(card);
  });
}

async function toggleWhatIfScenario(packId, poiId = null) {
  if (!packId || !engine) return;
  if (poiId && poiId !== state.activePoiId) selectPoi(poiId, { fly: true });
  const turningOn = !state.whatIfActivePacks.has(packId);
  if (turningOn) state.whatIfActivePacks.add(packId);
  else state.whatIfActivePacks.delete(packId);

  $("ctrl-whatif")?.classList.toggle("active", state.whatIfActivePacks.size > 0);
  queueTelemetry("whatif_view", 1, { poiId: poiId || state.activePoiId });
  await engine.toggleHeroPackVisibility?.(packId, turningOn);
  const pill = $("xr-active-pill");
  if (pill) {
    pill.hidden = !turningOn;
    pill.textContent = turningOn
      ? `Counterfactual 'What-If' Active: ${packId} (Illustrative / Unverified Hypothesis)`
      : "";
  }
}

function renderResearchModal() {
  const poi = getPoi(state.activePoiId);
  if (!poi) return;
  $("res-modal-title").textContent = shortTitle(poi);
  $("compare-render-img").src = poi.diagram || "/assets/gpu-renders/rtx-target1-east-front.png";

  const photoPills = $("res-photo-pills");
  photoPills.innerHTML = "";
  const TARGET_PAIRS = [
    { id: "Target-01", label: "Target 01 · East Front", targetUrl: "/assets/targets/target-01-east-front.jpg", rtxUrl: "/assets/gpu-renders/rtx-target1-east-front.png" },
    { id: "Target-02", label: "Target 02 · Hall Interior", targetUrl: "/assets/targets/target-02-interior-hall.jpg", rtxUrl: "/assets/gpu-renders/rtx-target2-interior-hall.png" },
    { id: "Target-03", label: "Target 03 · South Facade", targetUrl: "/assets/targets/target-03-south-elevation.jpg", rtxUrl: "/assets/gpu-renders/rtx-target3-south-elevation.png" },
    { id: "Target-04", label: "Target 04 · SE Aerial", targetUrl: "/assets/targets/target-04-southeast-aerial.jpg", rtxUrl: "/assets/gpu-renders/rtx-target4-southeast-aerial.png" },
    { id: "Target-05", label: "Target 05 · West Rear", targetUrl: "/assets/targets/target-05-west-rear.jpg", rtxUrl: "/assets/gpu-renders/rtx-target5-west-rear.png" },
  ];

  const setTargetPair = (tp) => {
    $("compare-photo-img").src = tp.targetUrl;
    $("compare-render-img").src = tp.rtxUrl;
    $("compare-photo-credit").innerHTML = `<strong>${tp.label}</strong> · Restored appearance reference vs. <strong>v57 3D study plate</strong> · <em>Fig. 58 rock-cut NW cliff preserved.</em>`;
    photoPills.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.img === tp.id));
  };

  const setPhoto = (imgId) => {
    const meta = state.bootstrap.photos[imgId] || { id: imgId, url: `/media/photo/${imgId}`, creator: "Contributor", license: "CC BY-SA 4.0" };
    $("compare-photo-img").src = meta.url;
    $("compare-render-img").src = poi.diagram || "/assets/gpu-renders/rtx-target1-east-front.png";
    $("compare-photo-credit").innerHTML = `<strong>${meta.id}</strong> · Photo by ${meta.creator} (${meta.license}) ${
      meta.source_page ? `· <a href="${meta.source_page}" target="_blank" rel="noopener" style="color:var(--accent)">Wikimedia Commons ↗</a>` : ""
    }`;
    photoPills.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.img === imgId));
  };

  TARGET_PAIRS.forEach((tp) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "choice-button";
    b.dataset.img = tp.id;
    b.textContent = tp.id;
    b.onclick = () => setTargetPair(tp);
    photoPills.appendChild(b);
  });
  (poi.photos || []).forEach((imgId, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "choice-button" + (!poi.target_ref && i === 0 ? " active" : "");
    b.dataset.img = imgId;
    b.textContent = imgId;
    b.onclick = () => setPhoto(imgId);
    photoPills.appendChild(b);
  });

  const matchedTarget = TARGET_PAIRS.find((tp) => tp.targetUrl === poi.target_ref);
  if(poi.photos?.[0]) setPhoto(poi.photos[0]);
  else if(matchedTarget) setTargetPair(matchedTarget);

  const vidPills = $("res-video-pills");
  vidPills.innerHTML = "";
  const baseVids = state.bootstrap.static_hosting ? ["xr-preview"] : poi.videos || ["steady-daylight", "assembly-30s"];
  const vids = state.bootstrap.videos?.["stage4-evolution"]
    ? ["stage4-evolution", ...baseVids.filter((v) => v !== "stage4-evolution")]
    : baseVids;
  const setVid = (vk) => {
    const vm = state.bootstrap.videos[vk];
    if (!vm) return;
    const player = $("research-video-player");
    if (!player.src.endsWith(vm.url)) player.src = vm.url;
    $("research-video-disclaimer").textContent = `${state.lang === "hi" ? vm.title_hi : vm.title_en} — ${vm.disclaimer}`;
    vidPills.querySelectorAll("button").forEach((b) => b.classList.toggle("active", b.dataset.vid === vk));
  };
  vids.forEach((vk, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "choice-button" + (i === 0 ? " active" : "");
    b.dataset.vid = vk;
    b.textContent = vk === "stage4-evolution" ? "150s Stage 4 HD" : vk;
    b.onclick = () => setVid(vk);
    vidPills.appendChild(b);
  });
  if (vids[0]) setVid(vids[0]);

  $("research-search-input").value = poi.search_query || "Maladevi Temple Gyaraspur";
  $("research-search-results").textContent=tr("Search sends the query to external providers. Check the cited source and date.","खोज के शब्द बाहरी सेवाओं को भेजे जाते हैं। स्रोत और तिथि की जाँच करें।");
}

async function runConnectedSearch(query) {
  const box = $("research-search-results");
  box.innerHTML = `<div style="font-size:11px;color:var(--quiet)">Searching Encyclopaedia Vol. 1 OCR, photos &amp; Wikipedia…</div>`;
  try {
    const data = await apiGet(`/api/search?q=${encodeURIComponent(query)}`);
    box.innerHTML = "";
    for (const hit of (data.local_corpus || []).slice(0, 5)) {
      const card = document.createElement("div");
      card.className = "white-card";
      card.style.padding = "10px 12px";
      card.innerHTML = `
        <span class="status-pill-rust">${hit.source_type}</span>
        <strong style="margin-left:6px">${hit.title}</strong>
        <p style="margin:5px 0;font-size:11.5px;color:var(--muted)">${hit.snippet}</p>
        <div style="font-size:10px;color:var(--quiet)">${hit.citation} ${
        hit.url ? `· <a href="${hit.url}" target="_blank" rel="noopener" style="color:var(--accent)">Source ↗</a>` : ""
      }</div>
      `;
      box.appendChild(card);
    }
    for (const ext of data.external_web || []) {
      const card = document.createElement("div");
      card.className = "white-card";
      card.style.padding = "10px 12px";
      card.innerHTML = `
        <span class="status-pill-sage">${ext.provider}</span>
        <strong style="margin-left:6px"><a href="${ext.url}" target="_blank" rel="noopener" style="color:var(--ink)">${ext.title} ↗</a></strong>
        <p style="margin:4px 0 0;font-size:11px;color:var(--muted)">${ext.snippet}</p>
      `;
      box.appendChild(card);
    }
  } catch (e) {
    box.innerHTML = `<div style="font-size:11px;color:var(--accent)">Search error: ${e.message}</div>`;
  }
}

async function fetchCuratorScript() {
  return apiPost("/api/nlg/curator", {
    userId: USER_ID,
    poiId: state.activePoiId,
    personaOverride: state.personaOverride || null,
    lang: state.lang,
  });
}

async function refreshVoiceModalPreview() {
  const poi = getPoi(state.activePoiId);
  $("voice-poi-title").textContent = shortTitle(poi);
  const res = await fetchCuratorScript();
  $("voice-script-preview").textContent = res.active_script;
}

async function playStoryNarration() {
  audioXr.ensureContext();
  const res = await fetchCuratorScript();
  const poi = getPoi(state.activePoiId);
  $("voice-dock-persona").textContent = state.lang === "hi" ? res.persona_label_hi : res.persona_label_en;
  $("voice-dock-text").textContent = res.active_script;
  $("live-voice-dock").hidden = false;
  audioXr.speak(res.active_script, state.lang, poi?.position);
}

async function refreshNvidiaGpuStatus() {
  if(!adminKey)return;
  try {
    const gpu = await apiGet("/api/gpu/status");
    state.gpuStatus = gpu;
    const comp = gpuCompute.getSummary();
    if (!gpu.available) {
      if ($("gpu-hw-name")) $("gpu-hw-name").textContent = "Server GPU unavailable";
      if ($("gpu-hw-metrics")) $("gpu-hw-metrics").textContent = "Live OptiX rendering unavailable in static mode";
      if ($("top-gpu-stat")) $("top-gpu-stat").textContent = "WebGL";
      if ($("btn-run-optix-render")) $("btn-run-optix-render").disabled = true;
      if ($("optix-job-status")) $("optix-job-status").textContent = "Pre-rendered study plates available.";
    } else {
      if ($("gpu-hw-name")) $("gpu-hw-name").textContent = gpu.name;
      if ($("gpu-hw-metrics")) $("gpu-hw-metrics").textContent = `${gpu.tempC}°C · ${gpu.gpuUtilPct}% Util · ${gpu.vramUsedMiB}/${gpu.vramTotalMiB} MiB VRAM`;
      if ($("top-gpu-stat")) $("top-gpu-stat").textContent = `${gpu.tempC}°C · OptiX`;
    }
    if ($("gpu-browser-renderer")) {
      $("gpu-browser-renderer").textContent = `Browser 3D Adapter: ${comp.webglRenderer} · WebGPU Compute: ${
        comp.webgpuAvailable ? "Active" : "SIMD Fallback"
      }`;
    }
  } catch {}
}

function buildGpuAndScansModal() {
  const heroGrid = $("hero-packs-grid");
  if (heroGrid) {
    heroGrid.innerHTML = "";
    for (const h of state.v57Graph?.lod0_heroes || []) {
      if (h.id === "whatif-mirrored-north-disabled") continue;
      const card = document.createElement("div");
      card.className = "inset-card";
      card.style.padding = "10px 12px";
      card.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center">
          <strong style="font-size:11.5px">${h.title.slice(0, 38)}</strong>
          <span class="status-pill-rust">${(h.triangles / 1e6).toFixed(2)}M</span>
        </div>
        <div style="display:flex;gap:6px;margin-top:7px">
          <button class="choice-button" type="button" data-stream="${h.id}">Stream LOD0 (${(h.bytes / 1e6).toFixed(1)} MB)</button>
          <button class="choice-button" type="button" data-micro="${h.id}">Micro Studio (&lt;0.1mm)</button>
        </div>
      `;
      card.querySelector(`[data-stream="${h.id}"]`).onclick = async (ev) => {
        ev.target.textContent = "Streaming…";
        await engine.streamHeroPack(h.id);
        queueTelemetry("lod0_stream", 1, { poiId: h.poi_id });
        ev.target.textContent = "✓ Loaded Lossless";
      };
      card.querySelector(`[data-micro="${h.id}"]`).onclick = async () => {
        closeAllModals();
        queueTelemetry("micro_inspect", 1, { poiId: h.poi_id });
        await engine.enterMicroStudio(h.id, 38);
        $("raking-slider").value = "38";
        $("raking-val").textContent = "38°";
      };
      heroGrid.appendChild(card);
    }
  }

  const pcList = $("pointcloud-list");
  if (pcList) {
    pcList.innerHTML = "";
    for (const pc of state.v57Graph?.pointclouds || []) {
      const lbl = document.createElement("label");
      lbl.style.cssText = "display:flex;align-items:center;gap:7px;font-size:11.5px;cursor:pointer";
      lbl.innerHTML = `<input type="checkbox" /> <span>${pc.title} (${pc.points.toLocaleString()} pts)</span>`;
      lbl.querySelector("input").onchange = (ev) => engine.togglePointCloud(pc.id, ev.target.checked);
      pcList.appendChild(lbl);
    }
  }

  const camSel = $("blender-cam-select");
  if (camSel) {
    camSel.innerHTML = `<option value="">-- Jump to Embedded v57 Blender Cameras --</option>`;
    (state.v57Graph?.cameras || []).forEach((c, i) => {
      const opt = document.createElement("option");
      opt.value = String(i);
      opt.textContent = `${c.name} (${c.type})`;
      camSel.appendChild(opt);
    });
    camSel.onchange = () => {
      const idx = Number(camSel.value);
      if (!Number.isNaN(idx) && state.v57Graph.cameras[idx]) {
        closeAllModals();
        engine.flyToBlenderCamera(state.v57Graph.cameras[idx]);
      }
    };
  }
}

function drawKnowledgeGraph() {
  const canvas = $("kg-canvas");
  if (!canvas || !state.bootstrap) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;
  ctx.clearRect(0, 0, W, H);

  const nodes = state.bootstrap.knowledge_graph.nodes;
  const edges = state.bootstrap.knowledge_graph.edges;
  const isHi = state.lang === "hi";
  const pois = nodes.filter((n) => n.type === "POI_Architecture");
  const others = nodes.filter((n) => n.type !== "POI_Architecture");
  const posMap = new Map();
  state.kgNodeLayout = [];

  pois.forEach((n, i) => {
    const ang = (i / pois.length) * Math.PI * 2 - Math.PI / 2;
    const x = W / 2 + Math.cos(ang) * 125;
    const y = H / 2 + Math.sin(ang) * 112;
    posMap.set(n.id, { x, y, node: n, r: 10 });
    state.kgNodeLayout.push({ x, y, node: n, r: 12 });
  });
  others.forEach((n, i) => {
    const ang = (i / others.length) * Math.PI * 2;
    const x = W / 2 + Math.cos(ang) * 265;
    const y = H / 2 + Math.sin(ang) * 172;
    posMap.set(n.id, { x, y, node: n, r: 8 });
    state.kgNodeLayout.push({ x, y, node: n, r: 10 });
  });

  ctx.lineWidth = 1.25;
  for (const e of edges) {
    const a = posMap.get(e.source);
    const b = posMap.get(e.target);
    if (!a || !b) continue;
    const active = e.source === state.activePoiId || e.target === state.activePoiId;
    ctx.strokeStyle = active ? "#8d492d" : "#bda98b";
    ctx.beginPath();
    ctx.moveTo(a.x, a.y);
    ctx.lineTo(b.x, b.y);
    ctx.stroke();
  }

  ctx.font = "500 11px -apple-system, Segoe UI, sans-serif";
  for (const item of state.kgNodeLayout) {
    const { x, y, node } = item;
    const isAct = node.id === state.activePoiId;
    ctx.beginPath();
    ctx.arc(x, y, isAct ? 10 : 7.5, 0, Math.PI * 2);
    ctx.fillStyle = isAct ? "#8d492d" : node.type === "POI_Architecture" ? "#765a3f" : "#5a6b48";
    ctx.fill();
    ctx.strokeStyle = "#faf8f3";
    ctx.lineWidth = 2;
    ctx.stroke();

    const lbl = (isHi ? node.label_hi : node.label_en).slice(0, 24);
    ctx.fillStyle = isAct ? "#733920" : "#302f28";
    ctx.fillText(lbl, Math.min(W - 140, Math.max(8, x - 42)), y - 13);
  }
}

function updateRoomControls() {
  const available=!_staticHostingMode && !state.bootstrap?.static_hosting;
  const connected=state.ws?.readyState===WebSocket.OPEN;
  $("room-toggle").disabled=!available;
  $("room-toggle").textContent=!available ? tr("Local server required","स्थानीय सर्वर आवश्यक है") :
    state.roomJoined ? tr("Leave shared tour","साझा यात्रा छोड़ें") : tr("Join shared tour","साझा यात्रा से जुड़ें");
  $("peer-name-input").disabled=!available || state.roomJoined;
  for(const el of document.querySelectorAll("#btn-sync-room,#annotation-form input,#annotation-form button")) el.disabled=!connected;
  if(!state.roomJoined) $("ws-status-pill").textContent=tr("Not connected","जुड़े नहीं हैं");
}
function leaveRoom() {
  state.roomJoined=false;
  state.ws?.close();
  state.ws=null;
  state.roster=[];
  $("shared-notes-log").replaceChildren();
  renderRoster();
  engine?.updatePeers3D?.([],null);
  updateRoomControls();
}
function connectWebSocket() {
  if(!state.roomJoined || state.ws) return;
  if (_staticHostingMode || state.bootstrap?.static_hosting) {
    if ($("ws-status-pill")) $("ws-status-pill").textContent = "Unavailable in hosted version";
    for (const id of ["peer-name-input", "btn-sync-room", "annotation-input"]) {
      if ($(id)) $(id).disabled = true;
    }
    const form = $("annotation-form");
    if (form) form.querySelectorAll("button").forEach((b) => (b.disabled = true));
    return;
  }
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const name = $("peer-name-input")?.value || `Scholar-${USER_ID.slice(-4)}`;
  const ws = new WebSocket(`${proto}://${location.host}/ws?room=maladevi-main&name=${encodeURIComponent(name)}`);
  state.ws = ws;
  updateRoomControls();
  ws.onopen = () => {
    if (ws!==state.ws) return ws.close();
    _lastSentPoseSig="";
    updateRoomControls();
    if ($("ws-status-pill")) $("ws-status-pill").textContent = "Live Sync Connected";
  };
  ws.onmessage = (ev) => {
    if (ws!==state.ws) return;
    try {
      const msg = JSON.parse(ev.data);
      if (msg.type === "welcome") {
        state.selfPeerId = msg.selfId;
        state.roster = msg.roster || [];
        renderRoster();
        for (const n of msg.annotations || []) appendSharedNote(n);
      } else if (msg.type === "roster") {
        state.roster = msg.roster || [];
        renderRoster();
        engine?.updatePeers3D?.(state.roster, state.selfPeerId);
      } else if (msg.type === "peer_pose") {
        const idx = state.roster.findIndex((p) => p.id === msg.id);
        if (idx >= 0) state.roster[idx] = msg;
        else state.roster.push(msg);
        engine?.updatePeers3D?.(state.roster, state.selfPeerId);
      } else if (msg.type === "world_synced") {
        if (Number.isFinite(msg.t)) { pauseTimeline();setTimelineT(msg.t); }
        if (msg.weather) engine?.setWeather?.(msg.weather);
        if (msg.poiId && state.bootstrap.pois.some(p=>p.id===msg.poiId)) selectPoi(msg.poiId,{fly:true});
        if (msg.solarHour !== null && msg.solarHour !== undefined && engine) {
          engine.clockMode = "manual";
          engine.solarHour = Number(msg.solarHour);
          engine.updateClockAndSky();
        }
      } else if (msg.type === "annotation_added") {
        appendSharedNote(msg.annotation);
      }
    } catch {}
  };
  ws.onclose = () => {
    if (ws!==state.ws || !state.roomJoined) return;
    state.ws=null;
    updateRoomControls();
    if ($("ws-status-pill")) $("ws-status-pill").textContent = "Reconnecting…";
    setTimeout(connectWebSocket, 3500);
  };
}

let _lastSentPoseSig = "";
function broadcastPose() {
  if (!state.roomJoined || !state.ws || state.ws.readyState !== WebSocket.OPEN || !engine || document.hidden || document.querySelector("dialog[open]")) return;
  const worldPos = engine.getWorldCameraPosition ? engine.getWorldCameraPosition() : engine.camera.position;
  const pos = worldPos.toArray().map((n) => Number(n.toFixed(2)));
  const rot = [engine.camera.rotation.x, engine.camera.rotation.y, engine.camera.rotation.z].map((n) => Number(n.toFixed(2)));
  const sig = `${pos.join(",")}|${rot.join(",")}|${state.activePoiId}|${engine.interactionMode}`;
  if (sig === _lastSentPoseSig) return;
  _lastSentPoseSig = sig;
  state.ws.send(
    JSON.stringify({
      type: "pose",
      name: $("peer-name-input")?.value || `Scholar-${USER_ID.slice(-4)}`,
      mode: engine.interactionMode,
      position: pos,
      rotation: rot,
      poiId: state.activePoiId,
    })
  );
}

function renderRoster() {
  const wrap = $("peer-roster-pills");
  if (!wrap) return;
  wrap.innerHTML = "";
  for (const p of state.roster) {
    const span = document.createElement("span");
    span.className = "status-pill-sage";
    span.textContent = `${p.name} · ${p.mode}`;
    wrap.appendChild(span);
  }
}

function appendSharedNote(note) {
  engine?.addSharedAnnotation3D?.(note);
  const div = document.createElement("div");
  div.textContent = `${note.author}: "${note.text}"`;
  $("shared-notes-log")?.prepend(div);
}

async function refreshKpiDashboard() {
  try {
    const data = await apiGet(`/api/kpis/${USER_ID}`);
    const k = data.kpis;
    const c = data.cdn;
    $("kpi-cards-grid").innerHTML = `
      <div class="metric-box"><div class="metric-lbl">Total dwell time</div><div class="metric-val">${k.totalDwellSec}s</div></div>
      <div class="metric-box"><div class="metric-lbl">Stations &amp; deviations</div><div class="metric-val">${k.visitedPois.length} / ${k.pathDeviationCount}</div></div>
      <div class="metric-box"><div class="metric-lbl">CDN streamed</div><div class="metric-val">${Number.isFinite(c?.bytesStreamed)?(c.bytesStreamed/1e6).toFixed(1)+" MB":"—"}</div></div>
    `;
    for(const [label,val] of [[tr("View samples","दृश्य नमूने"), k.gazeSamples],[tr("Path samples","मार्ग नमूने"), k.pathSamples],[tr("Reading depth","पठन स्तर"),k.maxDepthAccessed],[tr("Explanations","व्याख्याएँ"),k.whyRequests]]) {
      const item=document.createElement("div");
      item.className="metric-box";
      item.textContent=label+" · "+(val||0);
      $("kpi-cards-grid").append(item);
    }
    const tBtns = $("tour-mode-buttons");
    tBtns.innerHTML = "";
    for (const tour of state.bootstrap.baseline_tours) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "choice-button" + (tour.id === state.activeTourId ? " active" : "");
      b.textContent = tour.type === "linear" ? "Linear Sacred Axis" : "Non-Linear Thematic Hub";
      b.onclick = () => {
        state.activeTourId = tour.id;
        state.activeTourIndex = 0;
        closeAllModals();
        if(tour.type==="linear") {state.activeGuide=routeOptions()[0];guideStep(0);} else guideMenu();
      };
      tBtns.appendChild(b);
    }
  } catch {}
}

function renderEvidenceRegisterModal() {
  const grid = $("register-list-grid");
  const summary = $("register-summary-line");
  if (!grid) return;
  const q = ($("register-search-input")?.value || "").trim().toLowerCase();
  const layerFilter = $("register-layer-filter")?.value || "all";
  const confFilter = $("register-conf-filter")?.value || "all";
  const items = (state.evidenceRegister || []).filter((r) => {
    if (layerFilter !== "all" && r.provenance_layer !== layerFilter) return false;
    if (confFilter !== "all" && r.confidence !== confFilter) return false;
    if (q) {
      const hay = `${r.id} ${r.zone} ${r.title} ${r.observable_motif} ${(r.photo_ids || []).join(" ")} ${r.open_gap}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
  if (summary) {
    summary.textContent = `Showing ${items.length} of ${(state.evidenceRegister || []).length} registered pieces · Coordinate frame: Three.js (+X east, +Y up, +Z south, 1 unit = 1 m, Fig. 58 prior 3.048/135 m/px)`;
  }
  grid.innerHTML = "";
  for (const r of items.slice(0, 120)) {
    const card = document.createElement("div");
    card.className = "register-card";
    const photoLinks = (r.photos || [])
      .slice(0, 3)
      .map((p) => (p.web_url ? `<a href="${p.web_url}" target="_blank" rel="noopener" style="color:var(--accent)">${p.id}</a>` : `<span>${p.id}</span>`))
      .join(", ");
    card.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px">
        <code>${r.id}</code>
        <button class="choice-button" type="button" data-locate="${r.id}" style="padding:2px 7px;flex:0 0 auto">3D ↗</button>
      </div>
      <strong>${r.title}</strong>
      <div class="register-badges">
        <span class="prov-pill ${provenanceClass(r.provenance_layer)}">${provenanceLabel(r.provenance_layer)}</span>
        <span class="status-pill-sage">${r.condition}</span>
        <span class="status-pill-sage">conf: ${r.confidence}</span>
      </div>
      <div style="color:var(--muted)">${r.observable_motif}</div>
      <div style="color:var(--quiet);font-size:10.5px">Photos: ${photoLinks || "None"} · Gap: ${r.open_gap}</div>
    `;
    card.querySelector(`[data-locate="${r.id}"]`).onclick = () => {
      closeAllModals();
      engine?.flyToRegisteredObject?.(r);
    };
    grid.appendChild(card);
  }
}

/* ==========================================================================
   CONSENT & BILINGUAL (EN / HI) LOCALIZATION
   ========================================================================== */
let finishPrivacy;
const tr = (en, hi) => state.lang === "hi" ? hi : en;
function renderConsentDialog() {
  const text = {
    "consent-heading": tr("Choose how to visit","अपना भ्रमण चुनें"),
    "consent-lead": tr("All tours, research and 3D views work privately. You can also share activity for museum research and personalized suggestions.","निजी मोड में सभी यात्राएँ, शोध और 3D दृश्य उपलब्ध हैं। आप शोध और निजी सुझावों के लिए गतिविधि साझा कर सकते हैं।"),
    "consent-box-title": tr("Only with your permission","केवल आपकी अनुमति से"),
    "consent-retention-note": _staticHostingMode
      ? tr("Activity stays in this browser. It expires 90 days after consent and clears on the next visit. Anyone using this browser profile may see it.","गतिविधि इसी ब्राउज़र में रहती है। सहमति के 90 दिन बाद अगली बार खोलने पर हटती है। इस प्रोफ़ाइल के उपयोगकर्ता इसे देख सकते हैं।")
      : tr("The museum server stores activity, ratings and derived scores for up to 90 days from consent. Workstation operators and researchers with database access can see them. Expired data clears on startup or at the next check.","संग्रहालय सर्वर सहमति से 90 दिन तक गतिविधि, रेटिंग और स्कोर रखता है। संचालक और डेटाबेस की पहुँच वाले शोधकर्ता इन्हें देख सकते हैं। अवधि पूरी होने पर अगली जाँच या सर्वर शुरू होने पर डेटा हटता है।"),
    "btn-consent-accept": tr("Allow research and personalization","शोध और निजी सुझाव स्वीकारें"),
    "btn-consent-optout": state.consented ? tr("Stop tracking and erase activity","ट्रैकिंग रोकें और गतिविधि हटाएँ") : tr("Continue privately","निजी रूप से जारी रखें"),
    "btn-purge-data":tr("Erase research data","शोध डेटा मिटाएँ"),
    "policy-scope":tr("Change this in Tools → Privacy. Your choice and display settings are remembered separately.","उपकरण → गोपनीयता में बदलें। आपकी पसंद और स्क्रीन सेटिंग अलग से याद रखी जाती हैं।")
  };
  for(const [id,value] of Object.entries(text)) $(id).textContent=value;
  $("consent-signals-list").replaceChildren(...[
    tr("A random ID and session link station visits, time spent, reading depth, comparisons, timeline, X-ray and ratings.","एक यादृच्छिक पहचान और सत्र से पड़ाव, समय, पढ़ने का स्तर, तुलना, समयरेखा, एक्स-रे और रेटिंग जुड़ते हैं।"),
    tr("We sample virtual positions, route deviations and the object at the center of the view. This is an estimate of attention. No eye images, camera frames or GPS are logged.","आभासी स्थिति, मार्ग में बदलाव और दृश्य के केंद्र की वस्तु को दर्ज करते हैं। यह ध्यान का अनुमान है। आँख की छवि, कैमरा या जीपीएस रिकॉर्ड नहीं होते।"),
    tr("Joining a room shares your virtual pose and notes separately. Online search sends your query to external providers.","साझा कक्ष में आपकी आभासी स्थिति और नोट अलग से साझा होते हैं। ऑनलाइन खोज आपके शब्द बाहरी सेवाओं को भेजती है।")
  ].map(value=>{const li=document.createElement("li");li.textContent=value;return li;}));
  $("btn-purge-data").hidden=!state.consentDecided || state.consented;
  document.querySelector('[data-close="consent-modal"]').hidden=!state.consentDecided;
  document.querySelectorAll("[data-consent-lang]").forEach(b=>b.classList.toggle("active",b.dataset.consentLang===state.lang));
}
function showPrivacy() {
  renderConsentDialog();
  $("privacy-message").textContent="";
  $("consent-modal").showModal();
  $("btn-consent-optout").focus({preventScroll:true});
}
async function choosePrivacy(allowed, erase=false) {
  const gate=$("consent-modal");
  state.consented=false;
  state.pendingEvents.length=0;
  state.xaiBundle=null;
  state.poiEnteredAt=performance.now();
  gate.querySelectorAll("button").forEach(b=>b.disabled=true);
  try {
    const result=await apiPost("/api/consent",{userId:USER_ID,consented:allowed,eraseExisting:erase,policyVersion:state.bootstrap.privacy_policy.version});
    if(result.consent?.consented!==allowed) throw new Error("Consent unavailable");
    state.consented=allowed;
    state.consentDecided=true;
    state.bootstrap.consent=result.consent;
    savePrefs({lang:state.lang});
    applyLocalization();
    gate.close();
    if (finishPrivacy) { finishPrivacy(); finishPrivacy=null; }
    else await refreshRecommendations();
  } catch {
    $("privacy-message").textContent=tr("Choice could not be saved. Tracking is off. Please retry.","पसंद सहेजी नहीं गई। ट्रैकिंग बंद है। फिर कोशिश करें।");
  } finally { gate.querySelectorAll("button").forEach(b=>b.disabled=false); }
}

function applyLocalization() {
  document.documentElement.lang=state.lang;
  localizeMuseum();
  renderGuide();
  updateRoomControls();
  const isHi = state.lang === "hi";
  if ($("lang-select")) $("lang-select").value = state.lang;
  if ($("rail-h1")) $("rail-h1").textContent = isHi ? "मालादेवी मंदिर" : "Maladevi Temple";
  if ($("rail-lead")) $("rail-lead").textContent = isHi ? "ग्यारसपुर · 9वीं शती ई." : "Gyaraspur · c. 9th c. CE";
  if ($("lbl-mode-explore")) $("lbl-mode-explore").textContent = isHi ? "अन्वेषण" : "Explore";
  if ($("lbl-mode-cinematic")) $("lbl-mode-cinematic").textContent = isHi ? "वृत्तचित्र" : "Cinematic";
  if ($("lbl-btn-compare")) $("lbl-btn-compare").textContent = isHi ? "तुलना" : "Compare";
  if ($("lbl-btn-tools")) $("lbl-btn-tools").textContent = isHi ? "उपकरण" : "Tools";
  if ($("lbl-show-overlays")) $("lbl-show-overlays").textContent = isHi ? "UI दिखाएँ" : "Show UI";
  if ($("lbl-tl-details")) $("lbl-tl-details").textContent = isHi ? "विवरण" : "Context";
  $("hall-walk").textContent=isHi?"मंडप के अंदर चलें":"Walk inside the hall";
  if ($("lbl-tools-sub")) $("lbl-tools-sub").textContent = isHi ? "इंटरैक्टिव नियंत्रण · डिफ़ॉल्ट रूप से बंद" : "Interactive controls · closed by default";
  if ($("lbl-layers")) $("lbl-layers").textContent = isHi ? "ऐतिहासिक परतें" : "Historical Layers";
  if ($("lbl-layer-original")) $("lbl-layer-original").textContent = isHi ? "मूल स्थापत्य" : "Original Architecture";
  if ($("lbl-layer-deterioration")) $("lbl-layer-deterioration").textContent = isHi ? "क्षरण और ऋतु-प्रभाव" : "Deterioration & Weathering";
  if ($("lbl-layer-asi")) $("lbl-layer-asi").textContent = isHi ? "ASI संरक्षण और मरम्मत" : "ASI Conservation & Repairs";
  if ($("lbl-layer-construction")) $("lbl-layer-construction").textContent = isHi ? "निर्माण मचान एवं मंच" : "Construction Staging";
  syncCover();
  if ($("lbl-layer-vegetation")) $("lbl-layer-vegetation").textContent = isHi ? "ग्यारसपुर भू-दृश्य और वनस्पति" : "Gyaraspur Landscape & Trees";
  $("quality-note").textContent=isHi?"मध्यम पर वेब का सर्वाधिक विवरण मिलता है। हाई और अल्ट्रा भविष्य के Unreal Engine मॉडल के लिए हैं।":"Medium uses the highest web detail. High and Ultra are reserved for future Unreal Engine models.";
  if ($("lbl-quality")) $("lbl-quality").textContent = isHi ? "ग्राफ़िक्स गुणवत्ता" : "Graphics Quality";
  if ($("lbl-audio-section")) $("lbl-audio-section").textContent = isHi ? "ध्वनि एवं विवरण (वैकल्पिक)" : "Audio & Narration (Opt-In)";
  if ($("lbl-audio-ambience")) $("lbl-audio-ambience").textContent = isHi ? "काल-आधारित परिवेश ध्वनि" : "Era Environmental Soundscape";
  if ($("lbl-audio-narration")) $("lbl-audio-narration").textContent = isHi ? "पड़ाव वृत्तचित्र स्वर" : "Milestone Documentary Voice";
  if ($("lbl-views")) $("lbl-views").textContent = isHi ? "कैमरा दृश्य" : "Camera Views";
  if ($("lbl-pois-header")) $("lbl-pois-header").textContent = isHi ? "स्थापत्य स्थल" : "Points of Interest";
  if ($("guided-card-title")) $("guided-card-title").textContent = isHi ? "निर्देशित भ्रमण" : "Start Guided Tour";
  if ($("mode-evidence")) $("mode-evidence").textContent = isHi ? "वर्तमान / प्रमाण" : "Present / Evidence";
  if ($("mode-restored")) $("mode-restored").textContent = isHi ? "पूर्ण मूल रूप" : "Restored Original";
  if ($("tl-prev")) $("tl-prev").textContent = isHi ? "◀ पिछला पड़ाव" : "◀ Previous Milestone";
  if ($("tl-next")) $("tl-next").textContent = isHi ? "अगला पड़ाव ▶" : "Next Milestone ▶";
  if ($("tl-lbl-section")) $("tl-lbl-section").textContent = isHi ? "प्रभावित स्थापत्य भाग" : "Affected Section";
  if ($("tl-lbl-evidence")) $("tl-lbl-evidence").textContent = isHi ? "प्राथमिक प्रमाण" : "Primary Evidence";
  if ($("tl-lbl-citation")) $("tl-lbl-citation").textContent = isHi ? "स्रोत संदर्भ" : "Source Citation";
  if ($("ei-lbl-period")) $("ei-lbl-period").textContent = isHi ? "ऐतिहासिक काल" : "Historical Period";
  if ($("ei-lbl-material")) $("ei-lbl-material").textContent = isHi ? "सामग्री और शिल्प" : "Material & Craft";
  if ($("ei-lbl-original")) $("ei-lbl-original").textContent = isHi ? "मूल अवस्था" : "Original Condition";
  if ($("ei-lbl-damage")) $("ei-lbl-damage").textContent = isHi ? "क्षति और संरक्षण" : "Damage & Restoration";
  if ($("btn-ei-focus")) $("btn-ei-focus").textContent = isHi ? "केंद्रित दृश्य" : "Focus View";
  if ($("btn-ei-register")) $("btn-ei-register").textContent = isHi ? "प्रमाण पंजिका" : "Evidence Register";
  if ($("compare-left-tag")) $("compare-left-tag").textContent = isHi ? "बायाँ · प्रत्यक्ष" : "LEFT · LIVE VIEW";
  if ($("compare-right-tag")) $("compare-right-tag").textContent = isHi ? "दायाँ · तुलना" : "RIGHT · COMPARE";

  const phaseLabels = {
    s4_landscape: isHi ? "पहाड़ी" : "Landscape",
    s4_foundation: isHi ? "नींव व पुश्ता" : "Foundation",
    s4_carving: isHi ? "पाषाण तराश" : "Carving",
    s4_assembly: isHi ? "क्रमिक चिनाई" : "Assembly",
    s4_complete: isHi ? "900 ई. पूर्ण" : "c. 900 Complete",
    s4_weathering: isHi ? "क्षरण काल" : "Weathering",
    s4_monsoon: isHi ? "मानसून व जंगल" : "Rain & Jungle",
    s4_collapse: isHi ? "ध्वंस व संरक्षण" : "Collapse & ASI",
    s4_present: isHi ? "वर्तमान 2026" : "Present 2026",
  };
  document.querySelectorAll(".tl-phase-btn[data-phase-key]").forEach((btn) => {
    const k = btn.dataset.phaseKey;
    if (phaseLabels[k]) btn.textContent = phaseLabels[k];
  });
  if ($("lbl-stage4-film")) $("lbl-stage4-film").textContent = isHi ? "150 से. HD फ़िल्म" : "150s HD Film";
  if ($("stage4-modal-title")) {
    $("stage4-modal-title").textContent = isHi
      ? "150 सेकंड ऐतिहासिक विकास फ़िल्म (चरण 4 · 1080p 24fps)"
      : "150s Historical Evolution Film (Stage 4 · 1080p 24fps)";
  }
  if ($("lbl-stage4-sync-3d")) $("lbl-stage4-sync-3d").textContent = isHi ? "3D दृश्य को वीडियो से सिंक करें" : "Sync 3D View to Video";
  if ($("btn-stage4-from-3d")) $("btn-stage4-from-3d").textContent = isHi ? "3D युग से मिलाएँ" : "Match 3D Era";
  if ($("btn-stage4-to-3d")) $("btn-stage4-to-3d").textContent = isHi ? "3D में देखें ↗" : "Explore in 3D ↗";
  if ($("lbl-stage4-chapters")) {
    $("lbl-stage4-chapters").textContent = isHi
      ? "9-चरणीय सतत ऐतिहासिक विकास अध्याय (00:00 – 02:30)"
      : "9-Phase Continuous Evolution Chapters (00:00 – 02:30)";
  }
  renderStage4Chapters();
  syncStage4FilmUI({ sync3d: false });

  if ($("status-privacy-btn")) {
    $("status-privacy-btn").textContent = tr("Privacy · ","गोपनीयता · ") + (state.consented
      ? isHi
        ? "XAI सक्रिय"
        : "Personalized XAI"
      : isHi
      ? "निजी मोड"
      : "Private mode");
  }

  buildPoiRailAndLabels();
  buildTimelineTicks();
  syncTimelineUI({ updateScrubber: false });
  syncAudioUI();
  renderCinematicHud();
  if (state.compareEnabled) populateCompareSelects();
  if (state.selectedElement) openElementInspector(state.selectedElement);
  refreshPerfReadout();
  renderInspector();
}

/* ==========================================================================
   TARGET VIEWS, VARIANTS & SECTIONS
   ========================================================================== */
const TARGET_POI_MAP = {
  target1: "east-entrance-south-v57",
  target2: "gudhamandapa-hall",
  porch_pillars: "porch-pillar-p4",
  hall_pillars: "gudhamandapa-hall",
  target3: "south-balcony-crest",
  target4: "mukhamandapa-porch",
  target5: "shikhara-superstructure",
};

function setModeButtonsActive(id) {
  for (const cid of ["ctrl-orbit", "ctrl-walk"]) {
    $(cid)?.classList.toggle("active", cid === id);
  }
}

function activateTargetView(presetKey, { persist = true } = {}) {
  document.querySelectorAll("[data-target-view]").forEach((b) => {
    b.classList.toggle("active", b.dataset.targetView === presetKey);
  });
  $("ctrl-plan")?.classList.remove("active");
  setModeButtonsActive("ctrl-orbit");
  if ($("touch-walk-pad")) $("touch-walk-pad").hidden = true;
  const mappedPoiId = TARGET_POI_MAP[presetKey];
  if (mappedPoiId) selectPoi(mappedPoiId, { fly: false });
  engine?.flyToTargetPreset?.(presetKey);
  syncMuseum();
  if (persist) savePrefs({ activePreset: presetKey });
}

function applyVariantModeUI(mode, { persist = true, syncTimeline = true, animate = true } = {}) {
  const next = mode === "restored" ? "restored" : "evidence";
  engine?.setVariantMode?.(next, { applyMaterialDefaults: !syncTimeline });
  document.querySelectorAll("#variant-mode-group button").forEach((b) => {
    b.classList.toggle("active", b.dataset.variant === next);
  });
  if (persist) savePrefs({ variantMode: next });
  if (syncTimeline) {
    setTimelineT(next === "restored" ? 0.475 : 1.0, { animate });
  }
}

function applySectionPresetUI(preset) {
  const next = engine?.setSectionPreset?.(preset) || "none";
  document.querySelectorAll("[data-section-preset]").forEach((b) => {
    b.classList.toggle("active", b.dataset.sectionPreset === next);
  });
}

/* ==========================================================================
   INITIALIZATION
   ========================================================================== */
async function init() {
  state.bootstrap = await apiGet(`/api/bootstrap?userId=${encodeURIComponent(USER_ID)}`);
  state.localizedEvents =
    state.bootstrap.localized_events?.length
      ? state.bootstrap.localized_events
      : (state.bootstrap.historical_epochs || []).flatMap((m) => m.localized_events || []);
  state.lang = state.bootstrap.profile?.language || "en";
  state.xaiMethod = state.bootstrap.profile?.xai_method || "SHAP";
  state.consented = Boolean(state.bootstrap.consent?.consented);
  state.consentDecided = Boolean(state.bootstrap.consent?.decided);
  if ($("peer-name-input")) $("peer-name-input").value = state.bootstrap.profile?.display_name || `Scholar-${USER_ID.slice(-4)}`;

  renderConsentDialog();

  engine = new MaladeviSceneEngine($("xr-canvas"), {
    onLoadProgress: (done, total, stage) => {
      const pct = Math.round((done / Math.max(1, total)) * 100);
      if ($("loading-progress-bar")) $("loading-progress-bar").style.width = `${pct}%`;
      $("loading-stage-text").textContent=(pct<30?"Tracing the ridge":pct<80?"Building the temple":"Lighting the stone")+"  ·  "+pct+"%";
    },
    onFrameMetrics: (m, lod) => {
      if (engine?.renderer?.xr?.isPresenting) return;
      if ($("status-perf-readout")) $("status-perf-readout").textContent = formatProximityReadout(m.fps, lod);
      audioXr.updateListenerFromCamera(engine.camera);
    },
    onXrAudioTick: (xrCam) => {
      audioXr.updateListenerFromCamera(xrCam || engine.camera);
    },
    onXrSessionChange: (info) => {
      const pill = $("xr-active-pill");
      if (!info?.presenting) {
        if(engine._xrDate)engine._xrDate.visible=false;
        engine._lastVrMark=null;
          const timing=engine.getXrState().sessionTiming;
          if(timing && new URLSearchParams(location.search).get("timing")==="1"){
            const note=document.createElement("button");
            note.style.cssText="position:fixed;z-index:99999;top:12px;left:50%;transform:translateX(-50%);background:#221c17;color:#fff;padding:12px;border-radius:12px";
            note.textContent=timing.callbackFPS+" XR callbacks/s · "+timing.seconds+" s · "+timing.overBudget+"/"+timing.intervals+" over 16.67 ms · longest "+timing.worstMs+" ms · ×";
            note.onclick=()=>note.remove();document.body.append(note);setTimeout(()=>note.remove(),30000);
          }
        setModeButtonsActive("ctrl-orbit");
        if (pill) pill.hidden = true;
        return;
      }
      engine.showVrDate(tr("Right: walk · Left: turn · X: menu","दायाँ: चलें · बायाँ: मुड़ें · X: मेन्यू"));
      if (pill) {
        pill.hidden = false;
        pill.textContent =
          "VR Active · Right Stick: Walk · Left Stick: ±30° Turn · Trigger: Teleport · A: View · X: Menu · B: Reset";
      }
    },
    onLodStatusChange: (lod) => {
      if ($("status-perf-readout")) $("status-perf-readout").textContent = formatProximityReadout(engine.metrics?.fps || 60, lod);
    },
    onProjectOverlay: (projected) => {
      const layer = $("poi-labels-layer");
      if (layer && !layer.hidden) {
        for (const p of projected) {
          const el = state.poiLabelEls.get(p.id);
          if (!el) continue;
          if (!p.visible) {
            if (el.style.visibility !== "hidden") el.style.visibility = "hidden";
          } else {
            if (el.style.visibility !== "visible") el.style.visibility = "visible";
            el.style.transform = `translate3d(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px, 0) translate(-50%, -50%)`;
          }
        }
      }
    },
    onPoiMarkerClicked: (poiId) => {
      selectPoi(poiId, { fly: true, isDeviation: true });
      closeElementInspector({ notifyEngine: false });
      if ($("right-inspector")) $("right-inspector").hidden = false;
    },

    // v14 Continuous Timeline callbacks (deduplicated against scene3d.js)
    onTimelineProgress: (payload) => {
      const tVal = typeof payload === "number" ? payload : payload?.t;
      if (typeof tVal !== "number") return;
      if (typeof payload?.playing === "boolean") {
        if (state.experienceMode === "cinematic") state.cinematicPlaying = payload.playing;
        else state.timelinePlaying = payload.playing;
      }
      if (typeof payload?.speed === "number") state.timelineSpeed = payload.speed;
      if (typeof payload?.direction === "number") state.timelineDirection = payload.direction;
      if (Array.isArray(payload?.activeEvents)) {
        state.activeEvent = payload.activeEvents[payload.activeEvents.length - 1] || null;
      }
      applyTimelineTInternal(tVal, { fromEngine: true });
    },
    onMilestoneChange: (_ms, idx) => {
      if (typeof idx === "number" && idx >= 0) {
        state.activeMilestoneIdx = idx;
        syncTimelineUI({ updateScrubber: false });
        maybeNarrateCurrentMilestone();
      }
    },
    onEventHighlight: (ev) => {
      state.activeEvent = ev || null;
      syncTimelineUI({ updateScrubber: false });
      if (state.experienceMode === "cinematic") renderCinematicHud();
    },

    // v14 Cinematic callbacks
    onChapterChange: (ch, idx) => {
      const chapters = engine?.getCinematicChapters?.();
      if (Array.isArray(chapters) && chapters.length) state.cinematicChapters = chapters;
      if (typeof idx === "number" && idx >= 0) state.activeChapterIdx = idx;
      else if (ch?.id) {
        const found = state.cinematicChapters.findIndex((c) => c.id === ch.id);
        if (found >= 0) state.activeChapterIdx = found;
      }
      renderCinematicHud();
    },
    onCinematicStateChange: (st) => {
      if (!st) return;
      if (typeof st.playing === "boolean") state.cinematicPlaying = st.playing;
      if (typeof st.cameraMode === "string") state.cinematicManualOverride = st.cameraMode === "manual";
      else if (typeof st.manualOverride === "boolean") state.cinematicManualOverride = st.manualOverride;
      const chIdx = typeof st.activeChapterIndex === "number" ? st.activeChapterIndex : st.chapterIndex;
      if (typeof chIdx === "number" && chIdx >= 0) state.activeChapterIdx = chIdx;
      if (typeof st.speed === "number") state.timelineSpeed = st.speed;
      if (typeof st.direction === "number") state.timelineDirection = st.direction;
      renderCinematicHud();
      syncTimelineUI({ updateScrubber: false });
      if (state.cinematicPlaying) bumpCinematicUiActivity();
      else clearCinematicAutoHide();
    },
    onCinematicCameraModeChange: (camMode) => {
      const isManual = camMode === "manual" || camMode === true;
      state.cinematicManualOverride = isManual;
      renderCinematicHud();
      if (isManual) bumpCinematicUiActivity();
    },
    onExperienceModeChange: (mode) => {
      if (mode && mode !== state.experienceMode) {
        setExperienceMode(mode, { autoPlay: false, fromEngine: true });
      }
    },

    // v14 Element Inspection callbacks (single entry point)
    onElementInspected: (el) => openElementInspector(el),
    onElementHover: (el) => updateElementHoverHint(el),

    // v14 Quality & Comparison callbacks
    onQualityChange: (renderKey) => {
      const preset=renderKey==="low"?"low":"medium";
      if(engine)engine.lotusMedium=preset==="medium";
      if (preset && preset !== state.graphicsQuality) {
        state.graphicsQuality = preset;
        document.querySelectorAll("#quality-preset-group button").forEach((b) => {
          b.classList.toggle("active", b.dataset.quality === preset);
        });
        if ($("quality-active-label")) $("quality-active-label").textContent = preset.charAt(0).toUpperCase() + preset.slice(1);
      }
    },
    onComparisonChange: (cmp) => {
      if (!cmp) return;
      state.compareEnabled = Boolean(cmp.enabled);
      if (typeof cmp.compareT === "number") state.compareRightT = cmp.compareT;
      if (typeof cmp.rightT === "number") state.compareRightT = cmp.rightT;
      if (typeof cmp.splitRatio === "number") state.compareSplitRatio = cmp.splitRatio;
      if ($("compare-overlay")) $("compare-overlay").hidden = !state.compareEnabled;
      $("btn-toggle-compare")?.classList.toggle("active", state.compareEnabled);
      if (state.compareEnabled) syncCompareOverlayUI();
    },

    // Fallback v57 click inspection -> opens clean museum element card
    onV57ObjectPicked: (v57Obj, hitPt) => {
      if (state.experienceMode === "cinematic") return;
      const reg = engine?.findNearestRegisteredObject?.(hitPt);
      if (reg) {
        openElementInspector({
          id: reg.id,
          name_en: reg.title,
          name_hi: reg.title,
          category: reg.zone || "REGISTERED ARCHITECTURAL PIECE",
          period_en: "c. Late 9th c. CE (Pratihāra)",
          period_hi: "लगभग 9वीं शती उत्तरार्ध (प्रतिहार)",
          material_en: "Vindhyan buff sandstone",
          material_hi: "विंध्य बलुआ पत्थर",
          significance_en: reg.observable_motif,
          significance_hi: reg.observable_motif,
          original_condition_en: reg.condition || "Surveyed masonry",
          original_condition_hi: reg.condition || "सर्वेक्षित पाषाण",
          damage_restoration_en: reg.open_gap || "Documented in v57 evidence register",
          damage_restoration_hi: reg.open_gap || "v57 प्रमाण पंजिका में प्रलेखित",
          provenance: normalizeProvenance(reg.provenance_layer),
          citation: `${reg.id} · v57 Mesh ${v57Obj?.name || ""} (${(v57Obj?.triangles || 0).toLocaleString()} tris)`,
        });
      } else if (v57Obj) {
        openElementInspector({
          id: `v57-${v57Obj.id}`,
          name_en: v57Obj.name || `Temple Element #${v57Obj.id + 1}`,
          name_hi: v57Obj.name || `मंदिर अंग #${v57Obj.id + 1}`,
          category: v57Obj.layer || "TEMPLE MASONRY",
          period_en: "c. 850–950 CE",
          period_hi: "लगभग 850–950 ई.",
          material_en: "Hand-carved Vindhyan sandstone",
          material_hi: "तक्षित विंध्य बलुआ पत्थर",
          significance_en: `Canonical v57 architectural mesh (${(v57Obj.triangles || 0).toLocaleString()} source triangles).`,
          significance_hi: `मूल v57 स्थापत्य ज्यामिति (${(v57Obj.triangles || 0).toLocaleString()} त्रिभुज)।`,
          original_condition_en: "Part of original stone fabric",
          original_condition_hi: "मूल पाषाण संरचना का भाग",
          damage_restoration_en: "Inspect across timeline eras using the scrubber or Split Compare.",
          damage_restoration_hi: "कालक्रम या विभाजित तुलना से विभिन्न युगों की स्थिति देखें।",
          provenance: normalizeProvenance(v57Obj.provenance),
          citation: `v57 Mesh #${v57Obj.id + 1}/3814 · ${v57Obj.name}`,
        });
      }
    },
    onStageLoading: (info) => {
      updateStageLoadingIndicator(info);
      refreshPerfReadout();
    },
    onHeroFailed: (_heroId, _errMsg, allFailed) => {
      const pill = $("stream-error-pill");
      if (!pill) return;
      if (!allFailed || allFailed.length === 0) {
        pill.hidden = true;
        return;
      }
      pill.hidden = false;
      $("stream-error-text").textContent =
        allFailed.length === 1
          ? `Detail pack unavailable: ${allFailed[0].id} (base scene active)`
          : `${allFailed.length} detail packs unavailable (base scene active)`;
    },
    visitorOptions:()=>({...state.layers,ambience:state.audioAmbience,narration:state.audioNarration}),
    onVisitorAction:action=>{
      if(action==="ambience")return setAudioAmbience(!state.audioAmbience);
      if(action==="narration")return setAudioNarration(!state.audioNarration);
      if(action in layerCheckboxMap)return $(action).click();
      if(action==="prev"||action==="next")return engine.cb.onVrDate(action==="prev"?-1:1);
      if(action==="low"||action==="medium")setGraphicsQuality(action);
      else if(action==="view-now"||action==="view-complete")$(action).click();
    },
    onExplainRequest: explainInHeadset,
    onVrDate:delta=>{
      pauseTimeline();
      const m=getMilestones()[Math.max(0,Math.min(getMilestones().length-1,state.activeMilestoneIdx+delta))];
      if(!m)return;
      setTimelineT(m.t);
      audioXr.speak((state.lang==="hi"?m.period_hi||m.period_en:m.period_en)+" · "+(state.lang==="hi"?m.label_hi:m.label_en),state.lang);
    },
    allowGaze: ()=>state.ready && state.consented && !document.hidden && !document.querySelector("dialog[open],.modal-backdrop:not([hidden])"),
    onGazeSample: (v57Obj) => {
      queueTelemetry("gaze", 1, {
        v57Object: v57Obj.name,
        meta: { layer: v57Obj.layer, provenance: v57Obj.provenance },
      });
    },
    onCaliperMeasured: (m) => {
      const pill = $("xr-active-pill");
      if (!pill) return;
      pill.hidden = false;
      pill.textContent = `3D Surface Span: ${m.mm} mm (${m.meters} m · graphic-scale units)`;
    },
  });

  engine.timeline.setLayers(state.layers);
  const { v57Graph, evidenceRegister } = await engine.init();
  state.v57Graph = v57Graph;
  state.evidenceRegister = evidenceRegister || [];
  if ($("register-count-badge")) $("register-count-badge").textContent = String(state.evidenceRegister.length);

  engine.populatePoiMarkers?.(state.bootstrap.pois, state.activePoiId);
  const engineChapters = engine.getCinematicChapters?.();
  if (Array.isArray(engineChapters) && engineChapters.length > 0) {
    state.cinematicChapters = engineChapters;
  }
  buildGpuAndScansModal();

  // Restore saved preferences & honor query params (?t=, ?mode=, ?compare=, ?quality=, ?stage=, ?epoch=, ?view=, ?section=, ?clean=1)
  const savedPrefs = loadSavedPrefs();
  const qp = new URLSearchParams(window.location.search);

  if (savedPrefs.lang === "en" || savedPrefs.lang === "hi") {
    state.lang = savedPrefs.lang;
  }
  const defaultQuality = engine.limitedGpu ? engine.questProfile.defaultQuality : "medium";
  const initQuality = qp.get("quality") || savedPrefs.graphicsQuality || defaultQuality;
  setGraphicsQuality(initQuality, { persist: false });

  // Resolve initial continuous timeline t before dismissing loader so v2 renders cleanly on frame 0
  let initT = 1.0;
  const qpT = qp.get("t");
  const initStageParam = qp.get("stage") || qp.get("epoch");
  const initVariant = qp.get("variant") || savedPrefs.variantMode;
  if (qpT !== null && qpT !== "" && Number.isFinite(Number(qpT))) {
    initT = Math.max(0, Math.min(1, Number(qpT)));
  } else if (initStageParam) {
    const mIdx = resolveMilestoneIndex(initStageParam);
    initT = getMilestones()[mIdx]?.t ?? 1.0;
  } else if (initVariant === "restored") {
    initT = 0.475;
  }
  applyTimelineTInternal(initT, { fromEngine: false, opts: { animate: false, source: "init" } });
  $("loading-overlay").hidden = true;

  if (savedPrefs.backdropMode && savedPrefs.backdropMode !== engine.backdropMode) {
    engine.setBackdropMode?.(savedPrefs.backdropMode);
    if ($("ctrl-backdrop")) {
      $("ctrl-backdrop").classList.toggle("active", savedPrefs.backdropMode === "daylight");
      $("ctrl-backdrop").textContent = savedPrefs.backdropMode === "daylight" ? "Valley Sky" : "Studio";
    }
  }
  if (typeof savedPrefs.solarHour === "number") {
    engine._timelineDrivesSolar = false;
    engine.clockMode = "manual";
    engine.solarHour = savedPrefs.solarHour;
    const { hour } = engine.updateClockAndSky?.() || { hour: savedPrefs.solarHour };
    if ($("solar-hour-slider")) $("solar-hour-slider").value = hour.toFixed(1);
    if ($("solar-time-label")) {
      $("solar-time-label").textContent = `${String(Math.floor(hour)).padStart(2, "0")}:${String(Math.floor((hour % 1) * 60)).padStart(2, "0")}`;
    }
  }
  if (["temple","local"].includes(savedPrefs.clockMode)) {
    engine._timelineDrivesSolar=false;
    engine.clockMode=$("clock-mode-select").value=savedPrefs.clockMode;
    engine.updateClockAndSky();
  }
  if (savedPrefs.weather) {
    engine.setWeather?.(savedPrefs.weather);
    document.querySelectorAll("#weather-choice-group button").forEach((x) => x.classList.toggle("active", x.dataset.weather === savedPrefs.weather));
  }
  if (typeof savedPrefs.exposure === "number") {
    engine.setExposure?.(savedPrefs.exposure);
    if ($("exposure-slider")) $("exposure-slider").value = String(savedPrefs.exposure);
    if ($("exposure-val")) $("exposure-val").textContent = savedPrefs.exposure.toFixed(2);
  }
  if (typeof savedPrefs.shadowsEnabled === "boolean") {
    engine.setShadowsEnabled?.(savedPrefs.shadowsEnabled);
    if ($("chk-shadows")) $("chk-shadows").checked = savedPrefs.shadowsEnabled;
  }
  if (typeof savedPrefs.ultraPillarDetail === "boolean") {
    engine.setUltraPillarDetail?.(savedPrefs.ultraPillarDetail);
    if ($("chk-ultra-pillars")) $("chk-ultra-pillars").checked = savedPrefs.ultraPillarDetail;
  }

  if(qp.get("arFallback")==="1"){
    const message=$("xr-active-pill");
    message.hidden=false;
    message.textContent=state.lang==="hi"?"AR उपलब्ध नहीं है। 3D दृश्य खुला है।":"AR unavailable on this device. Continue in 3D.";
    setTimeout(()=>{if(message.textContent.startsWith("AR "))message.hidden=true;},6500);
  }
  const initView = qp.get("view");
  if (initView) activateTargetView(initView, { persist: false });
  const initSection = qp.get("section");
  if (initSection) applySectionPresetUI(initSection);

  applyLocalization();
  loadStage4EvolutionData();
  if (!state.consentDecided) {
    await new Promise(resolve=>{finishPrivacy=resolve;showPrivacy();});
  }
  state.ready=true;
  state.poiEnteredAt=performance.now();
  if (qp.get("mode") === "cinematic") {
    setExperienceMode("cinematic", { autoPlay: qp.get("autoplay") !== "0" });
  } else if (qp.get("compare") === "1") {
    setComparisonEnabled(true);
  }
  if (qp.get("film") === "1") {
    openStage4Film({ seekToCurrentT: true, autoPlay: false });
  }
  if (qp.get("clean") === "1") {
    setOverlaysHidden(true);
  }

  if(qp.get("mode")==="hall") {
    enterHistory(null,.475);
    $("hall-study").click();
  } else if (qp.get("mode") === "timeline") enterHistory(initStageParam, qpT);
  else if (!["mode","view","section","variant","stage","epoch","t","compare","film","clean"].some(k => qp.has(k))) openEntrance();
  $("admin-access").hidden=!state.bootstrap.admin_enabled;
  await refreshRecommendations();
  updateRoomControls();

  setInterval(broadcastPose, 1400);
  let lastPoint="";
  setInterval(()=>{
    if(!state.consented || !state.ready || document.hidden || document.querySelector("dialog[open],.modal-backdrop:not([hidden])")) return;
    const position=engine.getWorldCameraPosition().toArray().map(n=>Math.round(n*2)/2);
    if(position.join()===lastPoint) return;
    lastPoint=position.join();
    queueTelemetry("movement_path",1,{meta:{position,mode:engine.interactionMode}});
  },2500);
  document.addEventListener("visibilitychange",()=>{state.poiEnteredAt=performance.now();});
  window.addEventListener("pagehide",()=>{
    if(state.consented && !_staticHostingMode && state.pendingEvents.length) navigator.sendBeacon("/api/telemetry",new Blob([JSON.stringify({userId:USER_ID,events:state.pendingEvents.splice(0,40)})],{type:"application/json"}));
  });
  setInterval(()=>{
    if (engine.sunCyclePlaying || ["local","temple"].includes(engine.clockMode)) {
      const {hour}=engine.updateClockAndSky();
      $("solar-time-label").textContent=[Math.floor(hour),Math.floor(hour%1*60)].map(n=>String(n).padStart(2,"0")).join(":");
      $("solar-hour-slider").value=hour;
    }
  },1500);
  setInterval(flushTelemetryAndRefreshXai, 9000);
}

/* ==========================================================================
   DOM EVENT WIRING
   ========================================================================== */
const bindClick = (id, fn) => {
  const el = $(id);
  if (el) el.onclick = fn;
};

// Modals close
document.querySelectorAll("[data-close]").forEach((btn) => {
  btn.onclick = () => {
    const target = $(btn.dataset.close);
    if (target?.id==="modal-research") $("research-video-player").pause();
    if (target?.id === "modal-stage4-film") {
      closeStage4Film();
      return;
    }
    if (target?.id==="consent-modal") { if(state.consentDecided) target.close(); return; }
    if (target) target.hidden = true;
  };
});
document.querySelectorAll(".modal-backdrop").forEach((bd) => {
  bd.addEventListener("click", (e) => {
    if (e.target === bd) {
      if(bd.id==="modal-research") $("research-video-player").pause();
      if (bd.id === "modal-stage4-film") closeStage4Film();
      else bd.hidden = true;
    }
  });
});

// Top Bar Primary Navigation
const lensYears = [860, 920, 1550, 1937, 2026];
function yearPosition(ms, year) {
  const i = ms.findIndex(m => m.year >= year);
  if (i <= 0) return i === 0 ? ms[0].t : 1;
  const a = ms[i - 1], b = ms[i];
  return a.t + (b.t - a.t) * (year - a.year) / (b.year - a.year);
}
function syncLens(ms, current) {
  const stops = $("timeline-stops");
  if (!stops.childElementCount) {
    for (const year of lensYears) {
      const btn = document.createElement("button");
      btn.className = "track-btn";
      btn.textContent = year;
      btn.onclick = () => {
        pauseTimeline();
        setTimelineT(yearPosition(getMilestones(), year));
        queueTelemetry("timeslider", year);
      };
      stops.append(btn);
    }
  }
  const selected = lensYears.findIndex(year => Math.abs(yearPosition(ms, year) - state.timelineT) < 0.0001);
  const key = [state.lang, current.id, selected].join("/");
  if (stops.dataset.key === key) return;
  stops.dataset.key = key;
  Array.from(stops.children).forEach((b, i) => {
    b.classList.toggle("active", i === selected);
    b.setAttribute("aria-pressed", String(i === selected));
  });
  const hi = state.lang === "hi";
  $("timeline-active-year").textContent = selected >= 0 ? lensYears[selected] : (hi && current.period_hi) || current.period_en;
  $("timeline-caption").textContent = current.t === 1
    ? (hi ? "2026 के सर्वेक्षण पर आधारित पुनर्निर्माण। चट्टान और नक्काशी के कुछ भाग अनुमानित हैं।" : "Reconstructed from the 2026 survey. Parts of the rock face and carving detail are inferred.")
    : (hi && current.summary_hi) || current.summary_en;
}
function localizeMuseum() {
  const hi = state.lang === "hi";
  $("lbl-tools-title").textContent=hi?"मालादेवी मंदिर":"Maladevi Temple";
  $("view-now").textContent=hi?"वर्तमान":"Today";
  $("view-complete").textContent=hi?"पूर्ण · 900 ई.":"Complete · c. 900";
  $("visit-button").setAttribute("aria-label",hi?"मेन्यू खोलें":"Open visitor menu");
  for (const [id,en,hn] of [
    ["menu-brand","DIGITAL MUSEUM","डिजिटल संग्रहालय"],["menu-era","9th century","9वीं शती"],["menu-dates","21 milestones","21 पड़ाव"],
    ["menu-story","On a sandstone ridge above Gyaraspur, a temple rises from the rock. Walk through its carved halls or travel through the centuries to see how the monument changed.","ग्यारसपुर की बलुआ पत्थर की पहाड़ी पर चट्टान से उभरते मंदिर के नक्काशीदार मंडप में घूमें। समयरेखा पर देखें कि सदियों में यह स्मारक कैसे बदला।"],
    ["menu-title","Maladevi Temple","मालादेवी मंदिर"],["menu-place","GYARASPUR · MADHYA PRADESH","ग्यारसपुर · मध्य प्रदेश"],
    ["menu-language","हिन्दी","English"],["menu-archive","Photo archive","चित्र संग्रह"],["menu-tools","Settings & XR","सेटिंग और XR"],
    ["menu-film","Watch film","फ़िल्म देखें"],["mode-history","Timeline","समयरेखा"],["lens-heading","Time lens","काल दर्शन"],
    ["free-time","Time lens","काल दर्शन"],["free-archive","Guide","यात्रा"],["menu-guide","Guided tours","निर्देशित यात्रा"],["station-compare","Compare eras","काल तुलना"],["station-graph","Connections","संबंध"],["ei-deeper","Related research","संबंधित शोध"]
  ]) $(id).textContent = hi ? hn : en;
  for (const [id,en,hn,desc,translation] of [
    ["menu-explore","Explore freely","स्वतंत्र अन्वेषण","Orbit, walk and inspect carvings","घूमें और नक्काशी देखें"],
    ["menu-history","Timeline","समयरेखा","From the natural ridge to 2026","प्राकृतिक पहाड़ी से 2026 तक"],
    ["menu-cinema","Cinematic","वृत्तचित्र","Follow the guided camera","निर्देशित यात्रा देखें"]
  ]) {
    $(id).querySelector("strong").textContent = hi ? hn : en;
    $(id).querySelector("small").textContent = hi ? translation : desc;
  }
  const views = $("free-views");
  views.replaceChildren(new Option(hi ? "दृश्य" : "Camera views", ""));
  document.querySelectorAll("[data-target-view]").forEach(b => views.add(new Option(b.textContent, b.dataset.targetView)));
  syncMuseum();
}
function syncMuseum() {
  const history = !!state.historySession;
  const cinema = state.experienceMode === "cinematic";
  $("timeline-dock").hidden = !history && !cinema;
  $("free-controls").hidden = history || cinema;
  document.body.classList.toggle("in-history", history);
  for (const [id, active] of [["mode-history", history], ["mode-interactive-btn", !history && !cinema], ["mode-cinematic-btn", cinema]]) {
    $(id).classList.toggle("active", active);
    $(id).setAttribute("aria-selected", String(active));
  }
  const walking = engine?.interactionMode === "walk";
  $("free-walk").textContent = state.lang === "hi" ? (walking ? "परिक्रमा" : "चलें") : (walking ? "Orbit" : "Walk");
}
function openMuseum() {
  endGuide();
  if (state.timelinePlaying || state.cinematicPlaying) pauseTimeline();
  setToolsDrawerOpen(false);
  $("museum-menu").showModal();
  frameMenu();
}
function frameMenu() {
  if (!engine?.camera || engine.renderer.xr.isPresenting) return;
  const camera = engine.camera;
  if ($("museum-menu").open) {
    const wide = innerWidth > 740;
    camera.setViewOffset(innerWidth, innerHeight, -innerWidth * (wide ? .215 : .14), innerHeight * (wide ? 0 : .16), innerWidth, innerHeight);
  } else camera.clearViewOffset();
  engine.markDirty();
}
window.addEventListener("resize", () => { if ($("museum-menu").open) frameMenu(); });
$("museum-menu").addEventListener("close", frameMenu);
function openEntrance() {
  engine.camera.position.set(27, 12, 25);
  engine.orbit.target.set(1, 6.4, 0);
  engine.orbit.update();
  openMuseum();
}
function enterHistory(key, t) {
  endGuide();
  $("museum-menu").close();
  if (state.historySession) return;
  if (state.experienceMode === "cinematic") setExperienceMode("interactive");
  if (state.compareEnabled) setComparisonEnabled(false);
  pauseTimeline();
  setToolsDrawerOpen(false);
  closeElementInspector({ notifyEngine: true });
  $("right-inspector").hidden = true;
  const session = state.historySession = {
    direction: state.timelineDirection,
    t: state.timelineT, solar: engine.solarHour, clock: engine.clockMode, drives: engine._timelineDrivesSolar,
    cycle: engine.sunCyclePlaying, walkPad: !$("touch-walk-pad").hidden, walkHint: !$("xr-active-pill").hidden
  };
  $("touch-walk-pad").hidden = $("xr-active-pill").hidden = true;
  engine.sunCyclePlaying = false;
  engine._timelineDrivesSolar = true;
  setTimelineDirection(1);
  setTimelineT(session.t);
  setModeButtonsActive("ctrl-orbit");
  syncMuseum();
  $("close-history").focus({preventScroll:true});
  engine.flyToTimelineOverview({
    duration: matchMedia("(prefers-reduced-motion: reduce)").matches ? 1 : 1050,
    onComplete: () => {
      if (state.historySession !== session || session.interacted) return;
      if (key != null) selectDate(resolveMilestoneIndex(key));
      else setTimelineT(t == null ? 0 : Number(t));
      syncTimelineUI();
    }
  });
}
function exploreFreely() {
  $("museum-menu").close();
  const saved = state.historySession;
  if (state.experienceMode === "cinematic") setExperienceMode("interactive");
  if (saved) {
    pauseTimeline();
    state.historySession = null;
    setContextDrawerOpen(false);
    if (state.compareEnabled) setComparisonEnabled(false);
    engine._timelineDrivesSolar = saved.drives;
    engine.clockMode = saved.clock;
    engine.solarHour = saved.solar;
    engine.sunCyclePlaying = saved.cycle;
    setTimelineDirection(saved.direction);
    setTimelineT(saved.t);
    engine.updateClockAndSky();
    engine.flyToSavedPose({
      duration: matchMedia("(prefers-reduced-motion: reduce)").matches ? 1 : 760,
      onComplete: () => {
        setModeButtonsActive(engine.interactionMode === "walk" ? "ctrl-walk" : "ctrl-orbit");
        $("touch-walk-pad").hidden = !saved.walkPad;
        $("xr-active-pill").hidden = !saved.walkHint;
        syncMuseum();
      }
    });
  }
  syncMuseum();
}
function startCinema() {
  endGuide();
  exploreFreely();
  setExperienceMode("cinematic", {autoPlay:true});
}
for (const type of ["pointerdown","keydown"]) $("timeline-dock").addEventListener(type, () => {
  if (state.historySession) state.historySession.interacted = true;
}, true);
bindClick("btn-brand-home", openMuseum);
bindClick("menu-language", () => $("btn-lang-toggle").click());
bindClick("menu-explore", exploreFreely);
bindClick("menu-history", () => enterHistory());
bindClick("menu-cinema", startCinema);
bindClick("menu-archive", () => { $("museum-menu").close(); openModal("modal-research"); });
bindClick("menu-tools", () => { exploreFreely(); setToolsDrawerOpen(true); });
bindClick("menu-film", () => { $("museum-menu").close(); openStage4Film({seekToCurrentT:false,autoPlay:true}); });
bindClick("mode-interactive-btn", exploreFreely);
bindClick("mode-cinematic-btn", startCinema);
bindClick("mode-history", () => enterHistory());
bindClick("hall-study",()=>{
  const session=state.historySession;
  if(!session)return;
  session.interacted=true;
  pauseTimeline();
  if(state.compareEnabled)setComparisonEnabled(false);
  setContextDrawerOpen(false);
  if(session.hall){
    session.hall=false;
    engine.flyToTimelineOverview({savePose:false});
  }else{
    session.hall=true;
    setTimelineT(.475);
    engine.flyToCompletedHall();
  }
  syncTimelineUI();
});
bindClick("close-history", exploreFreely);
bindClick("free-time", () => {
  setToolsDrawerOpen(true);
  $("time-lens").scrollIntoView({block:"nearest"});
  $("timeline-stops").firstElementChild?.focus({preventScroll:true});
});
function routeOptions() {
  const [linear, hub] = state.bootstrap.baseline_tours;
  return [
    {id:"axis",name:tr("Entrance to sanctuary","प्रवेश से गर्भगृह तक"),stops:linear.stops},
    {id:"carvings",name:tr("Carving and craft","नक्काशी और शिल्प"),stops:hub.branches.carvings},
    {id:"iconography",name:tr("Images and belief","प्रतिमाएँ और आस्था"),stops:hub.branches.iconography},
    {id:"engineering",name:tr("Rock, roofs and repair","चट्टान, छत और संरक्षण"),stops:hub.branches.engineering}
  ];
}
function guideMenu() {
  $("museum-menu").close();
  exploreFreely();
  setToolsDrawerOpen(false);
  const list=$("guide-routes");
  list.replaceChildren();
  $("guide-heading").textContent=tr("Choose a guided tour","निर्देशित यात्रा चुनें");
  $("guide-note").textContent=tr("Illustrated reconstructions. Follow the sacred axis in order, or choose a theme and jump between stops. Listen in English or Hindi with a voice installed on this device.","चित्र अनुमानित हैं। क्रम से भ्रमण करें या एक विषय चुनकर किसी भी पड़ाव पर जाएँ। इस उपकरण की आवाज़ से हिन्दी या अंग्रेज़ी में सुनें।");
  const photos=["target-01-east-front","target-03-south-elevation","target-02-interior-hall","target-05-west-rear"];
  routeOptions().forEach((route,i)=>{
    const b=document.createElement("button");
    const img=document.createElement("img");
    img.src="/assets/targets/"+photos[i]+".jpg";
    img.alt="";
    const title=document.createElement("strong"), meta=document.createElement("small");
    title.textContent=route.name;
    meta.textContent=(i?tr("Thematic","विषयगत"):tr("Linear","क्रमिक"))+" · "+route.stops.length+tr(" stops"," पड़ाव");
    b.append(img,meta,title);
    b.onclick=()=>{
      closeAllModals();
      state.activeGuide=route;
      if(state.compareEnabled) setComparisonEnabled(false);
      if(state.timelineT<.455) setTimelineT(.475);
      guideStep(0);
    };
    list.append(b);
  });
  openModal("modal-guide");
}
function endGuide() {
  if (!state.activeGuide) return;
  state.activeGuide=null;
  $("guide-dock").hidden=true;
  $("live-voice-dock").hidden=true;
  audioXr.stopSpeech();
  document.body.classList.remove("guiding");
}
function guideStep(i) {
  const route=state.activeGuide;
  if(!route) return;
  if(i>=route.stops.length) return endGuide();
  state.activeTourIndex=Math.max(0,i);
  $("guide-dock").hidden=false;
  document.body.classList.add("guiding");
  closeElementInspector();
  $("right-inspector").hidden=true;
  $("live-voice-dock").hidden=true;
  audioXr.stopSpeech();
  selectPoi(route.stops[state.activeTourIndex],{fly:true});
  renderGuide();
  if (state.audioNarration) playStoryNarration();
}
function renderGuide() {
  const route=state.activeGuide;
  if(!route) return;
  const n=state.activeTourIndex;
  const select=$("guide-stop");
  select.replaceChildren(...route.stops.map((id,i)=>new Option((i+1)+" / "+route.stops.length+"   "+shortTitle(getPoi(id)),String(i))));
  select.selectedIndex=n;
  $("guide-back").disabled=n===0;
  $("guide-next").textContent=n===route.stops.length-1?tr("Finish","समाप्त"):tr("Next →","आगे →");
  $("guide-detail").textContent=tr("Read","पढ़ें");
  $("guide-voice").textContent=tr("Listen","सुनें");
  $("guide-why").textContent=tr("Why this?","क्यों?");
  $("guide-skip").textContent=tr("Tours","यात्राएँ");
}
function inspectRelated() {
  const el=state.selectedElement;
  const description=[el?.id,el?.name_en,el?.category].join(" ").toLowerCase();
  const map=[[/shikhara|tower|spire/,"shikhara-superstructure"],[/hall|mandapa roof|dome|pier/,"gudhamandapa-hall"],[/sanctum|shrine|jina/,"garbhagriha-sanctum"],[/balcon|crest/,"south-balcony-crest"],[/pillar|capital/,"porch-pillar-p4"],[/porch|cornice/,"mukhamandapa-porch"],[/cliff|bedrock|ridge|hill|terrain|rock/,"nw-rock-cut-junction"],[/north.*rail/,"east-entrance-north-img086"],[/east|entrance|door/,"east-entrance-south-v57"]];
  const id=map.find(([pattern])=>pattern.test(description))?.[1];
  if(id) selectPoi(id,{fly:false,isDeviation:true});
  setToolsDrawerOpen(false);
  closeElementInspector();
  $("right-inspector").hidden=false;
  state.inspectorTab="overview";
  renderInspector();
}
function compareCondition(id) {
  if(state.whatIfView) {
    setComparisonEnabled(false);
    return;
  }
  endGuide();
  closeAllModals();
  closeElementInspector();
  setToolsDrawerOpen(false);
  $("right-inspector").hidden=true;
  pauseTimeline();
  state.whatIfView={t:state.timelineT};
  selectPoi(id,{fly:true});
  setComparisonEnabled(true,{leftT:1,rightT:.475,splitRatio:.5});
  $("condition-return").hidden=false;
  $("condition-return").textContent=tr("Close restoration study ×","पुनर्निर्माण बंद करें ×");
  queueTelemetry("whatif_view",1,{poiId:id});
}
function explainInHeadset() {
  if(!state.ready) return;
  const b=state.xaiBundle;
  const next=b?.recommendations?.find(r=>r.poi_id===state.nextPoiId);
  const line=next?.xai.active_explanation || tr("Private mode follows the curated tour.","निजी मोड में निर्धारित यात्रा दिखाई जाती है।");
  const message=shortTitle(getPoi(state.nextPoiId))+". "+line;
  $("voice-dock-persona").textContent=tr("Why this?","यह क्यों?");
  $("voice-dock-text").textContent=message;
  $("live-voice-dock").hidden=false;
  audioXr.speak(message,state.lang);
  queueTelemetry("why_this",1,{poiId:state.nextPoiId});
}
bindClick("menu-guide",guideMenu);
bindClick("guide-skip",guideMenu);
bindClick("guide-close",endGuide);
bindClick("guide-back",()=>guideStep(state.activeTourIndex-1));
bindClick("guide-next",()=>guideStep(state.activeTourIndex+1));
bindClick("guide-voice",playStoryNarration);
bindClick("guide-detail",()=>{$("right-inspector").hidden=false;renderInspector();});
bindClick("guide-why",()=>openModal("modal-xai"));
$("guide-stop").onchange=e=>guideStep(Number(e.target.value));
bindClick("condition-return",()=>setComparisonEnabled(false));
bindClick("ei-deeper",inspectRelated);
bindClick("guide-language",()=>$("btn-lang-toggle").click());
$("btn-goto-next-rec").onkeydown=e=>{if([" ","Enter"].includes(e.key)){e.preventDefault();$("btn-goto-next-rec").click();}};

bindClick("free-archive",guideMenu);
bindClick("station-compare",()=>compareCondition(state.activePoiId));
bindClick("station-xray",()=>{ $("ctrl-xray").click();$("right-inspector").hidden=true; });
bindClick("station-graph",()=>openModal("modal-kg"));
bindClick("free-walk", () => $(engine.interactionMode === "walk" ? "ctrl-orbit" : "ctrl-walk").click());
$("free-views").onchange = e => {
  if (e.target.value) activateTargetView(e.target.value);
  e.target.selectedIndex = 0;
};
bindClick("btn-toggle-compare", () => setComparisonEnabled(!state.compareEnabled));
bindClick("btn-sound-toggle", () => {
  const anyOn = state.audioAmbience || state.audioNarration;
  if (anyOn) {
    setAudioAmbience(false);
    setAudioNarration(false);
  } else {
    setAudioAmbience(true);
  }
});
bindClick("btn-lang-toggle", async () => {
  state.lang = state.lang === "hi" ? "en" : "hi";
  savePrefs({ lang: state.lang });
  applyLocalization();
  await apiPost("/api/profile", { userId: USER_ID, language: state.lang }).catch(() => {});
  await refreshRecommendations();
});
bindClick("btn-toggle-overlays", () => setOverlaysHidden(!state.overlaysHidden));
bindClick("btn-show-overlays", () => setOverlaysHidden(false));
bindClick("btn-fullscreen", () => {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen?.().catch(() => {});
  } else {
    document.exitFullscreen?.().catch(() => {});
  }
});
bindClick("btn-toggle-tools", () => setToolsDrawerOpen(!state.toolsOpen));
bindClick("btn-close-tools", () => setToolsDrawerOpen(false));

// Continuous Documentary Timeline Controls
if ($("tl-scrubber")) {
  const scrub=$("tl-scrubber"),tip=$("era-tip");
  function previewEra(e){
    const rect=scrub.getBoundingClientRect();
    const t=Math.max(0,Math.min(1,(e.clientX-rect.left)/rect.width));
    const m=getMilestones()[findNearestMilestoneIndex(t)];
    if(!m)return;
    tip.hidden=false;tip.style.left=(t*100)+"%";
    tip.textContent=(state.lang==="hi"?m.period_hi:null)||m.period_en;
    const half=tip.offsetWidth/2;
    tip.style.left=Math.min(rect.width-half,Math.max(half,t*rect.width))+"px";
  }
  scrub.onpointermove=previewEra;
  scrub.onpointerdown=e=>{pauseTimeline();previewEra(e);};
  scrub.onpointercancel=scrub.onpointerleave=scrub.onpointerup=scrub.onblur=()=>tip.hidden=true;
  let scrubFrame=0, latestT=0;
  function flushScrub(){
    cancelAnimationFrame(scrubFrame);
    scrubFrame=0;
    const t=latestT;
    setTimelineT(t, { animate: false, source: "scrub" });
  }
  scrub.addEventListener("change",()=>{if(scrubFrame)flushScrub();});
  $("tl-scrubber").oninput = (e) => {
    if(state.historySession)state.historySession.interacted=true;
    const t = Math.max(0, Math.min(1, Number(e.target.value) / 1000));
    latestT=t;
    if(!scrubFrame)scrubFrame=requestAnimationFrame(flushScrub);
    bumpCinematicUiActivity();
  };
}
bindClick("tl-play", () => toggleTimelinePlay());
bindClick("tl-restart", () => restartTimeline());
bindClick("tl-reverse", () => setTimelineDirection(state.timelineDirection < 0 ? 1 : -1));
if ($("tl-speed-select")) {
  $("tl-speed-select").onchange = (e) => setTimelineSpeed(Number(e.target.value));
}
bindClick("tl-context-toggle", () => setContextDrawerOpen(!state.contextOpen));
bindClick("btn-stage4-film", () => openStage4Film({ seekToCurrentT: true, autoPlay: false }));
$("date-index").onchange = e => selectDate(Number(e.target.value));
bindClick("date-back", () => selectDate(state.activeMilestoneIdx - 1));
bindClick("date-forward", () => selectDate(state.activeMilestoneIdx + 1));
bindClick("tl-prev", () => stepMilestone(-1));
bindClick("tl-next", () => stepMilestone(1));
bindClick("tl-open-photo-compare", () => openModal("modal-research"));

// Stage 4 150s HD Film Modal Controls & 3D Synchronization
const stage4VideoEl = $("stage4-film-video");
if (stage4VideoEl) {
  stage4VideoEl.addEventListener("timeupdate", () => syncStage4FilmUI({ sync3d: true, force3d: false }));
  stage4VideoEl.addEventListener("seeking", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("seeked", () => syncStage4FilmUI({ sync3d: true, force3d: true }));
  stage4VideoEl.addEventListener("play", () => syncStage4FilmUI({ sync3d: true, force3d: true }));
  stage4VideoEl.addEventListener("playing", () => syncStage4FilmUI({ sync3d: true, force3d: false }));
  stage4VideoEl.addEventListener("pause", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("ended", () => syncStage4FilmUI({ sync3d: true, force3d: true }));
  stage4VideoEl.addEventListener("loadedmetadata", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("loadeddata", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("emptied", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("abort", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("error", () => syncStage4FilmUI({ sync3d: false }));
  stage4VideoEl.addEventListener("ratechange", () => syncStage4FilmUI({ sync3d: false }));
}
bindClick("btn-stage4-play", () => toggleStage4Play());
bindClick("btn-stage4-restart", () => restartStage4Film({ autoPlay: false }));
document.querySelectorAll("#stage4-speed-group button").forEach((b) => {
  b.onclick = () => {
    const rate = Number(b.dataset.rate) || 1;
    if (stage4VideoEl) stage4VideoEl.playbackRate = rate;
    document.querySelectorAll("#stage4-speed-group button").forEach((x) => x.classList.toggle("active", x === b));
  };
});
if ($("chk-stage4-sync-3d")) {
  $("chk-stage4-sync-3d").onchange = (e) => setStage4Sync3d(e.target.checked);
}
bindClick("btn-stage4-from-3d", () => {
  if (!stage4VideoEl) return;
  const sec = timelineTToStage4VideoSec(state.timelineT);
  try {
    stage4VideoEl.currentTime = Math.max(0, Math.min(149.8, sec));
  } catch {}
  syncStage4FilmUI({ sync3d: false });
});
bindClick("btn-stage4-to-3d", () => {
  const mappedT = stage4VideoSecToTimelineT(stage4VideoEl?.currentTime || 0);
  closeStage4Film();
  setTimelineT(mappedT, { animate: true, source: "stage4-explore" });
});

document.querySelectorAll(".tl-phase-btn").forEach((b) => {
  b.onclick = () => {
    const jt = Number(b.dataset.jumpT);
    if (Number.isFinite(jt)) setTimelineT(jt, { animate: true });
  };
});

// Cinematic Camera Resume & Auto-Hide Activity Listeners
bindClick("btn-cinematic-resume-cam", () => cinematicSetManualOverride(false));

for (const hudId of ["top-bar", "timeline-dock"]) {
  const el = $(hudId);
  if (el) {
    el.addEventListener("pointerenter", () => {
      state.pointerOverHud = true;
      bumpCinematicUiActivity();
    });
    el.addEventListener("pointerleave", () => {
      state.pointerOverHud = false;
      bumpCinematicUiActivity();
    });
  }
}
window.addEventListener("pointermove", () => bumpCinematicUiActivity(), { passive: true });
window.addEventListener("pointerdown", () => bumpCinematicUiActivity(), { passive: true });
window.addEventListener("touchstart", () => bumpCinematicUiActivity(), { passive: true });

// Split Comparison Overlay Controls & Draggable Divider
if ($("compare-left-select")) {
  $("compare-left-select").onchange = (e) => {
    setTimelineT(Number(e.target.value));
    syncCompareOverlayUI();
    pushComparisonStateToEngine();
  };
}
if ($("compare-right-select")) {
  $("compare-right-select").onchange = (e) => {
    state.compareRightT = Math.max(0, Math.min(1, Number(e.target.value)));
    syncCompareOverlayUI();
    pushComparisonStateToEngine();
  };
}
bindClick("btn-compare-swap", () => {
  const oldLeft = state.timelineT;
  const oldRight = state.compareRightT;
  state.compareRightT = oldLeft;
  setTimelineT(oldRight);
  syncCompareOverlayUI();
  pushComparisonStateToEngine();
});
bindClick("btn-compare-exit", () => setComparisonEnabled(false));

const compareDivider = $("compare-divider");
if (compareDivider) {
  let dragging = false;
  const updateFromClientX = (clientX) => {
    const ratio = Math.max(0.05, Math.min(0.95, clientX / Math.max(1, window.innerWidth)));
    state.compareSplitRatio = ratio;
    syncCompareOverlayUI();
    pushComparisonStateToEngine();
  };
  compareDivider.addEventListener("pointerdown", (e) => {
    dragging = true;
    compareDivider.setPointerCapture?.(e.pointerId);
    updateFromClientX(e.clientX);
    e.preventDefault();
  });
  compareDivider.addEventListener("pointermove", (e) => {
    if (!dragging) return;
    updateFromClientX(e.clientX);
  });
  const endDrag = (e) => {
    if (!dragging) return;
    dragging = false;
    compareDivider.releasePointerCapture?.(e.pointerId);
  };
  compareDivider.addEventListener("pointerup", endDrag);
  compareDivider.addEventListener("pointercancel", endDrag);
  compareDivider.addEventListener("keydown", (e) => {
    const step = e.shiftKey ? 0.08 : 0.02;
    if (e.key === "ArrowLeft") {
      state.compareSplitRatio = Math.max(0.05, state.compareSplitRatio - step);
      syncCompareOverlayUI();
      pushComparisonStateToEngine();
      e.preventDefault();
    } else if (e.key === "ArrowRight") {
      state.compareSplitRatio = Math.min(0.95, state.compareSplitRatio + step);
      syncCompareOverlayUI();
      pushComparisonStateToEngine();
      e.preventDefault();
    }
  });
}

// Element Inspection Card Controls
bindClick("btn-close-element-inspector", () => closeElementInspector({ notifyEngine: true }));
bindClick("btn-ei-focus", () => {
  if (state.selectedElement?.id) {
    engine?.selectElementById?.(state.selectedElement.id, { fly: true });
  }
});
bindClick("btn-ei-register", () => openModal("modal-register"));

// Historical Layer Toggles
const layerCheckboxMap = {
  "chk-layer-original": "originalArchitecture",
  "chk-layer-deterioration": "deterioration",
  "chk-layer-asi": "asiRestoration",
  "chk-layer-construction": "constructionStaging",
  "chk-layer-vegetation": "vegetation",
};
for (const [id, key] of Object.entries(layerCheckboxMap)) {
  const chk = $(id);
  if (chk) chk.onchange = (e) => setLayerVisibility({ [key]: Boolean(e.target.checked) });
}

// Graphics Quality Preset Buttons
document.querySelectorAll("#quality-preset-group button").forEach((b) => {
  b.onclick = () => setGraphicsQuality(b.dataset.quality);
});

// Opt-in Audio Checkboxes
if ($("chk-audio-ambience")) $("chk-audio-ambience").onchange = (e) => setAudioAmbience(e.target.checked);
if ($("chk-audio-narration")) $("chk-audio-narration").onchange = (e) => setAudioNarration(e.target.checked);

// Keyboard Shortcuts
window.addEventListener("keydown", (e) => {
  if (!state.ready || document.querySelector("dialog[open]")) return;
  if (!state.historySession && state.experienceMode === "interactive" && !state.stage4FilmOpen &&
      [" ", "ArrowLeft", "ArrowRight"].includes(e.key)) return;
  bumpCinematicUiActivity();
  const tag = (document.activeElement?.tagName || "").toLowerCase();
  if (e.key!=="Escape" && (tag === "input" || tag === "textarea" || tag === "select")) return;

  if (tag === "button" && e.key === " ") return;
  if (e.key === " ") {
    if (state.stage4FilmOpen && !$("modal-stage4-film")?.hidden) {
      const vid = $("stage4-film-video");
      if (vid && document.activeElement !== vid) {
        e.preventDefault();
        toggleStage4Play();
      }
      return;
    }
    e.preventDefault();
    toggleTimelinePlay();
  } else if (e.key === "ArrowLeft" && !e.altKey && !e.ctrlKey && !e.metaKey) {
    if (e.shiftKey) setTimelineT(state.timelineT - 0.015);
    else stepMilestone(-1);
  } else if (e.key === "ArrowRight" && !e.altKey && !e.ctrlKey && !e.metaKey) {
    if (e.shiftKey) setTimelineT(state.timelineT + 0.015);
    else stepMilestone(1);
  } else if (e.key === "h" || e.key === "H") {
    setOverlaysHidden(!state.overlaysHidden);
  } else if (e.key === "c" || e.key === "C") {
    if (state.experienceMode === "interactive") setComparisonEnabled(!state.compareEnabled);
  } else if (e.key === "Escape") {
    const anyModalOpen = Array.from(document.querySelectorAll(".modal-backdrop")).some((m) => !m.hidden);
    if (anyModalOpen) closeAllModals();
    else if(state.toolsOpen)setToolsDrawerOpen(false);
    else if (!$("right-inspector").hidden) $("right-inspector").hidden=true;
    else if(state.activeGuide) endGuide();
    else if (state.selectedElement) closeElementInspector({ notifyEngine: true });
    else if (state.compareEnabled) setComparisonEnabled(false);

    else if (state.overlaysHidden) setOverlaysHidden(false);
    else if (state.historySession || state.experienceMode === "cinematic") exploreFreely();
    else openMuseum();
  }
});

// Research / Tools / Station Drawer Controls
bindClick("btn-open-register", () => openModal("modal-register"));
if ($("register-search-input")) $("register-search-input").oninput = () => renderEvidenceRegisterModal();
if ($("register-layer-filter")) $("register-layer-filter").onchange = () => renderEvidenceRegisterModal();
if ($("register-conf-filter")) $("register-conf-filter").onchange = () => renderEvidenceRegisterModal();

bindClick("btn-retry-assets", async () => {
  const btn = $("btn-retry-assets");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Retrying…";
  }
  await engine?.retryFailedHeroPacks?.();
  if (btn) {
    btn.disabled = false;
    btn.textContent = "Retry";
  }
});

document.querySelectorAll("#variant-mode-group button").forEach((b) => {
  b.onclick = () => applyVariantModeUI(b.dataset.variant);
});
document.querySelectorAll("[data-section-preset]").forEach((b) => {
  b.onclick = () => applySectionPresetUI(b.dataset.sectionPreset);
});
document.querySelectorAll("[data-walk-cmd]").forEach((btn) => {
  btn.onclick = () => {
    const cmd = btn.dataset.walkCmd;
    if (cmd === "fwd") engine?.stepWalkDirection?.(1, 0, 0, 0.55);
    else if (cmd === "back") engine?.stepWalkDirection?.(-1, 0, 0, 0.55);
    else if (cmd === "left") engine?.stepWalkDirection?.(0, -1, 0, 0.45);
    else if (cmd === "right") engine?.stepWalkDirection?.(0, 1, 0, 0.45);
    else if (cmd === "turn-l") engine?.stepWalkDirection?.(0, 0, Math.PI / 6, 0);
    else if (cmd === "turn-r") engine?.stepWalkDirection?.(0, 0, -Math.PI / 6, 0);
  };
});

bindClick("nav-research", () => openModal("modal-research"));
bindClick("btn-open-together", () => openModal("modal-together"));
bindClick("btn-open-kg", () => openModal("modal-kg"));
bindClick("btn-open-xai-side", () => openModal("modal-xai"));
bindClick("status-privacy-btn", () => openModal("consent-modal"));
bindClick("btn-top-xr", () => openModal("modal-xr"));
bindClick("ctrl-layers", () => openModal("modal-gpu-layers"));
bindClick("ctrl-voice", () => openModal("modal-voice"));

bindClick("btn-toggle-inspector", () => {
  const d = $("right-inspector");
  if (d) {
    const willOpen = d.hidden;
    if(willOpen) setToolsDrawerOpen(false);
    if (willOpen) closeElementInspector({ notifyEngine: false });
    d.hidden = !willOpen;
  }
});
bindClick("btn-close-inspector", () => {
  if ($("right-inspector")) $("right-inspector").hidden = true;
});

if ($("chk-show-pins")) {
  $("chk-show-pins").onchange = (e) => {
    const show = Boolean(e.target.checked);
    if ($("poi-labels-layer")) $("poi-labels-layer").hidden = !show;
    engine?.setPoiMarkersVisible?.(show);
  };
}
if ($("chk-ultra-pillars")) {
  $("chk-ultra-pillars").onchange = (e) => {
    const v = Boolean(e.target.checked);
    engine?.setUltraPillarDetail?.(v);
    savePrefs({ ultraPillarDetail: v });
  };
}
if ($("chk-shadows")) {
  $("chk-shadows").onchange = (e) => {
    const v = Boolean(e.target.checked);
    engine?.setShadowsEnabled?.(v);
    savePrefs({ shadowsEnabled: v });
  };
}
if ($("exposure-slider")) {
  $("exposure-slider").oninput = (e) => {
    const val = Number(e.target.value);
    if ($("exposure-val")) $("exposure-val").textContent = val.toFixed(2);
    engine?.setExposure?.(val);
    savePrefs({ exposure: val });
  };
}

if ($("lang-select")) {
  $("lang-select").onchange = async (e) => {
    state.lang = e.target.value === "hi" ? "hi" : "en";
    savePrefs({ lang: state.lang });
    applyLocalization();
    await apiPost("/api/profile", { userId: USER_ID, language: state.lang }).catch(() => {});
    await refreshRecommendations();
  };
}
document.querySelectorAll("[data-consent-lang]").forEach((b) => {
  b.onclick = () => {
    state.lang = b.dataset.consentLang === "hi" ? "hi" : "en";
    document.querySelectorAll("[data-consent-lang]").forEach((x) => x.classList.toggle("active", x === b));
    renderConsentDialog();
    applyLocalization();
  };
});

$("consent-modal").addEventListener("cancel",e=>{if(!state.consentDecided)e.preventDefault();});
bindClick("btn-consent-accept",()=>choosePrivacy(true));
bindClick("btn-consent-optout",()=>choosePrivacy(false,state.consented));
bindClick("btn-purge-data",()=>choosePrivacy(false,true));

bindClick("ctrl-orbit", async () => {
  setModeButtonsActive("ctrl-orbit");
  if ($("xr-active-pill")) $("xr-active-pill").hidden = true;
  if ($("touch-walk-pad")) $("touch-walk-pad").hidden = true;
  await engine?.setInteractionMode?.("orbit");
  syncMuseum();
});
bindClick("ctrl-walk", async () => {
  setModeButtonsActive("ctrl-walk");
  if(state.historySession)exploreFreely();
  pauseTimeline();
  if(state.timelineT<.34)setTimelineT(.475);
  await engine?.setInteractionMode?.("walk");
  syncMuseum();
  const pill = $("xr-active-pill");
  if (pill) {
    pill.hidden = false;
    pill.textContent =
      window.innerWidth <= 640
        ? "Walk Mode · Drag to Look · Use Pad or Tap Floor"
        : "Walk Mode · WASD Move · Shift+Click Floor to Teleport · Q/E 30° Turn";
  }
  if ($("touch-walk-pad")) {
    $("touch-walk-pad").hidden = !(window.innerWidth <= 900 || "ontouchstart" in window);
  }
});
bindClick("ctrl-plan", () => {
  document.querySelectorAll("[data-target-view]").forEach((b) => b.classList.remove("active"));
  $("ctrl-plan")?.classList.add("active");
  setModeButtonsActive("ctrl-orbit");
  engine?.flyToPlanView?.();
});
bindClick("ctrl-xray", () => {
  const next = !engine?.xrayEnabled;
  $("ctrl-xray")?.classList.toggle("active", next);
  queueTelemetry("xray_toggle", next ? 1 : 0);
  engine?.setXrayAndSection?.({ xray: next });
});
bindClick("ctrl-whatif",()=>compareCondition(state.activePoiId));
bindClick("ctrl-reset", () => {
  setModeButtonsActive("ctrl-orbit");
  if ($("xr-active-pill")) $("xr-active-pill").hidden = true;
  engine?.resetHeroOverview?.();
  syncMuseum();
});

document.querySelectorAll("[data-target-view]").forEach((btn) => {
  btn.onclick = () => activateTargetView(btn.dataset.targetView);
});
bindClick("ctrl-backdrop", () => {
  const next = engine?.backdropMode === "daylight" ? "studio" : "daylight";
  engine?.setBackdropMode?.(next);
  savePrefs({ backdropMode: next });
  $("ctrl-backdrop")?.classList.toggle("active", next === "daylight");
  if ($("ctrl-backdrop")) $("ctrl-backdrop").textContent = next === "daylight" ? "Valley Sky" : "Studio";
});

document.querySelectorAll(".u-tab").forEach((b) => {
  b.onclick = () => {
    state.inspectorTab = b.dataset.itab;
    const depthNum = state.inspectorTab === "overview" ? 2 : state.inspectorTab === "deeper" ? 4 : 3;
    queueTelemetry("lod_depth_access", depthNum, { poiId: state.activePoiId });
    renderInspector();
    flushTelemetryAndRefreshXai();
  };
});
bindClick("btn-stream-lod0-chip",()=>{
  const poi=getPoi(state.activePoiId);
  activateTargetView(["doc_img109","porch_pillars","doc_east_railings","porch_pillars","hall_pillars","south_balconies","shikhara_tower","sanctum_jina","target5"][state.bootstrap.pois.indexOf(poi)]);
  if(state.activePoiId!==poi.id) selectPoi(poi.id,{fly:false});
  $("right-inspector").hidden=true;
  queueTelemetry("micro_inspect",1,{poiId:poi.id});
});
bindClick("btn-expand-media", () => openModal("modal-research"));
bindClick("btn-listen-story", () => playStoryNarration());
bindClick("btn-stop-voice-dock", () => {
  audioXr.stopSpeech();
  $("live-voice-dock").hidden = true;
});
bindClick("btn-open-voice-modal", () => openModal("modal-voice"));
bindClick("btn-goto-next-rec", () => {
  if (state.nextPoiId) selectPoi(state.nextPoiId, { fly: true });
});
bindClick("btn-why-rec", () => openModal("modal-xai"));

bindClick("btn-start-guided-tour",guideMenu);

bindClick("btn-xai-shap", async () => {
  state.xaiMethod = "SHAP";
  await apiPost("/api/profile", { userId: USER_ID, xai_method: "SHAP" });
  await refreshRecommendations();
});
bindClick("btn-xai-lime", async () => {
  state.xaiMethod = "LIME";
  await apiPost("/api/profile", { userId: USER_ID, xai_method: "LIME" });
  await refreshRecommendations();
});
bindClick("btn-xai-webgpu", async () => {
  const poi = getPoi(state.explainedPoiId);
  const uVec = (state.xaiBundle?.user_features || []).map((f) => f.value);
  while (uVec.length < 8) uVec.push(0.5);
  const res = await gpuCompute.runGpuXaiBatch(uVec, poi.feature_weights, {
    hasWhatIf: Boolean(poi.what_if),
    hasHero: Boolean(poi.hero_pack_id),
    isRockCut: poi.id === "nw-rock-cut-junction",
  });
  const banner = $("xai-gpu-bench-banner");
  banner.hidden = false;
  banner.textContent = `${res.backend}: ${res.evaluations.toLocaleString()} parallel XAI evaluations in ${res.elapsedMs} ms`;
});

async function rateXai(helpful) {
  if (!state.consented || !state.xaiBundle?.personalized) return;
  const rec = state.xaiBundle?.recommendations.find((r) => r.poi_id === state.explainedPoiId);
  if (!rec) return;
  const topFeatures = (rec.xai.features || []).slice(0, 2).map((f) => f.key);
  const res = await apiPost("/api/xai/feedback", {
    userId: USER_ID,
    poiId: rec.poi_id,
    method: state.xaiMethod,
    helpful,
    topFeatures,
  });
  $("xai-feedback-msg").textContent = state.lang === "hi" ? res.message_hi : res.message_en;
  await refreshRecommendations();
}
bindClick("btn-fb-helpful", () => rateXai(true));
bindClick("btn-fb-unhelpful", () => rateXai(false));

document.querySelectorAll("#persona-choice-group button").forEach((b) => {
  b.onclick = () => {
    state.personaOverride = b.dataset.persona;
    document.querySelectorAll("#persona-choice-group button").forEach((x) => x.classList.toggle("active", x === b));
    refreshVoiceModalPreview();
  };
});
bindClick("btn-modal-play-voice", () => playStoryNarration());
bindClick("btn-modal-stop-voice", () => {
  audioXr.stopSpeech();
  $("live-voice-dock").hidden = true;
});

document.querySelectorAll("[data-launch-xr]").forEach((btn) => {
  btn.onclick = async () => {
    const mode = btn.dataset.launchXr;
    closeAllModals();
    if(mode==="vr"){
      pauseTimeline();
      if(state.timelineT<.34)setTimelineT(.475);
      if(state.compareEnabled)setComparisonEnabled(false);
    }
    const res = await engine.setInteractionMode(mode);
    const pill = $("xr-active-pill");
    if (mode === "orbit") {
      pill.hidden = true;
      return;
    }
    pill.hidden = false;
    if (mode === "vr") {
      pill.textContent = res.nativeXr
        ? "VR Active · Right Stick: Walk · Left Stick: ±30° Turn · Trigger: Teleport · A: View · X: Menu · B: Reset"
        : "1. VR Sanctuary Mode · Drag to Look · WASD Smooth Walk · Shift+Click Floor Teleport · Q/E 30° Turn";
    } else if (mode === "mr") {
      pill.innerHTML = `3. Mixed Reality 1:14 Tabletop Model · <button id="inline-pinch-why" style="background:var(--accent);color:#fff;border:none;border-radius:4px;padding:2px 8px;cursor:pointer;margin-left:6px">Pinch: Why This?</button>`;
      $("inline-pinch-why").onclick = () => openModal("modal-xai");
    }
  };
});

bindClick("btn-vr-reset-pos", () => {
  const vp = engine?.resetVrPosition?.();
  closeAllModals();
  const pill = $("xr-active-pill");
  if (pill && vp) {
    pill.hidden = false;
    pill.textContent = `VR Position Reset · ${vp.label_en || "East Forecourt"} (${vp.x.toFixed(1)}, ${vp.y.toFixed(2)}, ${vp.z.toFixed(1)})`;
  }
});
bindClick("btn-vr-cycle-view", () => {
  const vp = engine?.cycleVrViewpoint?.();
  closeAllModals();
  const pill = $("xr-active-pill");
  if (pill && vp) {
    pill.hidden = false;
    pill.textContent = `VR Viewpoint · ${vp.label_en || vp.id} (${vp.x.toFixed(1)}, ${vp.y.toFixed(2)}, ${vp.z.toFixed(1)})`;
  }
});

bindClick("btn-refresh-gpu", () => refreshNvidiaGpuStatus());
bindClick("btn-run-optix-render", async (ev) => {
  const btn = ev.target;
  btn.disabled = true;
  $("optix-job-status").textContent = `Dispatching OptiX job for ${state.activePoiId}…`;
  try {
    const res = await apiPost("/api/gpu/optix-render", { preset: state.activePoiId, samples: 24 });
    if (res.ok && res.imageUrl) {
      const poi = getPoi(state.activePoiId);
      if (poi) poi.diagram = res.imageUrl;
      $("inspector-plate-img").src = res.imageUrl;
      $("inspector-plate-caption").textContent = "RTX 3050 OPTIX RAY-TRACED PLATE";
      $("optix-job-status").textContent = `✓ Rendered in ${res.meta?.render_seconds || "?"}s`;
    }
  } catch (e) {
    $("optix-job-status").textContent = `GPU job notice: ${e.message}`;
  } finally {
    btn.disabled = false;
    refreshNvidiaGpuStatus();
  }
});

if ($("clock-mode-select")) {
  $("clock-mode-select").onchange = (e) => {
    engine._timelineDrivesSolar = false;
    engine.clockMode = e.target.value;
    savePrefs({clockMode:engine.clockMode});
    $("btn-sun-cycle").textContent=tr("Play","चलाएँ");
    engine.sunCyclePlaying = false;
    const { hour } = engine.updateClockAndSky();
    $("solar-time-label").textContent = `${String(Math.floor(hour)).padStart(2, "0")}:${String(Math.floor((hour % 1) * 60)).padStart(2, "0")}`;
    $("solar-hour-slider").value = hour.toFixed(1);
  };
}
if ($("solar-hour-slider")) {
  $("solar-hour-slider").oninput = (e) => {
    if ($("clock-mode-select")) $("clock-mode-select").value = "manual";
    engine._timelineDrivesSolar = false;
    engine.clockMode = "manual";
    engine.solarHour = Number(e.target.value);
    engine.sunCyclePlaying=false; $("btn-sun-cycle").textContent=tr("Play","चलाएँ");
    savePrefs({solarHour:engine.solarHour,clockMode:"manual"});
    const { hour } = engine.updateClockAndSky();
    $("solar-time-label").textContent = `${String(Math.floor(hour)).padStart(2, "0")}:${String(Math.floor((hour % 1) * 60)).padStart(2, "0")}`;
  };
}
bindClick("btn-sun-cycle", () => {
  engine._timelineDrivesSolar = false;
  engine.sunCyclePlaying = !engine.sunCyclePlaying;
  $("btn-sun-cycle").textContent = engine.sunCyclePlaying ? "Pause" : "Play";
});

document.querySelectorAll("#weather-choice-group button").forEach((b) => {
  b.onclick = () => {
    const w = b.dataset.weather;
    document.querySelectorAll("#weather-choice-group button").forEach((x) => x.classList.toggle("active", x === b));
    engine?.setWeather?.(w);
    savePrefs({ weather: w });
    if (state.audioAmbience) audioXr.setWeatherAudio(w);
  };
});

if ($("chk-section-cut")) {
  $("chk-section-cut").onchange = (e) => {
    engine.setXrayAndSection({ sectionEnabled: e.target.checked, sectionY: Number($("section-y-slider").value) });
  };
}
if ($("section-y-slider")) {
  $("section-y-slider").oninput = (e) => engine.setXrayAndSection({ sectionY: Number(e.target.value) });
}
if ($("chk-instanced-lod0")) $("chk-instanced-lod0").onchange = (e) => engine.setInstancedLod0Visible(e.target.checked);
if ($("chk-caliper")) {
  $("chk-caliper").onchange = (e) => {
    engine.setCaliperMode(e.target.checked);
    if (!e.target.checked && $("xr-active-pill")) $("xr-active-pill").hidden = true;
  };
}
if ($("raking-slider")) {
  $("raking-slider").oninput = (e) => {
    const deg = Number(e.target.value);
    $("raking-val").textContent = deg === 0 ? "Off" : `${deg}°`;
    const poi = getPoi(state.activePoiId);
    engine.setRakingLight(deg > 0, deg, poi?.target || [10, 3, 0]);
  };
}
if ($("scan-file-input")) {
  $("scan-file-input").onchange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const info = await engine.importUserScanFile(file);
      await apiPost("/api/scans/register", info);
      $("uploaded-scans-log").textContent = `✓ Overlaid ${info.filename} (${info.count.toLocaleString()} elements)!`;
    } catch (err) {
      $("uploaded-scans-log").textContent = `Error: ${err.message}`;
    }
  };
}

if ($("compare-split-slider")) {
  $("compare-split-slider").oninput = (e) => {
    const pct = Number(e.target.value);
    $("compare-overlay-clip").style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
  };
}
if ($("research-search-form")) {
  $("research-search-form").onsubmit = (e) => {
    e.preventDefault();
    runConnectedSearch($("research-search-input").value);
  };
}
if ($("kg-canvas")) {
  $("kg-canvas").onclick = (e) => {
    const rect = $("kg-canvas").getBoundingClientRect();
    const sx = (e.clientX - rect.left) * ($("kg-canvas").width / rect.width);
    const sy = (e.clientY - rect.top) * ($("kg-canvas").height / rect.height);
    for (const item of state.kgNodeLayout) {
      if (Math.hypot(sx - item.x, sy - item.y) <= item.r + 5) {
        const edges = state.bootstrap.knowledge_graph.edges.filter(
          (ed) => ed.source === item.node.id || ed.target === item.node.id
        );
        $("kg-node-detail").innerHTML = `<strong>${item.node.label_en}</strong> (${item.node.type}) · Connected triples: ${edges
          .map((ed) => `${ed.source} —[${ed.relation}]→ ${ed.target}`)
          .join(" · ")}`;
        if (item.node.type === "POI_Architecture") {
          selectPoi(item.node.id, { fly: true });
          drawKnowledgeGraph();
        }
        break;
      }
    }
  };
}
bindClick("room-toggle",()=>{
  if(state.roomJoined) return leaveRoom();
  state.roomJoined=true;
  $("ws-status-pill").textContent=tr("Connecting…","जुड़ रहे हैं…");
  connectWebSocket();
});
bindClick("btn-sync-room", () => {
  if (!state.ws || state.ws.readyState !== WebSocket.OPEN) return;
  state.ws.send(JSON.stringify({ type:"sync_world", poiId:state.activePoiId, solarHour:engine.solarHour,t:state.timelineT,weather:document.querySelector("#weather-choice-group .active")?.dataset.weather }));
});
if ($("annotation-form")) {
  $("annotation-form").onsubmit = (e) => {
    e.preventDefault();
    const txt = $("annotation-input").value.trim();
    if (!txt || !state.ws || state.ws.readyState !== WebSocket.OPEN) return;
    const target = engine.orbit.target.toArray().map((n) => Number(n.toFixed(3)));
    state.ws.send(JSON.stringify({ type: "annotation", position: target, text: txt }));
    $("annotation-input").value = "";
  };
}

/* ==========================================================================
   UNIFIED PUBLIC AUTOMATION & QA API (window.__maladeviApp)
   ========================================================================== */
window.__maladeviApp = {
  getState: () => {
    const ms = getMilestones();
    const activeMs = ms[state.activeMilestoneIdx] || null;
    return {
      version: "v17c",
      experienceMode: state.experienceMode,
      timelineT: Number(state.timelineT.toFixed(4)),
      activeMilestoneIdx: state.activeMilestoneIdx,
      activeMilestoneId: activeMs?.id || null,
      activeMilestoneProvenance: activeMs?.provenance || null,
      activeEpochIdx: state.activeMilestoneIdx,
      activeEpochId: activeMs?.id || null,
      activeStageId: activeMs?.stageId || engine?._activeStageId || null,
      timelinePlaying: state.timelinePlaying,
      timelineSpeed: state.timelineSpeed,
      timelineDirection: state.timelineDirection,
      layers: { ...state.layers },
      graphicsQuality: state.graphicsQuality,
      cinematic: {
        playing: state.cinematicPlaying,
        chapterIdx: state.activeChapterIdx,
        chapterCount: (state.cinematicChapters || []).length,
        manualOverride: state.cinematicManualOverride,
        controlsHidden: document.body.classList.contains("cinematic-controls-hidden"),
        engineState: engine?.getCinematicState?.() || null,
      },
      compare: {
        enabled: state.compareEnabled,
        leftT: state.timelineT,
        rightT: state.compareRightT,
        splitRatio: state.compareSplitRatio,
      },
      selectedElement: state.selectedElement,
      overlaysHidden: state.overlaysHidden,
      toolsOpen: state.toolsOpen,
      contextOpen: state.contextOpen,
      audio: { ambience: state.audioAmbience, narration: state.audioNarration },
      lang: state.lang,
      consented: state.consented,
      activePoiId: state.activePoiId,
      interactionMode: engine?.interactionMode,
      failedHeroes: engine?.getFailedHeroes?.() || [],
      evidenceRegisterCount: (state.evidenceRegister || []).length,
      lodSummary: engine?.getLodSummary?.(),
      timeline: engine?.getTimelineState?.() || engine?.getTimelineSnapshot?.() || null,
      proximity: engine?.getProximityState?.() || null,
      camPos: engine?.camera?.position?.toArray?.() || null,
      camTarget: engine?.orbit?.target?.toArray?.() || null,
      inTransition: Boolean(engine?.camTransition),
      fps: engine?.metrics?.fps || 0,
      milestones: ms.map((m) => ({ idx: m.idx, id: m.id, t: m.t, provenance: m.provenance, stageId: m.stageId })),
      stage4: getStage4State(),
      xr: engine?.getXrState?.() || null,
    };
  },

  // Meta Quest 2 & 3 WebXR API
  getXrState: () => engine?.getXrState?.() || null,
  getQuestProfile: () => engine?.questProfile || null,
  resetVrPosition: () => engine?.resetVrPosition?.() || null,
  cycleVrViewpoint: (idx) => engine?.cycleVrViewpoint?.(idx) || null,
  teleportVrTo: (x, z) => engine?.teleportVrTo?.(x, z) || false,

  // Stage 4 150s HD Historical Evolution Film API
  openStage4Film,
  closeStage4Film,
  toggleStage4Play,
  restartStage4Film,
  seekStage4Phase,
  setStage4Sync3d,
  getStage4State,

  // Continuous Timeline API
  setTimelineT,
  getTimelineT: () => state.timelineT,
  jumpToMilestone,
  stepMilestone,
  playTimeline,
  pauseTimeline,
  toggleTimelinePlay,
  restartTimeline,
  setTimelineSpeed,
  setTimelineDirection,
  waitForTimelineReady: () => engine?.waitForTimelineReady?.() || Promise.resolve(true),

  // Two-Mode Experience & Cinematic API
  setExperienceMode,
  cinematicPlay,
  cinematicPause,
  cinematicTogglePlay,
  cinematicRestart,
  cinematicJumpToChapter,
  cinematicSetManualOverride,

  // Split Comparison API
  setComparisonState: (cfg = {}) => setComparisonEnabled(cfg.enabled !== false, cfg),
  getComparisonState: () => ({
    enabled: state.compareEnabled,
    leftT: state.timelineT,
    rightT: state.compareRightT,
    splitRatio: state.compareSplitRatio,
  }),

  // Layers, Quality, Inspection, Overlays & Audio
  setLayerVisibility,
  getLayerVisibility: () => ({ ...state.layers }),
  setGraphicsQuality,
  getGraphicsQuality: () => state.graphicsQuality,
  selectElementById: (id, opts) => {
    const res = engine?.selectElementById?.(id, opts);
    if (res && typeof res === "object") openElementInspector(res);
    return res;
  },
  clearElementSelection: () => closeElementInspector({ notifyEngine: true }),
  getInspectableElements: () => engine?.getInspectableElements?.() || [],
  setToolsDrawerOpen,
  setContextDrawerOpen,
  setOverlaysHidden,
  setAudioAmbience,
  setAudioNarration,

  // Legacy v13 Compatibility Helpers
  enterTimelineMode: enterHistory,
  exitTimelineMode: exploreFreely,
  selectTimelineEpoch: (idxOrKey, opts) => jumpToMilestone(idxOrKey, opts),
  selectTimelineStage: (stageIdOrKey, opts) => jumpToMilestone(stageIdOrKey, opts),
  waitForStageLoaded: (stageId) => engine?.waitForStageLoaded?.(stageId) || engine?.waitForTimelineReady?.() || Promise.resolve(null),
  getTimelineState: () => engine?.getTimelineState?.() || engine?.getTimelineSnapshot?.() || null,
  getProximityState: () => engine?.getProximityState?.() || null,

  setLang: (lang) => {
    state.lang = lang === "hi" ? "hi" : "en";
    applyLocalization();
  },
  setCameraPose: (pos, tgt, fov = 42) => {
    if (!engine) return null;
    engine.camTransition = null;
    engine.camera.position.set(pos[0], pos[1], pos[2]);
    engine.orbit.target.set(tgt[0], tgt[1], tgt[2]);
    if (engine.camera.fov !== fov) {
      engine.camera.fov = fov;
      engine.camera.updateProjectionMatrix();
    }
    engine.orbit.update();
    engine._governProximityHeroPacks?.();
    engine._updateVisibleInstances?.();
    engine.markDirty?.({ motion: true });
    refreshPerfReadout();
    return engine.getProximityState?.() || null;
  },
  openModal,
  closeAllModals,
  selectPoi,
  activateTargetView,
  setVariantMode: (m, opts) => applyVariantModeUI(m, opts),
  setSectionPreset: (p) => applySectionPresetUI(p),
  retryFailedHeroPacks: () => engine?.retryFailedHeroPacks?.(),
  stepWalk: (fwd, str, yaw, dist) => engine?.stepWalkDirection?.(fwd, str, yaw, dist),
};

$("loading-retry")?.addEventListener("click", () => window.location.reload());
// Reparent existing controls so the dock and visitor menu share all bindings.
$("hall-walk").onclick=async()=>{
  setToolsDrawerOpen(false);
  if(state.historySession)exploreFreely();
  pauseTimeline();
  if(state.timelineT<.34)setTimelineT(.475);
  await engine.setInteractionMode("walk");
  engine.xrController.cycleVrViewpoint(2);
  syncMuseum();
  setModeButtonsActive("ctrl-walk");
  $("touch-walk-pad").hidden=!(window.innerWidth<=900 || "ontouchstart" in window);
};
const visit=$("visit-controls");
visit.append($("top-bar"),$("free-controls"));
$("visit-button").onclick=()=>{
  setToolsDrawerOpen(true);
  $("tools-drawer").querySelector(".panel-scroll").scrollTop=0;
  $("btn-close-tools").focus({preventScroll:true});
};
$("tools-drawer").addEventListener("click",e=>{
  if(e.target.closest(".mode-tab,.view-btn,#btn-brand-home,#free-walk,#btn-toggle-compare,#ctrl-reset,#btn-fullscreen,#btn-toggle-overlays,#ctrl-walk,#ctrl-orbit,#view-complete,#view-now"))setToolsDrawerOpen(false);
});
$("free-views").addEventListener("change",()=>setToolsDrawerOpen(false));
$("xr-canvas").addEventListener("pointerdown",()=>{if(state.toolsOpen)setToolsDrawerOpen(false);},true);
for(const [id,mode] of [["view-now","evidence"],["view-complete","restored"]]){
  $(id).onclick=()=>{
    pauseTimeline();
    if(state.compareEnabled)setComparisonEnabled(false);
    applyVariantModeUI(mode,{animate:false});
  };
}
$("admin-access").onsubmit=async e=>{
  e.preventDefault();
  const input=e.target.querySelector("input");
  adminKey=input.value;input.value="";
  try{await apiGet("/api/admin");}
  catch{adminKey="";input.placeholder="Access denied";return;}
  e.target.hidden=true;
  document.body.classList.add("operator");
  await gpuCompute.init(engine.renderer).catch(()=>{});
  refreshNvidiaGpuStatus();
};
const coverPrefs=loadSavedPrefs();
state.layers.vegetation=coverPrefs.vegetation!==false;
if([.25,.5,1].includes(coverPrefs.vegetationScale))state.layers.vegetationScale=coverPrefs.vegetationScale;
syncCover();
for(const b of document.querySelectorAll("#plant-levels button")){
  b.onclick=()=>{
    const level=Number(b.dataset.cover);
    setLayerVisibility(level?{vegetation:true,vegetationScale:level/100}:{vegetation:false});
  };
}
init().catch((err) => {
  console.error("Init error:", err);
  if ($("loading-stage-text")) $("loading-stage-text").textContent = `Startup Error: ${err.message}`;
  if ($("loading-overlay") && !$("loading-overlay").hidden) {
    if ($("loading-artwork")) $("loading-artwork").hidden = true;
    if ($("loading-retry")) $("loading-retry").hidden = false;
  }
});
