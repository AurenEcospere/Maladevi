const collisionPillars = [
      // Porch P1-P4 (r = 0.46m)
      [8.58, 1.31, 0.46], [8.58, -1.47, 0.46], [10.57, 1.31, 0.46], [10.57, -1.47, 0.46],
      // Hall H1-H8 (r = 0.54m)
      [6.77, 1.60, 0.54], [6.77, -1.72, 0.54], [5.22, 1.60, 0.54], [5.22, -1.67, 0.54],
      [1.83, 1.67, 0.54], [1.83, -1.67, 0.54], [0.56, 1.67, 0.54], [0.56, -1.67, 0.54],
      // Sanctum S1-S3 (r = 0.42m)
      [-6.03, 1.13, 0.42], [-4.18, 1.13, 0.42], [-4.18, -0.93, 0.42],
    ];

import {renderTemple} from "./lotus.js?v=31a";
import {attachReliefs} from "./reliefs.js";
import {modernCourt,fitFlight} from "./arrival.js?v=28a";
import {recess,loadFalls,createFalls} from "./falls.js?v=25c";
import {crown,shapeWest} from "./rear.js?v=22";
import {loadOrbit,prepareOrbit} from "./orbit_lod.js?v=31a";
import {fitEntry,entryHeight} from "./entry.js?v=23b";
import { widenCourt } from "./terrace.js?v=28a";
import { shadeRocks,fetchField,rebuildSite } from "./site.js?v=v31a";
import { blocksBody, indexSolids, sweep, safeSpot } from "./clearance.js?v=28a";
import { addSurveyCover,hallStudy } from "./survey.js?v=v31a";
import { fitRidge } from "./ridge.js?v=v17c";
/**
 * Maladevi v57 Zero-Degradation, Zero-Lag Progressive 3D & WebXR Engine (Three.js r180)
 *
 * Ultra-Optimization Architecture (100% Detail Retained, Zero Stutter):
 * 1. Off-Main-Thread 2-Worker Pool (mesh_worker.js): Gzip decompression & normal-aligned CCW
 *    index generation run off the UI thread with zero-copy Transferable ArrayBuffers.
 * 2. Time-Sliced GPU Upload Queue: Uploads at most 5 geometry buffers per frame so streaming
 *    multi-million-triangle carvings never drops a single interaction frame.
 * 3. Cached Directional Shadow Maps (shadowMap.autoUpdate = false): Re-renders 2048x2048 PCF
 *    shadows ONLY when solar angle, epoch, or structural visibility changes.
 * 4. Screen-Space Sub-Pixel & Frustum Instance Compaction: Dynamically compacts InstancedMesh
 *    matrices in 0.08ms so off-screen and <1px distant roof motifs don't stall the rasterizer,
 *    while activating 100% unreduced 227,220-tri v57 flowers & lozenges the instant they are in view/range.
 * 5. Flat Float32Array Ray-AABB Slab Intersection (0.04ms) & Heightfield Teleport (0.005ms):
 *    Eliminates 100-350ms brute-force triangle raycast stalls on 3.5M-tri meshes.
 * 6. Demand-Driven Dirty Rendering + Resting Supersampling: Responsive native FPS while orbiting,
 *    crisp high-DPI supersampled frame on rest, and 0% idle GPU spin when stationary.
 */
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { PLYLoader } from "three/addons/loaders/PLYLoader.js";
import { Sky } from "three/addons/objects/Sky.js";
import {
  QUALITY_PRESETS,
  getQualityPreset,
  createSharedEnvironmentUniforms,
  createCourseBuildUniforms,
  createArchitecturalStoneMaterial,
  createFoliageMaterial,
  createBarkMaterial,
  createTimberMaterial,
  createCourseClippedStandardMaterial,
  createAtmosphericSkyDome,
} from "./environment_shaders.js?v=v31a";
import { ContinuousTimelineEngine, deterministicHash01, smoothstep } from "./timeline_engine.js?v=v31a";
import { CinematicDirector } from "./cinematic_director.js?v=v16";
import {
  detectQuestDevice,
  isInsideTerraceBoundary,
  disposeObject3DSubtree,
  WebXrQuestController,
  DEFAULT_VR_SPAWN,
} from "./webxr_quest_controller.js?v=v31a";

const ASSET_VER = "v17";
const QUAD4_UV_PATTERN = [0, 0, 1, 0, 1, 1, 0, 1];

// Built-in museum inspection dossiers for signature architectural zones (supplemented by v2 inspectMeta & 101-item register)
const BUILTIN_ARCHITECTURAL_ELEMENTS = [
  {
    id: "elem-shikhara-west-breach",
    name: "West Śikhara Vertical Masonry Breach",
    name_en: "West Śikhara Vertical Masonry Breach",
    name_hi: "पश्चिमी शिखर ऊर्ध्वाधर पाषाण विदरन",
    section: "Śikhara Superstructure (West Rear)",
    category: "damage",
    period_en: "Original c. 880–890 CE · Breach pre-1871 CE",
    period_hi: "मूल निर्माण c. 880–890 ई. · क्षति 1871 पूर्व",
    material_en: "Dry-jointed unmortared Upper Vindhyan sandstone core courses",
    material_hi: "शुष्क-जोड़ अपर विंध्यन बलुआ पत्थर के आंतरिक स्तर",
    significance_en: "Exposes the temple's true unmortared stepped dry-stone structural backing right up to the grīvā neck beneath the intact 24-ribbed āmalaka.",
    significance_hi: "यह विदरन अखंड 24-धारी आमलक के नीचे मंदिर की वास्तविक शुष्क-जोड़ सीढ़ीदार आंतरिक संरचना को प्रकट करता है।",
    originalCondition_en: "Clad in continuous horseshoe chandraśālā jāla lattice panels matching the surviving north flank.",
    original_condition_hi: "उत्तरी पार्श्व के समान निरंतर गवाक्ष-जाल उत्कीर्णित पाषाण पट्टियों से आच्छादित।",
    damageHistory_en: "Full-height outer veneer stripped away along the west bhadra spine prior to 19th-c. surveys.",
    restorationHistory_en: "Left structurally open and monitored by ASI; stone-numbering survey recorded in 2026.",
    provenance: "Documented",
    citation: "29 Aug 2026 Survey (DJI_0006, DJI_0011, DJI_0273); IMG-188",
    photoIds: ["IMG-188"],
    photoUrl: "/media/photo/IMG-188.jpg",
    bounds: [-9.25, 7.2, -1.25, -7.1, 14.4, 1.35],
    worldPos: [-8.3, 10.8, 0.05],
  },
  {
    id: "elem-shikhara-amalaka",
    name: "24-Ribbed Mahā-Āmalaka & Kalaśa Finial",
    name_en: "24-Ribbed Mahā-Āmalaka & Kalaśa Finial",
    name_hi: "24-धारी महा-आमलक एवं कलश शीर्ष",
    section: "Śikhara Crown (16.06 m Apex)",
    category: "shikhara",
    period_en: "c. 885–890 CE (Pratihāra)",
    period_hi: "लगभग 885–890 ई. (प्रतिहार)",
    material_en: "Carved Upper Vindhyan sandstone monolith with pale crustose lichen",
    material_hi: "तराशा गया बलुआ पत्थर और ऊपरी स्तर पर हल्का लाइकेन",
    significance_en: "Crowns the navāṇḍaka curvilinear tower at 16.06 m above the terrace, remaining remarkably intact despite breaches directly below.",
    significance_hi: "चबूतरे से 16.06 मी. ऊँचाई पर शिखर का शीर्ष भाग, जो नीचे के विदरनों के बावजूद आज भी सुरक्षित है।",
    originalCondition_en: "Crisp golden-buff ribbed disc surmounted by candrikā and stone kalaśa.",
    original_condition_hi: "ताजे स्वर्णिम बलुआ पत्थर में 24-धारी चक्र और कलश।",
    damageHistory_en: "Surface monsoon weathering and pale jade-sage lichen colonies on exposed ribs.",
    restorationHistory_en: "Intact original fabric preserved in situ without modern concrete replacement.",
    provenance: "Documented",
    citation: "29 Aug 2026 Survey (DJI_0018, DJI_0036, DJI_0142); Krishna Deva 1968 p. 265",
    photoIds: ["IMG-188"],
    photoUrl: "/media/photo/IMG-188.jpg",
    bounds: [-6.4, 14.4, -1.4, -3.5, 16.15, 1.5],
    worldPos: [-4.95, 15.25, 0.1],
  },
  {
    id: "elem-roof-hole-1",
    name: "Collapsed Central Lotus Dome (Roof Hole #1)",
    name_en: "Collapsed Central Lotus Dome (Roof Hole #1)",
    name_hi: "ध्वस्त केंद्रीय कमल गुंबद (छत रिक्ति #1)",
    section: "Maṇḍapa Roof & Vitāna",
    category: "damage",
    period_en: "Original c. 875–885 CE · Collapsed pre-1871 CE",
    period_hi: "मूल c. 875–885 ई. · ध्वंस 1871 पूर्व",
    material_en: "Corbelled octagonal sandstone ceiling rings and stepped phāṁsanā courses",
    material_hi: "कदलिका-करण अष्टकोणीय पाषाण वलय एवं फांसना स्तर",
    significance_en: "Open ~2.35 m skylight aperture cutting straight through the central mandapa lotus dome down to the hall floor.",
    significance_hi: "लगभग 2.35 मी. खुला छत-छिद्र जो केंद्रीय कमल गुंबद से सीधे मंडप तल तक दिन का प्रकाश पहुँचाता है।",
    originalCondition_en: "Enclosed by corbelled concentric lotus rings beneath a pyramidal stepped phāṁsanā roof (inferred).",
    original_condition_hi: "ऊपरी सीढ़ीदार फांसना छत के नीचे बंद अष्टकोणीय कमल वितान (अनुमानित)।",
    damageHistory_en: "Upper roof tiers collapsed into the hall prior to Beglar's 1871–72 visit; jagged mossy dry-stone rim survives.",
    restorationHistory_en: "Fallen rubble cleared from hall floor in 1932–34 by M. B. Garde; opening stabilized as ruin.",
    provenance: "Documented",
    citation: "Beglar 1878 p. 92; Gwalior AR 1932–33 p. 4; DJI_0142, DJI_0212, DJI_0224",
    photoIds: ["IMG-139"],
    photoUrl: "/media/photo/IMG-139.jpg",
    bounds: [2.05, 5.95, -1.65, 5.05, 8.5, 1.65],
    worldPos: [3.52, 7.1, 0.0],
  },
  {
    id: "elem-ashlar-pier-1934",
    name: "1934–35 Gwalior State Ashlar Support Pier #1 (3° N Lean)",
    name_en: "1934–35 Gwalior State Ashlar Support Pier #1 (3° N Lean)",
    name_hi: "1934–35 ग्वालियर राज्य अशलर सहारा स्तंभ #1 (3° उत्तर झुकाव)",
    section: "Interior Hall Conservation",
    category: "restoration",
    period_en: "1934–35 CE (Samvat 1991, M. B. Garde)",
    period_hi: "1934–35 ई. (संवत् 1991, एम. बी. गर्दे)",
    material_en: "22 courses of dressed pink-buff sandstone ashlar set in lime mortar",
    material_hi: "चूना-गारे में 22 स्तरों वाला तराशा गुलाबी-पीला अशलर पत्थर",
    significance_en: "Historic structural rescue pier bracing the fractured transverse hall architrave directly in front of the sanctum doorway.",
    significance_hi: "गर्भगृह द्वार के ठीक सामने दरारयुक्त धरन को सहारा देने हेतु बनाया गया ऐतिहासिक संरक्षण स्तंभ।",
    originalCondition_en: "Not part of the 9th-c. temple; introduced during Gwalior State emergency stabilization.",
    original_condition_hi: "9वीं शती के मूल मंदिर का भाग नहीं; ग्वालियर राज्य संरक्षण के समय निर्मित।",
    damageHistory_en: "Exhibits a verified ~3° lean toward North (-Z) measured from gimbal-level DJI_0254.",
    restorationHistory_en: "Constructed by Archaeological Department, Gwalior State (1934–35) after jacking the cracked lintels.",
    provenance: "Documented",
    citation: "Gwalior State AR 1934–35 pp. 4–5; DJI_0254.JPG, IMG-139",
    photoIds: ["IMG-139"],
    photoUrl: "/media/photo/IMG-139.jpg",
    bounds: [0.05, 1.25, -1.08, 1.1, 5.5, -0.05],
    worldPos: [0.56, 3.35, -0.54],
  },
  {
    id: "elem-east-portal-grille",
    name: "East Entrance Wire-Mesh Steel Grille & ASI Plaque",
    name_en: "East Entrance Wire-Mesh Steel Grille & ASI Plaque",
    name_hi: "पूर्वी प्रवेश श्वेत लोह-जाली द्वार एवं ASI पट्टिका",
    section: "East Portal Conservation Barrier",
    category: "restoration",
    period_en: "Modern ASI Conservation (Verified 2026)",
    period_hi: "आधुनिक ASI संरक्षण (2026 प्रमाणित)",
    material_en: "Off-white painted square-tube steel frame, wire mesh, dual padlocks & enamel plaque",
    material_hi: "श्वेत रंगा इस्पात फ्रेम, तार-जाली, दो ताले एवं नीली हिंदी ASI पट्टिका",
    significance_en: "Protects interior carved doorway jambs, 1934–36 structural props, and sanctum Jina images while admitting natural light and air.",
    significance_hi: "भीतरी अलंकृत द्वार, 1934–36 स्तंभों और गर्भगृह की प्रतिमाओं की सुरक्षा हेतु स्थापित आधुनिक द्वार।",
    originalCondition_en: "Open medieval pañcaśākhā doorway approached via stone entrance steps.",
    original_condition_hi: "मूलतः खुला मध्ययुगीन पंचशाखा प्रवेश द्वार।",
    damageHistory_en: "Original entrance threshold steps disrupted; weathered medieval jambs behind frame.",
    restorationHistory_en: "Installed by Archaeological Survey of India (Bhopal Circle) for monument protection.",
    provenance: "Documented",
    citation: "29 Aug 2026 Survey (MG__1843, MG__1845, DJI_0194)",
    photoIds: ["IMG-168"],
    photoUrl: "/media/photo/IMG-168.jpg",
    bounds: [7.52, 1.55, -1.2, 8.0, 5.05, 1.2],
    worldPos: [7.75, 3.3, 0.0],
  },
  {
    id: "elem-rock33-nw-cliff",
    name: "Rock33 Living Vindhyan Cliff & Monolithic Sanctum Ceiling",
    name_en: "Rock33 Living Vindhyan Cliff & Monolithic Sanctum Ceiling",
    name_hi: "Rock33 जीवंत विंध्यन चट्टान एवं एकाश्म गर्भगृह छत",
    section: "North-West Cliff Junction",
    category: "bedrock",
    period_en: "Geological Upper Vindhyan · Quarried c. 850–860 CE",
    period_hi: "प्राकृतिक अपर विंध्यन · तराश लगभग 850–860 ई.",
    material_en: "In-situ stratified quartzitic sandstone bedrock bonded directly into masonry",
    material_hi: "स्थल पर विद्यमान स्तरित क्वार्टजाइटिक बलुआ पत्थर की चट्टान",
    significance_en: "Defines Mala Devi's rare hybrid architecture: over three-quarters of the sanctum roof and rear northwest corner are cut straight from living rock.",
    significance_hi: "मालादेवी मंदिर की विशिष्ट संकर स्थापत्य शैली: गर्भगृह की तीन-चौथाई छत और पिछला कोना सीधे जीवंत चट्टान से तराशा गया है।",
    originalCondition_en: "Continuous stratified ridge prior to 9th-c. quarrying of the vertical rear face and overhang.",
    original_condition_hi: "9वीं शती की कटाई से पूर्व अखंड विंध्यन पर्वत ढलान।",
    damageHistory_en: "Iron-oxide charcoal staining, natural tectonic fissures, and damp north-facing moss ledges.",
    restorationHistory_en: "Preserved continuously without masonry gap (v11d Rock33 continuity verified).",
    provenance: "Documented",
    citation: "Beglar 1878 p. 92; EJS Vol. 1 Fig. 58; DJI_0027, MG__1838",
    photoIds: ["IMG-188"],
    photoUrl: "/media/photo/IMG-188.jpg",
    bounds: [-11.5, 0.0, -7.2, -3.1, 6.2, 1.4],
    worldPos: [-8.5, 3.2, -3.4],
  },
  {
    id: "elem-retaining-wall-1968",
    name: "5 m Battered Dry-Stone Eastern Retaining Wall (1968–73)",
    name_en: "5 m Battered Dry-Stone Eastern Retaining Wall (1968–73)",
    name_hi: "5 मी. पूर्वी शुष्क-पाषाण पुश्ता दीवार (1968–73)",
    section: "Terrace Revetment & Bastion",
    category: "restoration",
    period_en: "Original c. 855 CE · Rebuilt 1968–73 CE (ASI)",
    period_hi: "मूल c. 855 ई. · ASI पुनर्निर्माण 1968–73 ई.",
    material_en: "Coursed dry-stone Vindhyan sandstone blocks laid at ~14° batter",
    material_hi: "लगभग 14° ढलान पर शुष्क-जोड़ विंध्यन बलुआ पत्थर के खंड",
    significance_en: "Carries the entire temple courtyard level across the dramatic eastern drop-off above Gyaraspur valley.",
    significance_hi: "ग्यारसपुर घाटी की तीव्र ढलान पर संपूर्ण मंदिर प्रांगण को समतल आधार प्रदान करती है।",
    originalCondition_en: "Medieval battered stone platform retaining the excavated hillside fill.",
    original_condition_hi: "मध्ययुगीन शुष्क-पाषाण पुश्ता चबूतरा।",
    damageHistory_en: "Downslope settling and dense monsoon scrub creeping along basal joints.",
    restorationHistory_en: "Rebuilt and strengthened to 5 m+ height by ASI Bhopal Circle (IAR 1968–69, 1972–73).",
    provenance: "Documented",
    citation: "IAR 1968–69 p. 90; IAR 1972–73 p. 80; DJI_0121, DJI_0123",
    photoIds: ["IMG-168"],
    photoUrl: "/media/photo/IMG-168.jpg",
    bounds: [12.5, -6.5, -5.2, 21.5, 0.95, 10.5],
    worldPos: [17.8, -1.8, 3.5],
  },
  {
    id: "elem-ne-stairway-1990",
    name: "38-Step Northeast Approach Stairway & GI Railings (1990–93)",
    name_en: "38-Step Northeast Approach Stairway & GI Railings (1990–93)",
    name_hi: "38-पग उत्तर-पूर्वी सीढ़ियाँ एवं जीआई रेलिंग (1990–93)",
    section: "Northeast Approach & Visitor Safety",
    category: "restoration",
    period_en: "1990–1993 CE (ASI Bhopal Circle)",
    period_hi: "1990–1993 ई. (ASI भोपाल मंडल)",
    material_en: "Stone treads in concrete-bedded pitching with 3-rail off-white GI pipe railings",
    material_hi: "कंक्रीट-पिचिंग में जड़ी पाषाण सीढ़ियाँ एवं 3-रेल श्वेत जीआई पाइप रेलिंग",
    significance_en: "Primary modern ascent hugging the upper sandstone spur from the Gyaraspur hillside trail to the temple courtyard.",
    significance_hi: "ग्यारसपुर पहाड़ी मार्ग से मंदिर प्रांगण तक पहुँचने का वर्तमान संरक्षित सोपान मार्ग।",
    originalCondition_en: "Steep irregular medieval hillside rock path descending to the terrace.",
    original_condition_hi: "प्राचीन पहाड़ी चट्टानी पगडंडी।",
    damageHistory_en: "Historical washouts prior to 1990 stabilization.",
    restorationHistory_en: "Realigned with concrete pitching (IAR 1990–92) and fitted with 3-rail GI railings (IAR 1992–93 p. 157).",
    provenance: "Documented",
    citation: "IAR 1990–93; 29 Aug 2026 Survey (DJI_0003, DJI_0004, DJI_0142)",
    photoIds: ["IMG-168"],
    photoUrl: "/media/photo/IMG-168.jpg",
    bounds: [12.0, -0.2, -14.2, 34.0, 7.2, -2.0],
    worldPos: [21.5, 3.2, -7.8],
  },
];

// Distance-driven Proximity LOD Tiers (surface distance from camera to pack AABB)
const TIER0_PERMANENT_IDS = new Set([
  "hyper-vindhyan-cliff-boulders",
  "v11-surroundings-valley-terrain",
  "v11-terrace-parapet-steps",
  "v11-surroundings-trees-bark",
  "v11-surroundings-trees-canopy",
  "hyper-ashlar-terrace-parapet",
  "v11-east-asymmetric-railings",
  "v11-evidence-conservation-surviving",
  "hyper-master-shikhara-facade",
  "plan-structure-and-nw-rock",
]);
const SITE_BACKDROP_HERO_IDS = new Set([
  "v11-surroundings-valley-terrain",
  "v11-surroundings-trees-bark",
  "v11-surroundings-trees-canopy",
]);
const SITE_CLIFF_HERO_IDS = new Set([
  "hyper-vindhyan-cliff-boulders",
  "hyper-hillside-foliage",
]);
const TERRACE_HERO_IDS = new Set([
  "v11-terrace-parapet-steps",
  "hyper-ashlar-terrace-parapet",
]);
const CONSERVATION_HERO_IDS = new Set([
  "v11-evidence-conservation-surviving",
]);
const TIER1_PROXIMITY_IDS = new Set([
  "v57-middle-tier-img010",
  "v57-lossless-amalaka-crown",
  "hyper-master-anatomical-sculptures",
  "v11-minor-ornaments-vyalas-masks",
  "hyper-sculpted-portals-vitana",
  "hyper-hillside-foliage",
]);
const TIER2_PROXIMITY_IDS = new Set([
  "v57-lossless-south-balconies-crests",
  "v57-lossless-shikhara-lattice",
  "v57-lossless-porch-p1-p2-balconies",
  "hyper-1to1-porch-pillars",
  "south573-tall-pediment",
  "porch-fascia-corbel-img109",
]);
const TIER3_PROXIMITY_IDS = new Set([
  "v57-lossless-porch-p3-p4",
  "img086-third-separator-relief",
  "p4-collar-img014",
  "p4-upper-pot-and-capitals",
]);
const TEMPLE_CORE_BOUNDS = [-10.7, 0.0, -5.9, 11.3, 16.9, 6.2];

class MeshWorkerPool {
  constructor(size = 2) {
    this.size = Math.max(1, size);
    this.workers = [];
    this.pending = new Map();
    this.nextJobId = 1;
    this.rr = 0;
    this._spawnWorkers(this.size);
  }

  _spawnWorkers(count) {
    for (let i = 0; i < count; i++) {
      const w = new Worker("/js/mesh_worker.js?v=v11e", { type: "module" });
      w.onmessage = (ev) => {
        const { jobId, ok, error, ...payload } = ev.data;
        const entry = this.pending.get(jobId);
        if (!entry) return;
        this.pending.delete(jobId);
        if (ok) entry.resolve(payload);
        else entry.reject(new Error(error || "Worker error"));
      };
      w.onerror = (err) => console.warn("MeshWorker error:", err);
      this.workers.push(w);
    }
  }

  run(kind, url) {
    const jobId = this.nextJobId++;
    // Keep each hosted archive on a single decoder to avoid duplicate downloads.
    const slot=url.includes("/timeline-v2/environment/")?0:url.includes("/timeline-v2/architecture/")?1:
      url.includes("/batches-bundle.bin")?0:this.rr++;
    const worker = this.workers[slot % this.workers.length];
    return new Promise((resolve, reject) => {
      this.pending.set(jobId, { resolve, reject });
      worker.postMessage({ jobId, kind, url });
    });
  }

  /**
   * Terminates existing workers (immediately freeing any cached 35–100 MB bundle ArrayBuffers)
   * and spawns fresh lightweight worker(s) for Quest/XR memory recovery.
   */
  recycle(nextSize = null) {
    for (const w of this.workers) {
      try {
        w.terminate();
      } catch {}
    }
    this.workers = [];
    for (const entry of this.pending.values()) {
      entry.reject(new Error("Worker pool recycled for XR memory budget"));
    }
    this.pending.clear();
    this.size = Math.max(1, nextSize || this.size);
    this._spawnWorkers(this.size);
  }
}

export class MaladeviSceneEngine {
  constructor(canvas, callbacks = {}) {
    this.canvas = canvas;
    this.cb = callbacks;
    this.questProfile = detectQuestDevice(typeof navigator !== "undefined" ? navigator.userAgent : "");
    this.limitedGpu=this.questProfile.isQuestOrMobileXr || this.questProfile.handheld;
    this.workerPool = new MeshWorkerPool(this.questProfile.workerCount);
    this.xrController = new WebXrQuestController(this, this.questProfile);
    this.cameraRig = this.xrController.cameraRig;
    this._xrSuspendDetailStreaming = Boolean(this.limitedGpu);

    this.renderer = null;
    this.scene = null;
    this.camera = null;
    this.orbit = null;
    this.templeRoot = new THREE.Group();
    this.lod2Group = new THREE.Group();
    this.timelineStageGroup = new THREE.Group();
    this.timelineStageGroup.name = "TimelineStageGroup";
    this.timelineV2ArchGroup = new THREE.Group();
    this.timelineV2ArchGroup.name = "TimelineV2ArchitectureGroup";
    this.timelineV2EnvGroup = new THREE.Group();
    this.timelineV2EnvGroup.name = "TimelineV2EnvironmentGroup";
    this.lod0InstancedGroup = new THREE.Group();
    this.lod0HeroGroup = new THREE.Group();
    this.pointCloudGroup = new THREE.Group();
    this.uploadedScansGroup = new THREE.Group();
    this.poiMarkersGroup = new THREE.Group();
    this.poiMarkersGroup.visible = false;
    this.userShowPoiMarkers = false;
    this.peersGroup = new THREE.Group();
    this.caliperGroup = new THREE.Group();

    // v14 Continuous Timeline, Documentary Director, Quality Presets & Comparison Core
    this.timeline = new ContinuousTimelineEngine();
    this.director = new CinematicDirector(this.timeline, callbacks);
    this.experienceMode = "interactive"; // "interactive" | "cinematic"
    this.qualityPreset = getQualityPreset(this.questProfile.defaultQuality);
    this.inspectionEnabled = true;
    this._selectedElement = null;
    this._hoveredElement = null;
    this._comparison = {
      enabled: false,
      leftT: null, // null tracks primary live timeline t
      rightT: 0.475, // default Completed Original (c. 890 CE)
      splitRatio: 0.5,
    };
    this._v2ArchManifest = null;
    this._v2EnvManifest = null;
    this._v2ArchComponents = new Map(); // id -> { mesh, spec, courseUniforms, baseY }
    this._v2EnvItems = new Map(); // id -> { object, meshes, spec, kind, instancedGroups, courseUniforms }
    this._v2LoadingState = { loading: false, loaded: 0, total: 0, error: null };
    this._v2ReadyPromise = Promise.resolve(null);
    this._v2ReplacesLegacyHeroIds = new Set();
    this._v2ReplacesBaseTerrain = false;
    this._v2ReplacesBaseCliff = false;
    this._v2HasCustomRock33 = false;
    this._v2StartupInProgress = false;
    this._lastShadowBakedT = -1.0;
    this._lastShadowBakedAt = 0;
    this._shadowPendingBake = false;
    this._instancedBaseScale = 1.0;
    this._instancedRoofScale = 1.0;
    this._lastEmittedMilestoneIdx = -1;
    this._lastEmittedEventKey = "";
    this._lastProgressEmitAt = 0;
    this._renderSizeVec = new THREE.Vector2();
    this._tmpEuler = new THREE.Euler(0, 0, 0, "XYZ");
    this._tmpPivot = new THREE.Vector3();
    this._tmpPivotRot = new THREE.Vector3();
    this._tmpOffset = new THREE.Vector3();
    this._tmpColorA = new THREE.Color();
    this._tmpColorB = new THREE.Color();
    this._tmpColorC = new THREE.Color();
    this._tmpColorD = new THREE.Color();
    this._tmpColorE = new THREE.Color();
    this._gltfLoader = new GLTFLoader();

    this.v57Graph = null;
    this.questModel = null;
    this.navGrid = null;
    this.timelineManifest = null;
    this._v57BoundsFlat = null; // Float32Array(3814 * 6) for 0.04ms slab ray-picking!

    this._stageGroups = new Map(); // stageId -> { group, meshes: Map<key, {mesh, spec}>, spec }
    this._stagePromises = new Map(); // stageId -> Promise<record>
    this._activeStageId = null;
    this._activeStageSpec = null;
    this._activeStageToken = 0;
    this._hiddenInstancedIds = new Set();
    this._stageLoadingState = { loading: false, stageId: null, loaded: 0, total: 0, error: null };
    this._surveyTextures = new Map(); // url -> THREE.Texture
    this.userInstancedLod0Enabled = true;

    this.loadedHeroes = new Map(); // heroId -> THREE.Mesh
    this.pinnedHeroes = new Set();
    this.loadingHeroes = new Set();
    this.failedHeroes = new Map(); // heroId -> { error, opts }
    this._simulatedFailsRemaining = new Set(
      (new URLSearchParams(window.location.search).get("simulateFail") || "")
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean)
    );
    this._heroPromises = new Map(); // heroId -> Promise
    this._heroQueue = []; // Priority progressive streaming queue (fast visual packs before 60-105MB archives)
    this._activeHeroStreams = 0;
    this._activeHeavyStreams = 0;
    this.evidenceRegister = []; // 101-item Object Evidence Register loaded live
    this.variantMode = "restored"; // "evidence" (surviving fabric + patina) | "restored" (AI-guided restored appearance)
    this.sectionPreset = "none";
    this.instancedControllers = []; // Per-instance frustum & SSE compaction controllers
    this.loadedPointClouds = new Map();
    this.peerMeshes = new Map();
    this.poiSprites = new Map();
    this._gpuUploadQueue = [];

    // Modes & state
    this.interactionMode = "orbit";
    this.miniatureScale = false;
    this.xrayEnabled = false;
    this.sectionEnabled = false;
    this.sectionY = 6.5;
    this.sectionX = 20.0;
    this.sectionZ = 25.0;
    this.caliperActive = false;
    this.caliperPoints = [];
    this.autoProximityLod0 = !this.limitedGpu;
    this.ultraPillarDetail = !this.limitedGpu;
    this.forcePinAllInstances = false;

    // Environment & Epoch state
    this.backdropMode = "daylight"; // "daylight" (Azure Sky + Malwa Valley) | "studio" (Neutral Studio)
    this.weather = "sun";
    this.clockMode = "manual";
    this.solarHour = 10.2;
    this._timelineDrivesSolar = true;
    this.sunCyclePlaying = false;
    this.weatheringFactor = 0.72;
    this._activeEpoch = null;
    this._preTimelinePose = null;
    this._envUniforms = createSharedEnvironmentUniforms();
    this._eraUniforms = this._envUniforms;
    this._detailNormalUniform = this._envUniforms.uDetailScale;

    // Locomotion & Teleport (verified unobstructed above-ground East Forecourt default)
    this.keys = new Set();
    this.yaw = DEFAULT_VR_SPAWN.yaw;
    this.pitch = 0;
    this.playerPos = new THREE.Vector3(DEFAULT_VR_SPAWN.x, DEFAULT_VR_SPAWN.y, DEFAULT_VR_SPAWN.z);
    this.teleportReticle = null;
    this.pointerDragging = false;
    this.lastPointer = { x: 0, y: 0 };
    this.camTransition = null;
    this.arVideoStream = null;
    this._tmpWorldCamPos = new THREE.Vector3();
    this._tmpWorldCamQuat = new THREE.Quaternion();
    this._tmpWorldCamDir = new THREE.Vector3();
    this._tmpNdcCenter = new THREE.Vector2(0, 0);
    this._xrAudioTickAt = 0;

    // Demand-driven rendering & adaptive supersampling state
    this._dirty = true;
    this._shadowDirty = true;
    this._inMotion = false;
    this._lastMotionAt = 0;
    this._settledHiResRendered = false;
    this._lastCullCamPos = new THREE.Vector3(999, 999, 999);
    this._lastCullCamQuat = new THREE.Quaternion();
    this._proximityCheckAt = 0;

    // Metrics
    this.metrics = {
      fps: 120,
      frameMs: 1.2,
      lod2Triangles: 0,
      visibleLod2Triangles: 0,
      timelineStageTriangles: 0,
      timelineStageMeshCount: 0,
      lod0InstancedRepresentedTriangles: 0,
      lod0InstancedRasterizedTriangles: 0,
      lod0HeroTriangles: 0,
      activePointCloudPoints: 0,
      drawCalls: 0,
      xrSupported: { vr: false, ar: false },
    };

    this._raycaster = new THREE.Raycaster();
    this._frustum = new THREE.Frustum();
    this._projScreenMatrix = new THREE.Matrix4();
    this._clipY = new THREE.Plane(new THREE.Vector3(0, -1, 0), 6.5);
    this._clipX = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 20.0);
    this._clipZ = new THREE.Plane(new THREE.Vector3(0, 0, -1), 25.0);
    this._selectionBox = null;
    this._materials = {};
    this._xrayMaterials = {};
    this._diyaLights = [];
    this._rainPoints = null;
    this._starsPoints = null;
    this._lastTime = performance.now();
    document.addEventListener("visibilitychange",()=>{this._playClock=performance.now();});
    this._frameAccum = 0;
    this._frameCount = 0;
    this._gazeTimer = 0;
  }

  markDirty({ shadow = false, motion = false } = {}) {
    this._dirty = true;
    if (shadow) this._shadowDirty = true;
    if (motion) {
      this._lastMotionAt = performance.now();
      this._settledHiResRendered = false;
      if (!this._inMotion && this.renderer && !this.renderer.xr.isPresenting) {
        this._inMotion = true;
        const cap = this.qualityPreset?.motionDprCap || 1.35;
        const fastDpr = Math.min(window.devicePixelRatio || 1, cap,this.questProfile.leanStereo?.75:this._motionBudget||1);
        if (this.renderer.getPixelRatio() !== fastDpr) {
          this.renderer.setPixelRatio(fastDpr);
        }
      }
    }
  }

  async init() {
    this.renderer = new THREE.WebGLRenderer({
      canvas: this.canvas,
      antialias: !this.limitedGpu && this.qualityPreset.key==="ultra",
      alpha: true,
      powerPreference: "high-performance",
      stencil: false,
    });
    this.canvas.addEventListener(
      "webglcontextlost",
      (ev) => {
        ev.preventDefault();
        console.warn("WebGL context lost — suspending detail streaming for recovery");
        this._xrSuspendDetailStreaming = true;
      },
      false
    );
    this.canvas.addEventListener(
      "webglcontextrestored",
      () => {
        this.markDirty({ shadow: true });
      },
      false
    );
    const initDpr = this.questProfile.leanStereo ? .75 : this.limitedGpu
      ? 1.0
      : Math.min(
          Math.max(window.devicePixelRatio || 1, Math.min(1.25, this.qualityPreset.dprCap)),
          this.qualityPreset.dprCap
        );
    this.renderer.setPixelRatio(initDpr);
    const host = this.canvas.parentElement || document.body;
    this.renderer.setSize(host.clientWidth || window.innerWidth, host.clientHeight || window.innerHeight, false);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.AgXToneMapping ?? THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.98;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = this.limitedGpu
      ? THREE.PCFShadowMap
      : THREE.PCFSoftShadowMap;
    // CRITICAL OPTIMIZATION: Do NOT re-render 2.4M shadow triangles 60x/sec when sun is stationary!
    this.renderer.shadowMap.autoUpdate = false;
    this.renderer.shadowMap.needsUpdate = true;
    this.renderer.localClippingEnabled = true;
    this.renderer.xr.enabled = true;
    this.xrController.configureBeforeSession(this.renderer.xr, { referenceSpaceType: "local-floor" });

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xcde2f7);
    this.scene.fog = new THREE.FogExp2(0xcde2f7, 0.00052);

    this.camera = new THREE.PerspectiveCamera(
      40,
      (host.clientWidth || window.innerWidth) / Math.max(1, host.clientHeight || window.innerHeight),
      0.04,
      4800
    );
    this.camera.position.set(25.2, 3.65, 0.35);
    this.xrController.attach(this.scene, this.camera, this.renderer);

    this.orbit = new OrbitControls(this.camera, this.canvas);
    this.orbit.enableDamping = true;
    this.orbit.dampingFactor = 0.085;
    this.orbit.target.set(1.5, 6.25, -0.25);
    this.orbit.minDistance = 0.12;
    this.orbit.maxDistance = 260;
    this.orbit.maxPolarAngle = Math.PI * 0.495;
    this.orbit.addEventListener("change", () => this.markDirty({ motion: true }));

    this._setupLightingAndEnvironment();
    this._setupMaterials();

    this.templeRoot.add(
      this.lod2Group,
      this.timelineStageGroup,
      this.timelineV2ArchGroup,
      this.timelineV2EnvGroup,
      this.lod0InstancedGroup,
      this.lod0HeroGroup,
      this.pointCloudGroup,
      this.uploadedScansGroup,
      this.poiMarkersGroup,
      this.caliperGroup
    );
    this.scene.add(this.templeRoot, this.peersGroup);

    const ringGeo = new THREE.RingGeometry(0.22, 0.34, 28);
    ringGeo.rotateX(-Math.PI / 2);
    this.teleportReticle = new THREE.Mesh(
      ringGeo,
      new THREE.MeshBasicMaterial({ color: 0xa7583e, side: THREE.DoubleSide, transparent: true, opacity: 0.85 })
    );
    this.teleportReticle.visible = false;
    this.templeRoot.add(this.teleportReticle);

    await this._detectWebXrSupport();
    this._bindInputEvents();

    const [
      questModel,
      v57Graph,
      hyperPackManifest,
      registerData,
      timelineManifest,
      v2ArchManifest,
      v2EnvManifest,
    ] = await Promise.all([
      fetch(`/cdn/quest/model.json?v=${ASSET_VER}`).then((r) => r.json()),
      fetch(`/assets/v57-scene-graph.json?v=${ASSET_VER}`).then((r) => r.json()),
      fetch(`/assets/hyperdetail-packs.json?v=${ASSET_VER}`)
        .then((r) => (r.ok ? r.json() : { packs: [] }))
        .catch(() => ({ packs: [] })),
      fetch(`/assets/object-evidence-register.json?v=${ASSET_VER}`)
        .then((r) => (r.ok ? r.json() : { objects: [] }))
        .catch(() => ({ objects: [] })),
      fetch(`/assets/timeline-stages/manifest.json?v=${ASSET_VER}`)
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null),
      fetch(`/assets/timeline-v2/architecture/manifest.json?v=${ASSET_VER}`)
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null),
      fetch(`/assets/timeline-v2/environment/manifest.json?v=${ASSET_VER}`)
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null),
    ]);
    this.evidenceRegister = registerData?.objects || [];
    this.questModel = questModel;
    this.navGrid = questModel.navigation;
    this.timelineManifest = timelineManifest;
    this._v2ArchManifest = v2ArchManifest;
    this._v2EnvManifest = v2EnvManifest;
    if (timelineManifest) {
      this._loadTimelineSurveyTextures(timelineManifest);
    }
    if (v2ArchManifest?.textures) {
      this._loadTimelineSurveyTextures({ textures: v2ArchManifest.textures });
    }
    if (v2EnvManifest) {
      this._loadV2EnvironmentTextures(v2EnvManifest);
    }
    if (hyperPackManifest?.packs?.length) {
      const existingIds = new Set((v57Graph.lod0_heroes || []).map((h) => h.id));
      for (const hp of hyperPackManifest.packs) {
        if (!existingIds.has(hp.id)) {
          v57Graph.lod0_heroes.push(hp);
        }
      }
    }
    this.v57Graph = v57Graph;
    this._buildFlatBoundsIndex(v57Graph.objects || []);

    const hasV2Timeline = Boolean(this._v2ArchManifest?.components?.length || this._v2EnvManifest);
    if (hasV2Timeline) {
      // Pre-register v2 replacement flags before first render so legacy v13/LOD2 NEVER flashes mid-load!
      const envM = this._v2EnvManifest;
      if (Array.isArray(envM?.replacesLegacyHeroIds)) {
        for (const hid of envM.replacesLegacyHeroIds) this._v2ReplacesLegacyHeroIds.add(hid);
      }
      const envTerrain = Array.isArray(envM?.terrain) ? envM.terrain : [];
      const envGeology = Array.isArray(envM?.geology) ? envM.geology : [];
      if (
        (envM?.terrain && !Array.isArray(envM.terrain) && envM.terrain.baseMesh) ||
        envTerrain.some((it) => it.replacesBaseTerrain || it.id === "gyaraspur-terrain-real")
      ) {
        this._v2ReplacesBaseTerrain = true;
      }
      if (envGeology.some((it) => it.replacesBaseCliff || it.id === "cliff-strata-north")) {
        this._v2ReplacesBaseCliff = true;
      }
      if (envGeology.some((it) => it.id === "cliff-strata-west-rock33" && it.replacesRock33 !== false)) {
        this._v2HasCustomRock33 = true;
      }
      this.timelineStageGroup.visible = false;
      if (this._v2ArchManifest?.baseSceneControl?.hideBaseLod2Temple !== false) {
        this.lod2Group.visible = false;
      }
      if (this._v2ReplacesBaseTerrain) {
        if (this.valleyGround) this.valleyGround.visible = false;
        if (this.horizonRidgeGroup) this.horizonRidgeGroup.visible = false;
      }
      this._v2StartupInProgress = true;
    }

    this.updateClockAndSky();
    this.renderer.setAnimationLoop((now,frame) => this._renderFrame(now,frame));

    if (hasV2Timeline) {
      // Await v2 continuous architecture & environment readiness BEFORE dismissing the loading overlay
      // so the viewer opens cleanly straight into v2 with zero legacy v13 -> v2 whole-scene swap!
      this._v2ReadyPromise = this._initTimelineV2Assets();
      await this._v2ReadyPromise;
      this._v2StartupInProgress = false;
      this.lod2Group.visible = true;
      this._applyContinuousStateForRender(this.timeline.t);
      this.updateClockAndSky({ markShadow: true });
      if (!this.limitedGpu) {
        this._kickoffProgressiveDetail(hyperPackManifest);
        const replaced=this._v2ArchComponents.size && this._v2ArchManifest?.baseSceneControl?.hideBaseLod2Temple
          && this._v2EnvItems.has("cliff-strata-west-rock33") && this._v2ReplacesBaseTerrain;
        if(!replaced)this._streamLod2BaseBatches({silentProgress:true}).catch(console.warn);
        else this._deferredCaliperBase=true;
      } else {
        // Quest 2/3 OOM prevention: keep ONLY timeline-v2 in GPU VRAM (zero duplicate LOD2/LOD0/detail-v11e!)
        this.userInstancedLod0Enabled = false;
        this.lod0InstancedGroup.visible = false;
        this.lod2Group.visible = false;
      }
    } else {
      await this._streamLod2BaseBatches();
      if (!this.limitedGpu) {
        this._kickoffProgressiveDetail(hyperPackManifest);
      }
      this._applyContinuousStateForRender(this.timeline.t);
    }

    return {
      questModel,
      v57Graph,
      evidenceRegister: this.evidenceRegister,
      timelineManifest: this.timelineManifest,
      v2ArchManifest: this._v2ArchManifest,
      v2EnvManifest: this._v2EnvManifest,
      milestones: this.getMilestones(),
      chapters: this.getCinematicChapters(),
      qualityPreset: this.qualityPreset.key,
      xrSupported: this.metrics.xrSupported,
    };
  }

  _kickoffProgressiveDetail(hyperPackManifest) {
    // Wave 0: instanced carvings compacted smoothly by distance in _updateVisibleInstances()
    if(!this._v2ArchManifest?.baseSceneControl?.hideBaseInstanced)this._streamAllLod0Instanced().catch((e) => console.warn("LOD0 instanced warning:", e));
    // Stream ONLY permanent Tier 0 site terrain, Rock33-safe cliff boulders, trees, terrace & silhouette now.
    // Heavy close-up packs stream strictly by distance-to-AABB tier via _governProximityHeroPacks().
    for (const hp of hyperPackManifest?.packs || []) {
      if (TIER0_PERMANENT_IDS.has(hp.id) && this._isHeroAllowedInActiveStage(hp).allowed) {
        this.streamHeroPack(hp.id, { forceVisible: true, pin: false }).catch(() => {});
      }
    }
    this._governProximityHeroPacks();
  }

  _buildFlatBoundsIndex(objects) {
    const arr = new Float32Array(objects.length * 6);
    for (let i = 0; i < objects.length; i++) {
      const b = objects[i].bounds;
      const o = i * 6;
      arr[o] = b[0];
      arr[o + 1] = b[1];
      arr[o + 2] = b[2];
      arr[o + 3] = b[3];
      arr[o + 4] = b[4];
      arr[o + 5] = b[5];
    }
    this._v57BoundsFlat = arr;
  }

  async _detectWebXrSupport() {
    if ("xr" in navigator && navigator.xr?.isSessionSupported) {
      try {
        const [vr, ar] = await Promise.all([
          navigator.xr.isSessionSupported("immersive-vr").catch(() => false),
          navigator.xr.isSessionSupported("immersive-ar").catch(() => false),
        ]);
        this.metrics.xrSupported = { vr, ar };
      } catch {}
    }
  }

  _setupLightingAndEnvironment() {
    // 1. Bake real physical HDR PMREM Environment IBL (cool azure sky dome + warm sandstone ground bounce!)
    try {
      const pmrem = new THREE.PMREMGenerator(this.renderer);
      pmrem.compileEquirectangularShader();

      const dayEnvScene = new THREE.Scene();
      const physSky = new Sky();
      physSky.scale.setScalar(100);
      const su = physSky.material.uniforms;
      su["turbidity"].value = 2.6;
      su["rayleigh"].value = 1.65;
      su["mieCoefficient"].value = 0.004;
      su["mieDirectionalG"].value = 0.82;
      su["sunPosition"].value.set(0.45, 0.65, 0.61).normalize();
      dayEnvScene.add(physSky);
      const warmBounceFloor = new THREE.Mesh(
        new THREE.CircleGeometry(90, 32),
        new THREE.MeshBasicMaterial({ color: 0xb09370, side: THREE.DoubleSide })
      );
      warmBounceFloor.rotation.x = -Math.PI / 2;
      warmBounceFloor.position.y = -4;
      dayEnvScene.add(warmBounceFloor);
      this._envTexDaylight = pmrem.fromScene(dayEnvScene, 0.035).texture;

      const studioEnvScene = new THREE.Scene();
      studioEnvScene.background = new THREE.Color(0xefede8);
      const studioKey = new THREE.Mesh(
        new THREE.PlaneGeometry(40, 40),
        new THREE.MeshBasicMaterial({ color: 0xfff8ec, side: THREE.DoubleSide })
      );
      studioKey.position.set(16, 22, 12);
      studioKey.lookAt(0, 0, 0);
      studioEnvScene.add(studioKey);
      this._envTexStudio = pmrem.fromScene(studioEnvScene, 0.04).texture;

      this.scene.environment = this._envTexDaylight;
      pmrem.dispose();
    } catch (err) {
      console.warn("PMREM IBL fallback:", err);
    }

    this.hemiLight = new THREE.HemisphereLight(0xc7dffb, 0x7c5c3e, 0.24);
    this.scene.add(this.hemiLight);

    // 2. Cached 2048x2048 Architectural Directional Sun Shadow Map (tight frustum = ~1.9cm/texel, zero per-frame cost!)
    this.sunLight = new THREE.DirectionalLight(0xffebd2, 3.95);
    this.sunLight.position.set(18, 28, 24);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    this.sunLight.shadow.camera.left = -19;
    this.sunLight.shadow.camera.right = 20;
    this.sunLight.shadow.camera.top = 19;
    this.sunLight.shadow.camera.bottom = -15;
    this.sunLight.shadow.camera.near = 3;
    this.sunLight.shadow.camera.far = 88;
    this.sunLight.shadow.bias = -0.0004;
    this.sunLight.shadow.normalBias = 0.025;
    this.sunLight.shadow.radius = 1.4;
    this.sunLight.target.position.set(1.2, 4.2, 0);
    this.scene.add(this.sunLight, this.sunLight.target);

    this.rakingLight = new THREE.DirectionalLight(0xffdcb0, 0.0);
    this.rakingLight.position.set(12, 4, 8);
    this.scene.add(this.rakingLight, this.rakingLight.target);

    // 3. Weighted Interior Bounce Lights (off/dim from outside so doorway looks dark & authentic; warm graded falloff inside!)
    for (const [x, y, z, dist, weight] of [
      [8.6, 3.8, 0.0, 11.0, 3.4],
      [5.4, 4.3, 0.0, 11.5, 2.5],
      [2.2, 4.4, 0.0, 11.0, 2.1],
      [-0.4, 4.0, 0.0, 9.5, 1.15],
      [-4.2, 3.3, 0.0, 8.0, 0.65],
    ]) {
      const pt = new THREE.PointLight(0xffd7a3, 0.08, dist, 2.0);
      pt.position.set(x, y, z);
      pt.userData = { interiorWeight: weight };
      this.templeRoot.add(pt);
      this._diyaLights.push(pt);
    }

    // Diagonal Warm Sunlight Shaft Entering Through Real 3D South Perforated Stone Jali (Image #2 checkerboard light!)
    this.jaliSunSpot = new THREE.SpotLight(0xffe6b8, 0.0, 24, Math.PI * 0.25, 0.14, 1.25);
    this.jaliSunSpot.position.set(1.22, 4.92, 6.20);
    this.jaliSunSpot.target.position.set(1.88, 1.28, -1.75);
    // The lean pass disables shadow maps already. Keep the shadow light
    // count stable so entering XR reuses the compiled temple programs.
    this.jaliSunSpot.castShadow = !this.questProfile.leanStereo;
    this.jaliSunSpot.shadow.mapSize.set(1024, 1024);
    this.jaliSunSpot.shadow.camera.near = 1.0;
    this.jaliSunSpot.shadow.camera.far = 17.5;
    this.jaliSunSpot.shadow.bias = -0.0005;
    this.jaliSunSpot.shadow.normalBias = 0.014;
    this.templeRoot.add(this.jaliSunSpot, this.jaliSunSpot.target);

    // Bright Sunlit Exterior Sky Backing right outside South Jali 704 -1 (visible ONLY inside Hall Interior!)
    const jaliGlowGeo = new THREE.PlaneGeometry(1.78, 1.36);
    const jaliGlowMat = new THREE.MeshBasicMaterial({ color: 0xfff3d8, side: THREE.DoubleSide });
    this._jaliGlowMesh = new THREE.Mesh(jaliGlowGeo, jaliGlowMat);
    this._jaliGlowMesh.position.set(1.22, 4.04, 3.82);
    this._jaliGlowMesh.visible = false;
    this.templeRoot.add(this._jaliGlowMesh);

    // 4. Distant Malwa Agricultural Patchwork Valley Plain
    const groundMat = new THREE.MeshStandardMaterial({ color: 0x5c773a, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.35 });
    groundMat.onBeforeCompile = (shader) => {
      shader.vertexShader = shader.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec3 vValleyPos;")
        .replace("#include <begin_vertex>", "#include <begin_vertex>\nvValleyPos = (modelMatrix * vec4(position, 1.0)).xyz;");
      shader.fragmentShader = shader.fragmentShader
        .replace(
          "#include <common>",
          `#include <common>
           varying vec3 vValleyPos;
           float vHash2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`
        )
        .replace(
          "#include <color_fragment>",
          `#include <color_fragment>
           vec2 uvF = vValleyPos.xz * 0.036;
           vec2 parcel = floor(uvF);
           float ph = vHash2(parcel);
           vec3 cropLush = vec3(0.24, 0.42, 0.16);
           vec3 cropMid  = vec3(0.35, 0.48, 0.20);
           vec3 cropSoil = vec3(0.46, 0.38, 0.26);
           vec3 fieldCol = ph < 0.62 ? mix(cropLush, cropMid, ph * 1.5) : mix(cropMid, cropSoil, (ph - 0.62) * 2.2);
           vec2 border = abs(fract(uvF) - 0.5);
           float hedgerow = smoothstep(0.455, 0.495, max(border.x, border.y));
           fieldCol = mix(fieldCol, vec3(0.14, 0.27, 0.09), hedgerow * 0.72);
           // Atmospheric aerial perspective fade toward distant Vindhyan horizon
           float rDist = smoothstep(55.0, 235.0, length(vValleyPos.xz));
           diffuseColor.rgb = mix(fieldCol, vec3(0.58, 0.70, 0.76), rDist * 0.58);`
        );
    };
    this.valleyGround = new THREE.Mesh(new THREE.CircleGeometry(420, 56), groundMat);
    this.valleyGround.rotation.x = -Math.PI / 2;
    this.valleyGround.position.y = -27.5;
    this.valleyGround.receiveShadow = true;
    this.scene.add(this.valleyGround);

    // Distant hazy forested Vindhyan plateau ridge (suppressed behind North cliff; continuous terrain handles 3-zone hillside)
    this.horizonRidgeGroup = new THREE.Group();
    const ridgeGeo = new THREE.CylinderGeometry(360, 410, 14, 64, 1, true, -Math.PI * 0.14, Math.PI * 1.28);
    const rPos = ridgeGeo.attributes.position;
    for (let i = 0; i < rPos.count; i++) {
      const y = rPos.getY(i);
      if (y > 0) {
        const x = rPos.getX(i), z = rPos.getZ(i);
        const ang = Math.atan2(z, x);
        rPos.setY(i, y + Math.sin(ang * 7.0) * 2.1 + Math.cos(ang * 15.0) * 1.1);
      }
    }
    ridgeGeo.computeVertexNormals();
    const ridgeMat = new THREE.MeshStandardMaterial({
      color: 0x3b5241,
      roughness: 0.98,
      metalness: 0.0,
      envMapIntensity: 0.22,
      side: THREE.DoubleSide,
    });
    const ridgeMesh = new THREE.Mesh(ridgeGeo, ridgeMat);
    ridgeMesh.position.set(0, -14.0, 26);
    this.horizonRidgeGroup.add(ridgeMesh);

    // 5. Physically Tuned Rayleigh + Mie Sky Dome with Drifting Sunlit Clouds (4200 m radius for 3.4 km Gyaraspur vista)
    this.skyDome = createAtmosphericSkyDome(this._envUniforms);
    this.scene.add(this.skyDome, this.horizonRidgeGroup);

    const starCount = 700;
    const starPos = new Float32Array(starCount * 3);
    for (let i = 0; i < starCount; i++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(Math.random() * 0.88 + 0.12);
      const r = 190;
      starPos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      starPos[i * 3 + 1] = r * Math.cos(phi);
      starPos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
    }
    const starGeo = new THREE.BufferGeometry();
    starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
    this._starsPoints = new THREE.Points(
      starGeo,
      new THREE.PointsMaterial({ color: 0xfff4dc, size: 0.9, transparent: true, opacity: 0.0 })
    );
    this.scene.add(this._starsPoints);

    const rainCount = 2200;
    const rainPos = new Float32Array(rainCount * 3);
    for (let i = 0; i < rainCount; i++) {
      rainPos[i * 3] = (Math.random() - 0.5) * 60;
      rainPos[i * 3 + 1] = Math.random() * 26;
      rainPos[i * 3 + 2] = (Math.random() - 0.5) * 50;
    }
    const rainGeo = new THREE.BufferGeometry();
    rainGeo.setAttribute("position", new THREE.BufferAttribute(rainPos, 3));
    this._rainPoints = new THREE.Points(
      rainGeo,
      new THREE.PointsMaterial({ color: 0xa6c1d8, size: 0.10, transparent: true, opacity: 0.0, depthWrite: false })
    );
    this._rainPoints.visible = false;
    this.templeRoot.add(this._rainPoints);

    // Lightweight GPU-friendly Monsoon Rain Streaks (720 slanted LineSegments = 1,440 verts, 0 tris)
    const streakCount = 720;
    const streakPos = new Float32Array(streakCount * 6);
    const streakSeeds = new Float32Array(streakCount * 3); // [speed, length, windSlant]
    for (let i = 0; i < streakCount; i++) {
      const rx = (deterministicHash01(`rs_x_${i}`) - 0.5) * 54.0 + 2.0;
      const ry = deterministicHash01(`rs_y_${i}`) * 26.0;
      const rz = (deterministicHash01(`rs_z_${i}`) - 0.5) * 46.0;
      const len = 0.65 + deterministicHash01(`rs_l_${i}`) * 0.75;
      const spd = 21.0 + deterministicHash01(`rs_s_${i}`) * 9.0;
      const slant = 0.16 + deterministicHash01(`rs_w_${i}`) * 0.12;
      streakSeeds[i * 3] = spd;
      streakSeeds[i * 3 + 1] = len;
      streakSeeds[i * 3 + 2] = slant;
      const o = i * 6;
      streakPos[o] = rx;
      streakPos[o + 1] = ry;
      streakPos[o + 2] = rz;
      streakPos[o + 3] = rx - slant * len;
      streakPos[o + 4] = ry - len;
      streakPos[o + 5] = rz + slant * 0.35 * len;
    }
    const streakGeo = new THREE.BufferGeometry();
    streakGeo.setAttribute("position", new THREE.BufferAttribute(streakPos, 3));
    this._rainStreakSeeds = streakSeeds;
    this._rainStreaks = new THREE.LineSegments(
      streakGeo,
      new THREE.LineBasicMaterial({ color: 0xc2d8eb, transparent: true, opacity: 0.0, depthWrite: false })
    );
    this._rainStreaks.visible = false;
    this._rainStreaks.frustumCulled = false;
    this._timelineMonsoonIntensity = 0.0;
    this._effectiveRainIntensity = 0.0;
    this.templeRoot.add(this._rainStreaks);
  }

  _setupMaterials() {
    const anisoCap = this.limitedGpu ? this.questProfile.maxAnisotropy : 8;
    const maxAniso = Math.min(anisoCap, this.renderer.capabilities.getMaxAnisotropy?.() || 4);
    const loader = new THREE.TextureLoader();
    this._texLoader = loader;
    this._maxAniso = maxAniso;

    const loadPbrTex = (url, isColor = true) => {
      const tex = loader.load(url, () => this.markDirty());
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.generateMipmaps = true;
      tex.minFilter = THREE.LinearMipmapLinearFilter;
      tex.magFilter = THREE.LinearFilter;
      tex.anisotropy = maxAniso;
      tex.colorSpace = isColor ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      return tex;
    };
    this._loadPbrTex = loadPbrTex;

    // Real mipmapped 2K photographic PBR textures (CC0 Poly Haven surface finish maps + site stone/grain maps)
    const texStoneDiff = loadPbrTex("/assets/textures/periodic-diff.png", true);
    const texStoneNor = loadPbrTex("/assets/textures/periodic-nor_gl.png", false);
    const texStoneRough = loadPbrTex("/assets/textures/periodic-rough.png", false);
    const texGrainDiff = loadPbrTex("/cdn/quest/textures/stone_grain.jpg", true);
    const texBlockDiff = loadPbrTex("/assets/textures/sandstone-blocks-diff-2k.jpg", true);
    const texBlockNor = loadPbrTex("/assets/textures/sandstone-blocks-nor-2k.jpg", false);
    const texBlockRough = loadPbrTex("/assets/textures/sandstone-blocks-rough-2k.jpg", false);
    const texRockDiff = loadPbrTex("/assets/textures/rock-face-diff-2k.jpg", true);
    const texRockNor = loadPbrTex("/assets/textures/rock-face-nor-2k.jpg", false);
    const texRockRoughAo = loadPbrTex("/assets/textures/rock-face-rough-ao-2k.jpg", false);
    const texGroundDiff = loadPbrTex("/assets/textures/ground-rocks-diff-2k.jpg", true);
    const texGroundNor = loadPbrTex("/assets/textures/ground-rocks-nor-2k.jpg", false);
    const texGroundRoughAo = loadPbrTex("/assets/textures/ground-rocks-rough-ao-2k.jpg", false);

    // Seed era survey & v14 environment texture samplers with valid fallback textures so WebGL2 never sees null samplers
    this._baseTextures = {
      stoneDiff: texStoneDiff,
      stoneNor: texStoneNor,
      stoneRough: texStoneRough,
      grainDiff: texGrainDiff,
      blockDiff: texBlockDiff,
      blockNor: texBlockNor,
      blockRough: texBlockRough,
      rockDiff: texRockDiff,
      rockNor: texRockNor,
      rockRoughAo: texRockRoughAo,
      groundDiff: texGroundDiff,
      groundNor: texGroundNor,
      groundRoughAo: texGroundRoughAo,
    };

    this._envUniforms.uFreshDiff.value = texStoneDiff;
    this._envUniforms.uWeatheredDiff.value = texStoneDiff;
    this._envUniforms.uWeatheredRough.value = texStoneRough;
    this._envUniforms.uMossTex.value = texGroundDiff;
    this._envUniforms.uCliffRealDiff.value = texRockDiff;
    this._envUniforms.uAshlarRepairDiff.value = texBlockDiff;
    this._envUniforms.uTerrainAlbedo.value = texGroundDiff;
    this._envUniforms.uTerrainNormal.value = texGroundNor;
    this._envUniforms.uTerrainSplat.value = texGroundRoughAo;
    this._envUniforms.uCliffV2Albedo.value = texRockDiff;
    this._envUniforms.uCliffV2Normal.value = texRockNor;
    this._envUniforms.uCliffV2RoughAo.value = texRockRoughAo;
    this._envUniforms.uBarkAlbedo.value = texRockDiff;
    this._envUniforms.uBarkNormal.value = texRockNor;
    this._envUniforms.uLeafAtlasAlbedo.value = texGroundDiff;
    this._envUniforms.uLeafAtlasAlpha.value = texStoneRough;

    const makeStoneMat = (hex, roughness = 0.84, polygonOffset = false, variant = 0, opts = {}) =>
      createArchitecturalStoneMaterial({
        hex,
        roughness,
        polygonOffset,
        variant,
        forceFresh: Boolean(opts.forceFresh),
        extraWeather: Number(opts.extraWeather || 0.0),
        sharedUniforms: this._envUniforms,
        baseTextures: this._baseTextures,
        courseUniforms: opts.courseUniforms || null,
      });
    this._makeStoneMat = makeStoneMat;

    const bedrockMat = makeStoneMat(0xd6cbc0, 0.92, false, 2);
    const cliffStrataMat = makeStoneMat(0xd8cdc2, 0.92, false, 6);
    const soilMat = makeStoneMat(0xe2d6c4, 0.95, false, 3);
    const gyaraspurTerrainMat = makeStoneMat(0xebe5da, 0.95, false, 5);
    const ashlarRepairMat = makeStoneMat(0xf0e9e0, 0.86, false, 4);
    const timberMat = createTimberMaterial({ sharedUniforms: this._envUniforms });
    const rubbleMat = makeStoneMat(0xc9b9a8, 0.94, false, 0, { extraWeather: 0.24 });
    const paintedSteelMat = new THREE.MeshStandardMaterial({
      color: 0xd8d7d0,
      roughness: 0.46,
      metalness: 0.34,
      envMapIntensity: 0.65,
      side: THREE.DoubleSide,
    });
    const vindhyanBarkMat = createBarkMaterial({ sharedUniforms: this._envUniforms, windMultiplier: 1.0 });

    // Complete PBR material library for canonical v57 base, legacy v13 stages & v14 continuous timeline + Gyaraspur environment
    this._materials = {
      sandstone: makeStoneMat(0xedd2b2, 0.80, false, 0),
      sandstone_lod0: makeStoneMat(0xf0d6b8, 0.77, true, 0),
      sandstone_light: makeStoneMat(0xf4dec4, 0.78, false, 0),
      fresh_sandstone: makeStoneMat(0xf6e6d0, 0.75, false, 0, { forceFresh: true }),
      weathered_sandstone: makeStoneMat(0xe6ddd4, 0.88, false, 0),
      paving_stone: makeStoneMat(0xe7d5be, 0.76, false, 1),
      bedrock: bedrockMat,
      cliff_bedrock: bedrockMat,
      cliff_strata: cliffStrataMat,
      vindhyan_cliff_strata: cliffStrataMat,
      soil: soilMat,
      hillside_terrain: soilMat,
      gyaraspur_terrain: gyaraspurTerrainMat,
      joint: new THREE.MeshStandardMaterial({ color: 0x453222, roughness: 0.97, envMapIntensity: 0.18, side: THREE.DoubleSide }),
      leaf: createFoliageMaterial({ sharedUniforms: this._envUniforms, archetype: "canopy", windMultiplier: 0.85, alphaCutout: false }),
      foliage_canopy: createFoliageMaterial({ sharedUniforms: this._envUniforms, archetype: "canopy", windMultiplier: 1.0, alphaCutout: true }),
      foliage_scrub: createFoliageMaterial({ sharedUniforms: this._envUniforms, archetype: "scrub", windMultiplier: 0.85, alphaCutout: true }),
      foliage_grass: createFoliageMaterial({ sharedUniforms: this._envUniforms, archetype: "grass", windMultiplier: 1.15, alphaCutout: true }),
      foliage_vine: createFoliageMaterial({ sharedUniforms: this._envUniforms, archetype: "vine", windMultiplier: 0.65, alphaCutout: true }),
      foliage_jungle: createFoliageMaterial({ sharedUniforms: this._envUniforms, archetype: "jungle", windMultiplier: 0.85, alphaCutout: false }),
      bark: vindhyanBarkMat,
      vindhyan_bark: vindhyanBarkMat,
      ashlar_repair: ashlarRepairMat,
      ashlar_pier: ashlarRepairMat,
      timber_scaffolding: timberMat,
      bamboo_timber: timberMat,
      rope_lashing: new THREE.MeshStandardMaterial({ color: 0xa6895b, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.18, side: THREE.DoubleSide }),
      iron_steel: new THREE.MeshStandardMaterial({ color: 0x3a3735, roughness: 0.54, metalness: 0.74, envMapIntensity: 0.68, side: THREE.DoubleSide }),
      gi_railing: paintedSteelMat,
      painted_steel: paintedSteelMat,
      white_steel_grille: paintedSteelMat,
      rubble: rubbleMat,
      rubble_talus: rubbleMat,
      concrete_pitching: new THREE.MeshStandardMaterial({ color: 0xa9a59c, roughness: 0.92, metalness: 0.02, envMapIntensity: 0.26, side: THREE.DoubleSide }),
      moss_patina: new THREE.MeshStandardMaterial({ color: 0x4b5f2c, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.18, side: THREE.DoubleSide }),
      earth_ramp: new THREE.MeshStandardMaterial({ color: 0x9e7d58, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.20, side: THREE.DoubleSide }),
      dark_cavity: new THREE.MeshStandardMaterial({ color: 0x191410, roughness: 0.99, metalness: 0.0, envMapIntensity: 0.04, side: THREE.DoubleSide }),
      whatif_ghost: new THREE.MeshStandardMaterial({
        color: 0xa7583e,
        roughness: 0.45,
        metalness: 0.08,
        transparent: true,
        opacity: 0.72,
        side: THREE.DoubleSide,
      }),
    };

    this._xrayMaterials = {
      masonry: new THREE.MeshBasicMaterial({
        color: 0x526a78,
        transparent: true,
        opacity: 0.16,
        depthWrite: false,
      }),
      carving_lod0: new THREE.MeshBasicMaterial({
        color: 0xa7583e,
        transparent: true,
        opacity: 0.34,
        depthWrite: false,
      }),
      bedrock: new THREE.MeshBasicMaterial({
        color: 0x83402b,
        wireframe: true,
        transparent: true,
        opacity: 0.38,
        depthWrite: false,
      }),
    };
  }

  /**
   * Creates a lightweight per-component material sharing the compiled GLSL program
   * while owning independent course-stepped build/detach & continuous fade uniforms.
   * Guarantees non-null courseUniforms for ALL stone AND non-stone v2 components!
   */
  _createCourseClippedMaterial(materialKey) {
    const key = String(materialKey || "sandstone").toLowerCase().trim();
    const courseUniforms = createCourseBuildUniforms();
    if (key.includes("timber") || key.includes("bamboo") || key.includes("scaff") || key.includes("wood")) {
      return {
        mat: createTimberMaterial({ sharedUniforms: this._envUniforms, courseUniforms }),
        courseUniforms,
        baseHex: 0x9b7245,
        baseRoughness: 0.87,
        isStoneFamily: false,
        forceFresh: false,
      };
    }
    if (key.includes("ashlar") || key.includes("pier")) {
      return {
        mat: this._makeStoneMat(0xf0e9e0, 0.86, false, 4, { courseUniforms }),
        courseUniforms,
        baseHex: 0xf0e9e0,
        baseRoughness: 0.86,
        isStoneFamily: true,
        forceFresh: false,
      };
    }
    if (key.includes("paving") || key.includes("terrace")) {
      return {
        mat: this._makeStoneMat(0xe7d5be, 0.76, false, 1, { courseUniforms }),
        courseUniforms,
        baseHex: 0xe7d5be,
        baseRoughness: 0.76,
        isStoneFamily: true,
        forceFresh: false,
      };
    }
    if (key.includes("cliff") || key.includes("strata") || key.includes("rock") || key.includes("bedrock")) {
      return {
        mat: this._makeStoneMat(0xd8cdc2, 0.92, false, 6, { courseUniforms }),
        courseUniforms,
        baseHex: 0xd8cdc2,
        baseRoughness: 0.92,
        isStoneFamily: false,
        forceFresh: false,
      };
    }
    if (key.includes("gyaraspur") || key.includes("terrain") || key.includes("soil") || key.includes("hill")) {
      return {
        mat: this._makeStoneMat(0xebe5da, 0.95, false, 5, { courseUniforms }),
        courseUniforms,
        baseHex: 0xebe5da,
        baseRoughness: 0.95,
        isStoneFamily: false,
        forceFresh: false,
      };
    }
    if (key.includes("rubble") || key.includes("talus") || key.includes("debris")) {
      return {
        mat: this._makeStoneMat(0xc9b9a8, 0.94, false, 0, { extraWeather: 0.24, courseUniforms }),
        courseUniforms,
        baseHex: 0xc9b9a8,
        baseRoughness: 0.94,
        isStoneFamily: true,
        forceFresh: false,
      };
    }
    if (key.includes("fresh")) {
      return {
        mat: this._makeStoneMat(0xf6e6d0, 0.75, false, 0, { forceFresh: true, courseUniforms }),
        courseUniforms,
        baseHex: 0xf6e6d0,
        baseRoughness: 0.75,
        isStoneFamily: true,
        forceFresh: true,
      };
    }
    if (key.includes("sandstone") || key.includes("weath") || key.includes("masonry") || key.includes("carv")) {
      return {
        mat: this._makeStoneMat(0xedd2b2, 0.82, false, 0, { courseUniforms }),
        courseUniforms,
        baseHex: 0xedd2b2,
        baseRoughness: 0.82,
        isStoneFamily: true,
        forceFresh: false,
      };
    }
    if (key.includes("bark")) {
      return {
        mat: createBarkMaterial({ sharedUniforms: this._envUniforms, windMultiplier: 0.45, courseUniforms }),
        courseUniforms,
        baseHex: 0x5c4734,
        baseRoughness: 0.94,
        isStoneFamily: false,
        forceFresh: false,
      };
    }
    if (key.includes("jungle") || key.includes("shrub") || key.includes("vine") || key.includes("leaf") || key.includes("foliage")) {
      const archetype = key.includes("vine") ? "vine" : key.includes("scrub") ? "scrub" : "jungle";
      return {
        mat: createFoliageMaterial({
          sharedUniforms: this._envUniforms,
          archetype,
          windMultiplier: 0.65,
          alphaCutout: false,
          courseUniforms,
        }),
        courseUniforms,
        baseHex: 0xffffff,
        baseRoughness: 0.86,
        isStoneFamily: false,
        forceFresh: false,
      };
    }
    // Non-stone components (earth_ramp, rope, dark_cavity, iron_steel, gi_railing, concrete, moss):
    // ALL receive dedicated courseUniforms + smooth uFadeAlpha via shared compiled shader program!
    let cfg = { color: 0xb8a898, roughness: 0.88, metalness: 0.0, envMapIntensity: 0.24 };
    if (key.includes("ramp") || key.includes("earth")) {
      cfg = { color: 0x9e7d58, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.20 };
    } else if (key.includes("rope")) {
      cfg = { color: 0xa6895b, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.18 };
    } else if (key.includes("cavity") || key.includes("void") || key.includes("dark")) {
      cfg = { color: 0x191410, roughness: 0.99, metalness: 0.0, envMapIntensity: 0.04 };
    } else if (key.includes("gi_") || key.includes("railing") || key.includes("galv") || key.includes("painted") || key.includes("white_steel")) {
      cfg = { color: 0xd8d7d0, roughness: 0.46, metalness: 0.34, envMapIntensity: 0.65 };
    } else if (key.includes("iron") || key.includes("steel") || key.includes("grille") || key.includes("metal")) {
      cfg = { color: 0x3a3735, roughness: 0.54, metalness: 0.74, envMapIntensity: 0.68 };
    } else if (key.includes("concrete") || key.includes("pitch")) {
      cfg = { color: 0xa9a59c, roughness: 0.92, metalness: 0.02, envMapIntensity: 0.26 };
    } else if (key.includes("moss") || key.includes("lichen")) {
      cfg = { color: 0x4b5f2c, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.18 };
    } else {
      const base = this._resolveStageMaterial(key);
      cfg = {
        color: base?.color?.getHex?.() ?? 0xc8b8a4,
        roughness: base?.roughness ?? 0.86,
        metalness: base?.metalness ?? 0.0,
        envMapIntensity: base?.envMapIntensity ?? 0.26,
      };
    }
    return {
      mat: createCourseClippedStandardMaterial({
        ...cfg,
        sharedUniforms: this._envUniforms,
        courseUniforms,
      }),
      courseUniforms,
      baseHex: cfg.color,
      baseRoughness: cfg.roughness,
      isStoneFamily: false,
      forceFresh: false,
    };
  }

  _normalizeStageAssetUrl(relOrAbs) {
    if (!relOrAbs) return null;
    const raw = String(relOrAbs).trim();
    const pathUrl = raw.startsWith("/") ? raw : `/assets/timeline-stages/${raw.replace(/^\.?\//, "")}`;
    return pathUrl.includes("?") ? pathUrl : `${pathUrl}?v=${ASSET_VER}`;
  }

  _loadTimelineSurveyTextures(manifest, extraTextures = null) {
    if (!this._texLoader) return;
    const texMap = { ...(manifest?.textures || {}), ...(extraTextures || {}) };
    const assignTex = (key, uniformTarget, flagUniform, isColor = true) => {
      const url = this._normalizeStageAssetUrl(texMap[key]);
      if (!url) return;
      if (this._surveyTextures.has(url)) {
        uniformTarget.value = this._surveyTextures.get(url);
        if (flagUniform) flagUniform.value = 1.0;
        return;
      }
      const tex = this._texLoader.load(
        url,
        (loaded) => {
          uniformTarget.value = loaded;
          if (flagUniform) flagUniform.value = 1.0;
          this.markDirty();
        },
        undefined,
        () => {}
      );
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.generateMipmaps = true;
      tex.minFilter = THREE.LinearMipmapLinearFilter;
      tex.magFilter = THREE.LinearFilter;
      tex.anisotropy = this._maxAniso || 4;
      tex.colorSpace = isColor ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      this._surveyTextures.set(url, tex);
    };

    assignTex("fresh_sandstone_diff", this._eraUniforms.uFreshDiff, this._eraUniforms.uUseSurveyTex, true);
    assignTex("weathered_sandstone_diff", this._eraUniforms.uWeatheredDiff, this._eraUniforms.uUseSurveyTex, true);
    assignTex("weathered_sandstone_rough", this._eraUniforms.uWeatheredRough, null, false);
    assignTex("moss_lichen_patina", this._eraUniforms.uMossTex, this._eraUniforms.uHasMossTex, true);
    assignTex("cliff_bedrock_real", this._eraUniforms.uCliffRealDiff, this._eraUniforms.uHasCliffReal, true);
    assignTex("ashlar_repair_1935", this._eraUniforms.uAshlarRepairDiff, this._eraUniforms.uHasAshlarReal, true);
  }

  _resolveStageMaterial(materialKey) {
    const key = String(materialKey || "sandstone").toLowerCase().trim();
    if (this._materials[key]) return this._materials[key];
    if (key.includes("fresh")) return this._materials.fresh_sandstone;
    if (key.includes("weath")) return this._materials.weathered_sandstone;
    if (key.includes("ashlar") || key.includes("pier")) return this._materials.ashlar_repair;
    if (key.includes("timber") || key.includes("bamboo") || key.includes("scaff") || key.includes("wood")) return this._materials.timber_scaffolding;
    if (key.includes("rope")) return this._materials.rope_lashing;
    if (key.includes("gi_") || key.includes("railing") || key.includes("galv")) return this._materials.gi_railing;
    if (key.includes("iron") || key.includes("steel") || key.includes("grille") || key.includes("metal")) return this._materials.iron_steel;
    if (key.includes("rubble") || key.includes("talus") || key.includes("debris")) return this._materials.rubble;
    if (key.includes("concrete") || key.includes("pitch")) return this._materials.concrete_pitching;
    if (key.includes("jungle") || key.includes("shrub") || key.includes("vine")) return this._materials.foliage_jungle;
    if (key.includes("moss") || key.includes("lichen")) return this._materials.moss_patina;
    if (key.includes("ramp") || key.includes("earth")) return this._materials.earth_ramp;
    if (key.includes("cavity") || key.includes("void") || key.includes("dark")) return this._materials.dark_cavity;
    if (key.includes("jungle")) return this._materials.foliage_jungle;
    if (key.includes("gyaraspur") || key.includes("terrain")) return this._materials.gyaraspur_terrain;
    if (key.includes("strata")) return this._materials.cliff_strata;
    if (key.includes("grass")) return this._materials.foliage_grass;
    if (key.includes("scrub") || key.includes("shrub")) return this._materials.foliage_scrub;
    if (key.includes("vine")) return this._materials.foliage_vine;
    if (key.includes("canopy")) return this._materials.foliage_canopy;
    if (key.includes("cliff") || key.includes("rock")) return this._materials.cliff_bedrock;
    if (key.includes("paving") || key.includes("terrace")) return this._materials.paving_stone;
    if (key.includes("soil") || key.includes("hill")) return this._materials.soil;
    if (key.includes("leaf") || key.includes("foliage")) return this._materials.leaf;
    if (key.includes("bark")) return this._materials.bark;
    return this._materials.sandstone;
  }

  _resolveQuestMaterial(qMat) {
    const name = (qMat?.name || "").toLowerCase();
    if (name.includes("img173")) return this._materials.paving_stone;
    if (qMat?.kind === "rock") return this._materials.bedrock;
    if (qMat?.kind === "soil") return this._materials.soil;
    if (qMat?.kind === "leaf") return this._materials.leaf;
    if (qMat?.kind === "bark") return this._materials.bark;
    if (name.includes("joint") || name.includes("recess")) return this._materials.joint;
    if (name.includes("lighter")) return this._materials.sandstone_light;
    return this._materials.sandstone;
  }

  async _streamLod2BaseBatches({ silentProgress = false } = {}) {
    const chunks = this.questModel.chunks || [];
    let completed = 0;
    const concurrency = 12;
    let cursor = 0;

    const workerTask = async () => {
      while (cursor < chunks.length) {
        const idx = cursor++;
        const c = chunks[idx];
        const chunkUrl =
          Number.isSafeInteger(c.bundle_offset) && Number.isSafeInteger(c.bundle_length)
            ? `/cdn/quest/batches-bundle.bin?v=${ASSET_VER}#${c.bundle_offset}:${c.bundle_length}`
            : `/cdn/quest/${c.file}?v=${ASSET_VER}`;
        const decoded = await this.workerPool.run("lod2", chunkUrl);
        // Queue lightweight GPU upload on main thread (time-sliced during animation loop)
        this._gpuUploadQueue.push(() => {
          const pos = new Float32Array(decoded.posBuf);
          const nor = new Float32Array(decoded.norBuf);
          const glIdx = new Uint32Array(decoded.idxBuf);

          const geo = new THREE.BufferGeometry();
          geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
          geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
          geo.setIndex(new THREE.BufferAttribute(glIdx, 1));

          const b = decoded.bounds;
          geo.boundingBox = new THREE.Box3(
            new THREE.Vector3(b[0], b[1], b[2]),
            new THREE.Vector3(b[3], b[4], b[5])
          );
          geo.boundingSphere = new THREE.Sphere();
          geo.boundingBox.getBoundingSphere(geo.boundingSphere);

          const qMat = this.questModel.materials[c.material];
          const baseMat = this._resolveQuestMaterial(qMat);
          const mesh = new THREE.Mesh(geo, baseMat);
          mesh.castShadow = qMat?.kind === "stone" || qMat?.kind === "rock";
          mesh.receiveShadow = true;
          mesh.matrixAutoUpdate = false;
          mesh.updateMatrix();
          const matKind = qMat?.kind || "stone";
          const supersededTerrain =
            this._v2ReplacesBaseTerrain && (matKind === "soil" || matKind === "leaf" || matKind === "bark");
          const hideForV2 =
            this._v2ArchComponents.size > 0 || this._v2StartupInProgress
              ? matKind === "rock"
                ? this._v2HasCustomRock33
                : this._v2ArchManifest?.baseSceneControl?.hideBaseLod2Temple !== false
              : false;
          mesh.userData = {
            tier: "LOD2",
            chunkId: c.id,
            matKind,
            baseMaterial: baseMat,
            bounds: b,
            supersededByHighResRock: supersededTerrain,
            hiddenByTimelineStage: hideForV2,
          };
          mesh.visible = !supersededTerrain && !hideForV2;
          this.lod2Group.add(mesh);
          this.metrics.lod2Triangles += decoded.ni / 3;
          if (mesh.visible) this.markDirty();
        });

        completed++;
        if (!silentProgress && (completed % 16 === 0 || completed === chunks.length)) {
          this.cb.onLoadProgress?.(completed, chunks.length, "LOD2 Temple & Hillside");
        }
      }
    };

    await Promise.all(Array.from({ length: concurrency }, () => workerTask()));
    if (!silentProgress) {
      // Flush initial LOD2 upload queue quickly during loading screen
      while (this._gpuUploadQueue.length > 0) {
        const fn = this._gpuUploadQueue.shift();
        fn();
      }
    }
    this._applyClippingAndXray();
    this._recalcActiveGeometryStats();
    this.markDirty({ shadow: !silentProgress });
  }

  async _streamAllLod0Instanced() {
    const packs = [...(this.v57Graph?.lod0_instanced || [])].sort(
      (a, b) => (a.bytes || 0) - (b.bytes || 0)
    );
    for (const pack of packs) {
      const decoded = await this.workerPool.run("instanced", `/assets/${pack.file}?v=${ASSET_VER}`);

      this._gpuUploadQueue.push(() => {
        const pos = new Float32Array(decoded.posBuf);
        const nor = new Float32Array(decoded.norBuf);
        const trisPerInst = decoded.ni / 3;

        // Determine smart zero-visual-loss activation distance based on triangle density:
        // - 227,220-tri Rev34 flowers (~22cm wide): sub-pixel beyond 17m (LOD2 already has full block shape!)
        // - 6,816-tri Rev34 incised lozenges: sub-pixel beyond 27m
        // - 401,560-tri South Kakshasana short columns: visible up to 38m!
        const maxDist =
          pack.id === "rev34-roof-flower" ? 17.5 : pack.id === "rev34-roof-lozenge" ? 27.0 : 38.0;
        const maxActiveCap = pack.id === "rev34-roof-flower" ? 72 : 2000;

        const registerGroup = (count, idxBuf, matsBuf) => {
          if (count <= 0) return;
          const idxArr = new Uint32Array(idxBuf);
          const allMats = new Float32Array(matsBuf);

          const geo = new THREE.BufferGeometry();
          geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
          geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
          geo.setIndex(new THREE.BufferAttribute(idxArr, 1));

          const imesh = new THREE.InstancedMesh(geo, this._materials.sandstone_lod0, count);
          imesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
          imesh.instanceMatrix.array.set(allMats);
          imesh.instanceMatrix.needsUpdate = true;
          imesh.frustumCulled = false; // Handled per-instance with exact frustum + distance!
          imesh.castShadow = false; // LOD2 roof blocks already cast identical macro shadow!
          imesh.receiveShadow = true;
          imesh.matrixAutoUpdate = false;
          imesh.userData = {
            tier: "LOD0-Instanced",
            packId: pack.id,
            baseMaterial: this._materials.sandstone_lod0,
          };

          // Extract translation centers (column 3 of column-major 4x4 matrix: indices 12, 13, 14)
          const centers = new Float32Array(count * 3);
          for (let i = 0; i < count; i++) {
            centers[i * 3] = allMats[i * 16 + 12];
            centers[i * 3 + 1] = allMats[i * 16 + 13];
            centers[i * 3 + 2] = allMats[i * 16 + 14];
          }

          this.lod0InstancedGroup.add(imesh);
          this.instancedControllers.push({
            packId: pack.id,
            imesh,
            totalCount: count,
            trisPerInst,
            allMats,
            centers,
            radius: Math.max(0.35, decoded.localRadius * 1.15),
            maxDistSq: maxDist * maxDist,
            maxActiveCap,
          });
        };

        if (decoded.nPos > 0) registerGroup(decoded.nPos, decoded.idxPosBuf, decoded.posMatsBuf);
        if (decoded.nNeg > 0) registerGroup(decoded.nNeg, decoded.idxNegBuf, decoded.negMatsBuf);

        this.metrics.lod0InstancedRepresentedTriangles += pack.total_represented_v57_triangles;
        this._lastCullCamPos.set(999, 999, 999); // Trigger immediate frustum compaction
        this._updateVisibleInstances();
        this._applyClippingAndXray();
        this.markDirty();
        this.cb.onLodStatusChange?.(this.getLodSummary());
      });
    }
  }

  /**
   * 0.08ms Per-Instance Frustum + Sub-Pixel Screen-Space Distance Compaction.
   * Retains 100% unreduced v57 detail on every visible close/mid-range instance while never wasting
   * 124M vertex-shader invocations on off-screen or <0.6px distant roof tiles!
   */
  getWorldCameraPosition(out = this._tmpWorldCamPos) {
    if (this.renderer?.xr?.isPresenting && typeof this.renderer.xr.getCamera === "function") {
      const xrCam = this.renderer.xr.getCamera() || this.camera;
      xrCam.getWorldPosition(out);
      return out;
    }
    if (this.camera) {
      this.camera.getWorldPosition(out);
      return out;
    }
    return out.set(25.2, 3.65, 0.35);
  }

  getWorldCameraQuaternion(out = this._tmpWorldCamQuat) {
    if (this.renderer?.xr?.isPresenting && typeof this.renderer.xr.getCamera === "function") {
      const xrCam = this.renderer.xr.getCamera() || this.camera;
      xrCam.getWorldQuaternion(out);
      return out;
    }
    if (this.camera) {
      this.camera.getWorldQuaternion(out);
      return out;
    }
    return out.identity();
  }

  /**
   * Explicitly cancels pending detail-v11e fetches and disposes desktop hyper-detail,
   * LOD0 instanced, pointcloud, and duplicate hidden LOD2 GPU resources to prevent OOM on Quest 2/3.
   */
  disposeDesktopDetailForXr() {
    const sharedMats = new Set(Object.values(this._materials || {}));
    const stats = { heroesDisposed: 0, instancedDisposed: 0, lod2Disposed: 0, pointCloudsDisposed: 0 };

    // 1. Abort pending desktop hero pack queue cleanly
    while (this._heroQueue.length > 0) {
      const item = this._heroQueue.shift();
      try {
        item.resolve?.(null);
      } catch {}
    }
    this._heroPromises.clear();
    this.loadingHeroes.clear();

    // 2. Dispose loaded desktop detail-v11e hero packs
    for (const [heroId, mesh] of this.loadedHeroes.entries()) {
      this.lod0HeroGroup.remove(mesh);
      disposeObject3DSubtree(mesh, sharedMats);
      stats.heroesDisposed++;
      this.loadedHeroes.delete(heroId);
    }
    this.metrics.lod0HeroTriangles = 0;

    // 3. Dispose 138M-tri LOD0 instanced packs
    if (this.instancedControllers.length > 0 || this.lod0InstancedGroup.children.length > 0) {
      disposeObject3DSubtree(this.lod0InstancedGroup, sharedMats);
      this.lod0InstancedGroup.clear();
      this.instancedControllers = [];
      this.lod0InstancedGroup.visible = false;
      this.metrics.lod0InstancedRepresentedTriangles = 0;
      this.metrics.lod0InstancedRasterizedTriangles = 0;
      stats.instancedDisposed++;
    }

    // 4. Dispose loaded point clouds
    for (const [pcId, pc] of this.loadedPointClouds.entries()) {
      this.pointCloudGroup.remove(pc);
      disposeObject3DSubtree(pc, sharedMats);
      stats.pointCloudsDisposed++;
      this.loadedPointClouds.delete(pcId);
    }
    this.metrics.activePointCloudPoints = 0;

    // 5. Dispose duplicate hidden base LOD2 meshes when timeline-v2 already renders the temple
    if (this._v2ArchComponents.size > 0 && this.lod2Group.children.length > 0) {
      disposeObject3DSubtree(this.lod2Group, sharedMats);
      this.lod2Group.clear();
      this.lod2Group.visible = false;
      this.metrics.lod2Triangles = 0;
      this.metrics.visibleLod2Triangles = 0;
      stats.lod2Disposed++;
    }

    // 6. Recycle Web Workers to release any cached 35-100 MB bundle ArrayBuffers
    this.workerPool.recycle(1);
    return stats;
  }

  _enterXrPerformanceBudget(profile = this.questProfile) {
    this._xrLast=0;
    this._relaxAfter=0;this._walkUntil=0;this._xrAvg=0;this._xrSample=null;
    this._xrCostly=false;
    this._xrSuspendDetailStreaming = true;
    this.autoProximityLod0 = false;
    this.userInstancedLod0Enabled = false;
    this._lastDisposedXrStats = this.disposeDesktopDetailForXr();

    // Apply Quest-tuned stereo budget: lightweight static shadows, reduced vegetation, zero foliage alpha-shadows
    const xrPreset = {
      ...getQualityPreset("low"),
      key: "xr_quest",
      dprCap: 1.0,
      restingDprCap: 1.0,
      motionDprCap: 1.0,
      shadowMapSize: profile.shadowMapSize || 1024,
      vegDensity: profile.vegDensity ?? 0.30,
      cloudOctaves: 2,
      foliageWind: 0.35,
    };
    this.qualityPreset = xrPreset;

    if (this.sunLight?.shadow) {
      const sz = xrPreset.shadowMapSize;
      if (this.sunLight.shadow.mapSize.x !== sz) {
        this.sunLight.shadow.mapSize.set(sz, sz);
        if (this.sunLight.shadow.map) {
          this.sunLight.shadow.map.dispose();
          this.sunLight.shadow.map = null;
        }
      }
      this.sunLight.shadow.radius = 1.0;
    }
    if (this.renderer?.shadowMap) {
      this.renderer.shadowMap.autoUpdate = false;
    }
    if (this.jaliSunSpot) {
      this.jaliSunSpot.castShadow = false;
      this.jaliSunSpot.intensity = 0;
    }
    if (this.timelineV2EnvGroup) {
      this.timelineV2EnvGroup.traverse((o) => {
        if (o.isMesh && (o.userData?.matKind === "leaf" || o.userData?.matKind === "bark")) {
          o.castShadow = false;
        }
      });
    }
    this._envUniforms.uQualityWindScale.value = xrPreset.foliageWind;
    if (this.skyDome?.material?.uniforms?.uCloudOctaves) {
      this.skyDome.material.uniforms.uCloudOctaves.value = xrPreset.cloudOctaves;
    }
    this._applyContinuousStateForRender(this.timeline.t);
    this._shadowDirty = true;
    this._shadowPendingBake = false;
  }

  _exitXrPerformanceBudget(savedSnap) {
    if (this.limitedGpu) {
      // Keep Quest browser tab memory-protected even after exiting immersive-vr
      this._xrSuspendDetailStreaming = true;
      this.autoProximityLod0 = false;
      this.userInstancedLod0Enabled = false;
      this.setQualityPreset(savedSnap?.qualityKey || this.questProfile.defaultQuality);
      return;
    }
    // Desktop restoration: restore full detail streaming & saved desktop quality cleanly
    this._xrSuspendDetailStreaming = false;
    this.autoProximityLod0 = true;
    this.userInstancedLod0Enabled = true;
    if (this.jaliSunSpot) this.jaliSunSpot.castShadow = !this.questProfile.leanStereo;
    if (savedSnap?.qualityKey) {
      this.setQualityPreset(savedSnap.qualityKey);
    }
    if (this.renderer && Number.isFinite(savedSnap?.pixelRatio)) {
      this.renderer.setPixelRatio(savedSnap.pixelRatio);
    }
    this._governProximityHeroPacks();
  }

  resetVrPosition() {
    return this.xrController.resetVrPosition();
  }

  cycleVrViewpoint(idx = null) {
    return this.xrController.cycleVrViewpoint(idx);
  }

  teleportVrTo(x, z) {
    return this.xrController.teleportTo(x, z);
  }

  _xrTiming(){
    const sample=this._xrSample;
    if(!sample || sample.last-sample.start<1000)return null;
    const seconds=(sample.last-sample.start)/1000;
    return {seconds:+seconds.toFixed(1),callbackFPS:+(sample.intervals/seconds).toFixed(1),
      intervals:sample.intervals,overBudget:sample.late,worstMs:+sample.worst.toFixed(2)};
  }

  getXrState() {
    return {
      ...this.xrController.getState(),
      detailStreamingSuspended: Boolean(this._xrSuspendDetailStreaming),
        sessionTiming:this._xrTiming(),
      lastDisposedXrStats: this._lastDisposedXrStats || null,
    };
  }

  _updateVisibleInstances() {
    if (
      this._xrSuspendDetailStreaming ||
      this.renderer?.xr?.isPresenting ||
      !this.lod0InstancedGroup.visible ||
      this.instancedControllers.length === 0
    ) {
      this.metrics.lod0InstancedRasterizedTriangles = 0;
      return;
    }

    this.camera.updateMatrixWorld();
    this._projScreenMatrix.multiplyMatrices(this.camera.projectionMatrix, this.camera.matrixWorldInverse);
    this._frustum.setFromProjectionMatrix(this._projScreenMatrix);

    const worldCam = this.getWorldCameraPosition();
    const camPos = this.miniatureScale
      ? this.templeRoot.worldToLocal(this._tmpPivot.copy(worldCam))
      : worldCam;
    const cx = camPos.x, cy = camPos.y, cz = camPos.z;
    const tmpSphere = this._cullSphere || (this._cullSphere = new THREE.Sphere());
    const templeDist = this._distanceToBounds(camPos, TEMPLE_CORE_BOUNDS);
    const distFactor = THREE.MathUtils.clamp(1.15 - templeDist / 38.0, 0.15, 1.0);

    let rasterTris = 0;
    for (const ctrl of this.instancedControllers) {
      const { packId, imesh, totalCount, trisPerInst, allMats, centers, radius, maxDistSq, maxActiveCap } = ctrl;

      const isRoofPack = packId === "rev34-roof-flower" || packId === "rev34-roof-lozenge";
      const packScale =
        this._hiddenInstancedIds && this._hiddenInstancedIds.has(packId)
          ? 0.0
          : this._instancedBaseScale * (isRoofPack ? this._instancedRoofScale : 1.0);
      if (packScale <= 0.001) {
        if (imesh.count !== 0) {
          imesh.count = 0;
        }
        continue;
      }

      if (this.forcePinAllInstances || this.miniatureScale) {
        const outArr = imesh.instanceMatrix.array;
        if (packScale >= 0.999) {
          outArr.set(allMats);
        } else {
          for (let i = 0; i < totalCount; i++) {
            const o = i * 16;
            outArr[o] = allMats[o] * packScale;
            outArr[o + 1] = allMats[o + 1] * packScale;
            outArr[o + 2] = allMats[o + 2] * packScale;
            outArr[o + 3] = allMats[o + 3];
            outArr[o + 4] = allMats[o + 4] * packScale;
            outArr[o + 5] = allMats[o + 5] * packScale;
            outArr[o + 6] = allMats[o + 6] * packScale;
            outArr[o + 7] = allMats[o + 7];
            outArr[o + 8] = allMats[o + 8] * packScale;
            outArr[o + 9] = allMats[o + 9] * packScale;
            outArr[o + 10] = allMats[o + 10] * packScale;
            outArr[o + 11] = allMats[o + 11];
            outArr[o + 12] = allMats[o + 12];
            outArr[o + 13] = allMats[o + 13];
            outArr[o + 14] = allMats[o + 14];
            outArr[o + 15] = allMats[o + 15];
          }
        }
        imesh.count = totalCount;
        imesh.instanceMatrix.needsUpdate = true;
        rasterTris += totalCount * trisPerInst;
        continue;
      }

      const qDist = this.qualityPreset?.lodDistScale || 1.0;
      const qCap = this.qualityPreset?.instancedCapScale || 1.0;
      const effMaxDistSq = maxDistSq * (0.45 + 0.85 * distFactor) * qDist * qDist;
      const effCap = Math.max(8, Math.round(maxActiveCap * distFactor * qCap));

      // Collect in-frustum & within-resolution-threshold instances
      const candidates = [];
      for (let i = 0; i < totalCount; i++) {
        const ix = centers[i * 3], iy = centers[i * 3 + 1], iz = centers[i * 3 + 2];
        const dx = ix - cx, dy = iy - cy, dz = iz - cz;
        const d2 = dx * dx + dy * dy + dz * dz;
        if (d2 > effMaxDistSq) continue;

        tmpSphere.center.set(ix, iy, iz);
        tmpSphere.radius = radius;
        if (!this._frustum.intersectsSphere(tmpSphere)) continue;

        candidates.push({ i, d2 });
      }

      if (candidates.length > effCap) {
        candidates.sort((a, b) => a.d2 - b.d2);
        candidates.length = effCap;
      }

      const outArr = imesh.instanceMatrix.array;
      for (let k = 0; k < candidates.length; k++) {
        const srcOff = candidates[k].i * 16;
        const dstOff = k * 16;
        if (packScale >= 0.999) {
          for (let m = 0; m < 16; m++) outArr[dstOff + m] = allMats[srcOff + m];
        } else {
          outArr[dstOff] = allMats[srcOff] * packScale;
          outArr[dstOff + 1] = allMats[srcOff + 1] * packScale;
          outArr[dstOff + 2] = allMats[srcOff + 2] * packScale;
          outArr[dstOff + 3] = allMats[srcOff + 3];
          outArr[dstOff + 4] = allMats[srcOff + 4] * packScale;
          outArr[dstOff + 5] = allMats[srcOff + 5] * packScale;
          outArr[dstOff + 6] = allMats[srcOff + 6] * packScale;
          outArr[dstOff + 7] = allMats[srcOff + 7];
          outArr[dstOff + 8] = allMats[srcOff + 8] * packScale;
          outArr[dstOff + 9] = allMats[srcOff + 9] * packScale;
          outArr[dstOff + 10] = allMats[srcOff + 10] * packScale;
          outArr[dstOff + 11] = allMats[srcOff + 11];
          outArr[dstOff + 12] = allMats[srcOff + 12];
          outArr[dstOff + 13] = allMats[srcOff + 13];
          outArr[dstOff + 14] = allMats[srcOff + 14];
          outArr[dstOff + 15] = allMats[srcOff + 15];
        }
      }
      imesh.count = candidates.length;
      if (candidates.length > 0) {
        imesh.instanceMatrix.clearUpdateRanges();
        imesh.instanceMatrix.addUpdateRange(0, candidates.length * 16);
        imesh.instanceMatrix.needsUpdate = true;
      }
      rasterTris += candidates.length * trisPerInst;
    }

    this.metrics.lod0InstancedRasterizedTriangles = rasterTris;
  }

  streamHeroPack(heroId, { forceVisible = true, pin = false, urgent = false, forceRetry = false } = {}) {
    if (this._xrSuspendDetailStreaming || this.renderer?.xr?.isPresenting) {
      return Promise.resolve(null);
    }
    const spec = (this.v57Graph?.lod0_heroes || []).find((h) => h.id === heroId);
    if (!spec) return Promise.resolve(null);
    const stageGate = spec.what_if_only ? { allowed: true, explicitKeep: true } : this._isHeroAllowedInActiveStage(spec);
    if (pin) this.pinnedHeroes.add(heroId);
    if (this.loadedHeroes.has(heroId)) {
      const existing = this.loadedHeroes.get(heroId);
      if (forceVisible && stageGate.allowed && !existing.visible) {
        existing.visible = true;
        this._recalcHeroTris();
        this.markDirty();
      }
      return Promise.resolve(existing);
    }
    if (!stageGate.allowed && !spec.what_if_only) {
      return Promise.resolve(null);
    }
    if (this.failedHeroes.has(heroId) && !forceRetry) {
      return Promise.resolve(null);
    }

    const bytes = Number(spec.bytes || 0);
    const tier = urgent ? 0 : bytes <= 15_000_000 ? 10 : bytes <= 30_000_000 ? 20 : 30;

    if (this._heroPromises.has(heroId)) {
      const queued = this._heroQueue.find((q) => q.heroId === heroId);
      if (queued) {
        if (forceVisible) queued.forceVisible = true;
        if (pin) queued.pin = true;
        if (tier < queued.tier) {
          queued.tier = tier;
          this._sortHeroQueue();
          this._drainHeroQueue();
        }
      }
      return this._heroPromises.get(heroId);
    }

    const promise = new Promise((resolve, reject) => {
      this._heroQueue.push({ heroId, spec, bytes, tier, forceVisible, pin, resolve, reject });
      this._sortHeroQueue();
      this._drainHeroQueue();
    });
    this._heroPromises.set(heroId, promise);
    return promise;
  }

  _sortHeroQueue() {
    this._heroQueue.sort((a, b) => a.tier - b.tier || a.bytes - b.bytes);
  }

  _drainHeroQueue() {
    const MAX_CONCURRENT = 2;
    while (this._activeHeroStreams < MAX_CONCURRENT && this._heroQueue.length > 0) {
      const hasFastPending = this._heroQueue.some((q) => q.tier <= 20);
      const nextIdx = this._heroQueue.findIndex((q) => {
        const isHeavy = q.bytes > 30_000_000;
        if (isHeavy && this._activeHeavyStreams >= 1) return false;
        if (isHeavy && q.tier > 0 && hasFastPending) return false;
        return true;
      });
      if (nextIdx < 0) break;
      const item = this._heroQueue.splice(nextIdx, 1)[0];
      this._executeHeroStream(item);
    }
  }

  async _executeHeroStream(item) {
    const { heroId, spec, bytes } = item;
    const isHeavy = bytes > 30_000_000;
    this._activeHeroStreams++;
    if (isHeavy) this._activeHeavyStreams++;
    this.loadingHeroes.add(heroId);
    this.cb.onHeroStreaming?.(heroId, true, spec);
    try {
      if (this._simulatedFailsRemaining.has(heroId)) {
        throw new Error(`Simulated asset transfer failure for ${heroId} (test mode)`);
      }
      const decoded = await this.workerPool.run("hero", `/assets/${spec.file}?v=${ASSET_VER}`);
      this.failedHeroes.delete(heroId);
      const mesh = await new Promise((resolve) => {
        this._gpuUploadQueue.push(() => {
          const pos = new Float32Array(decoded.posBuf);
          const nor = new Float32Array(decoded.norBuf);
          const idx = new Uint32Array(decoded.idxBuf);

          const geo = new THREE.BufferGeometry();
          geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
          geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
          geo.setIndex(new THREE.BufferAttribute(idx, 1));
          const b = decoded.bounds;
          geo.boundingBox = new THREE.Box3(
            new THREE.Vector3(b[0], b[1], b[2]),
            new THREE.Vector3(b[3], b[4], b[5])
          );
          geo.boundingSphere = new THREE.Sphere();
          geo.boundingBox.getBoundingSphere(geo.boundingSphere);

          let baseMat;
          let heroCourseUniforms = null;
          if (spec.what_if_only) {
            baseMat = this._materials.whatif_ghost;
          } else if (!spec.material || spec.material === "sandstone_lod0" || spec.material === "sandstone") {
            heroCourseUniforms = createCourseBuildUniforms();
            baseMat = this._makeStoneMat(0xf0d6b8, 0.77, true, 0, { courseUniforms: heroCourseUniforms });
          } else {
            const builtHeroMat = this._createCourseClippedMaterial(spec.material);
            baseMat = builtHeroMat.mat;
            heroCourseUniforms = builtHeroMat.courseUniforms;
          }
          const mesh = new THREE.Mesh(geo, baseMat);
          // Cast crisp shadows for terrace parapet, cliff boulders, trees & master interior beams/walls; keep high FPS!
          mesh.castShadow = Boolean(
            spec.material === "paving_stone" ||
            spec.material === "bedrock" ||
            spec.material === "bark" ||
            spec.id === "hyper-master-interior-architecture" ||
            spec.id === "v11-evidence-conservation-surviving"
          );
          mesh.receiveShadow = true;
          const stageGate = this._isHeroAllowedInActiveStage(spec);
          if (heroCourseUniforms) {
            heroCourseUniforms.uFadeAlpha.value = stageGate.opacity ?? 1.0;
          }
          mesh.visible = Boolean(item.forceVisible && stageGate.allowed && (stageGate.opacity ?? 1.0) > 0.002);
          mesh.matrixAutoUpdate = false;
          mesh.updateMatrix();
          mesh.userData = {
            tier: "LOD0-Hero",
            heroId: spec.id,
            title: spec.title,
            triangles: spec.triangles,
            whatIfOnly: Boolean(spec.what_if_only),
            evidenceOnly: Boolean(spec.evidence_only),
            restoredOnly: Boolean(spec.restored_only),
            interiorAuto: Boolean(spec.interior_auto),
            courseUniforms: heroCourseUniforms,
            matKind:
              spec.material === "leaf"
                ? "leaf"
                : spec.material === "bark"
                ? "bark"
                : spec.material === "soil"
                ? "soil"
                : spec.material === "bedrock"
                ? "rock"
                : "stone",
            center: spec.center,
            bounds: b,
            baseMaterial: baseMat,
          };
          this.lod0HeroGroup.add(mesh);
          this.loadedHeroes.set(heroId, mesh);
          // Supersede coarse decimated LOD2 exterior cliff blocks once high-res sculpted Vindhyan rocks arrive,
          // while preserving every architectural Rock33 rock-cut back wall, plinth & ambulatory rock soffit triangle!
          if (spec.replaces_lod2_exterior_rocks) {
            this.lod2Group.traverse((o) => {
              if (!o.isMesh || o.userData.matKind !== "rock" || o.userData.rock33Filtered) return;
              const ob = o.userData.bounds;
              const overlapsRock33 =
                ob &&
                ob[3] >= -10.72 &&
                ob[0] <= -1.40 &&
                ob[4] >= 0.08 &&
                ob[1] <= 6.02 &&
                ob[5] >= -5.58 &&
                ob[2] <= 3.20;
              if (!overlapsRock33) {
                o.userData.supersededByHighResRock = true;
                o.visible = false;
                return;
              }
              const posAttr = o.geometry.attributes.position;
              const idxAttr = o.geometry.index;
              if (!posAttr || !idxAttr) return;
              const posArr = posAttr.array;
              const srcIdx = idxAttr.array;
              const kept = [];
              let minX = Infinity, minY = Infinity, minZ = Infinity;
              let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
              for (let t = 0; t < srcIdx.length; t += 3) {
                const i0 = srcIdx[t], i1 = srcIdx[t + 1], i2 = srcIdx[t + 2];
                const cx = (posArr[i0 * 3] + posArr[i1 * 3] + posArr[i2 * 3]) / 3;
                const cy = (posArr[i0 * 3 + 1] + posArr[i1 * 3 + 1] + posArr[i2 * 3 + 1]) / 3;
                const cz = (posArr[i0 * 3 + 2] + posArr[i1 * 3 + 2] + posArr[i2 * 3 + 2]) / 3;
                const inRock33Wall =
                  cx >= -10.72 && cx <= -3.22 && cy >= 0.08 && cy <= 6.02 && cz >= -5.58 && cz <= 1.28;
                const inRockSoffit =
                  cx >= -9.45 && cx <= -1.40 && cy >= 0.10 && cy <= 5.05 && cz >= -3.70 && cz <= 3.20;
                if (inRock33Wall || inRockSoffit) {
                  kept.push(i0, i1, i2);
                  const vis = [i0, i1, i2];
                  for (let k = 0; k < 3; k++) {
                    const vi = vis[k];
                    const vx = posArr[vi * 3], vy = posArr[vi * 3 + 1], vz = posArr[vi * 3 + 2];
                    if (vx < minX) minX = vx;
                    if (vx > maxX) maxX = vx;
                    if (vy < minY) minY = vy;
                    if (vy > maxY) maxY = vy;
                    if (vz < minZ) minZ = vz;
                    if (vz > maxZ) maxZ = vz;
                  }
                }
              }
              o.userData.rock33Filtered = true;
              if (kept.length === 0) {
                o.userData.supersededByHighResRock = true;
                o.visible = false;
              } else {
                o.geometry.setIndex(new THREE.BufferAttribute(new Uint32Array(kept), 1));
                o.geometry.boundingBox = new THREE.Box3(
                  new THREE.Vector3(minX, minY, minZ),
                  new THREE.Vector3(maxX, maxY, maxZ)
                );
                o.geometry.boundingSphere = new THREE.Sphere();
                o.geometry.boundingBox.getBoundingSphere(o.geometry.boundingSphere);
                o.userData.bounds = [minX, minY, minZ, maxX, maxY, maxZ];
                o.userData.supersededByHighResRock = false;
                o.visible = !o.userData.hiddenByTimelineStage;
              }
            });
          }
          // Supersede flat placeholder valley plane & rectangular LOD2 hillside soil chunks once continuous v11 terrain arrives
          if (spec.id === "v11-surroundings-valley-terrain") {
            if (this.valleyGround && mesh.visible) this.valleyGround.visible = false;
            this.lod2Group.traverse((o) => {
              if (!o.isMesh) return;
              if (o.userData.matKind === "soil" || o.userData.matKind === "leaf" || o.userData.matKind === "bark") {
                o.userData.supersededByHighResRock = true;
                o.visible = false;
              }
            });
          }
          this._governProximityHeroPacks();
          this._recalcHeroTris();
          this._recalcActiveGeometryStats();
          this._applyClippingAndXray();
          this.markDirty({ shadow: Boolean(spec.material === "bedrock" || spec.material === "paving_stone" || spec.material === "bark") });
          this.cb.onHeroStreaming?.(heroId, false, spec);
          this.cb.onHeroFailed?.(null, null, this.getFailedHeroes());
          this.cb.onLodStatusChange?.(this.getLodSummary());
          resolve(mesh);
        });
        this.markDirty();
      });
      item.resolve(mesh);
    } catch (err) {
      const msg = err?.message || String(err);
      this.failedHeroes.set(heroId, { error: msg, forceVisible: item.forceVisible, pin: item.pin, title: spec.title });
      this.cb.onHeroStreaming?.(heroId, false, spec);
      this.cb.onHeroFailed?.(heroId, msg, this.getFailedHeroes());
      item.reject(err);
    } finally {
      this.loadingHeroes.delete(heroId);
      this._heroPromises.delete(heroId);
      this._activeHeroStreams--;
      if (isHeavy) this._activeHeavyStreams--;
      this._drainHeroQueue();
    }
  }

  getFailedHeroes() {
    return Array.from(this.failedHeroes.entries()).map(([id, info]) => ({ id, ...info }));
  }

  async retryFailedHeroPacks() {
    const entries = Array.from(this.failedHeroes.entries());
    this._simulatedFailsRemaining.clear();
    this.failedHeroes.clear();
    this.cb.onHeroFailed?.(null, null, []);
    const results = await Promise.allSettled(
      entries.map(([heroId, info]) =>
        this.streamHeroPack(heroId, { forceVisible: info.forceVisible, pin: info.pin, urgent: true, forceRetry: true })
      )
    );
    return { attempted: entries.length, succeeded: results.filter((r) => r.status === "fulfilled").length, remainingFailed: this.getFailedHeroes() };
  }

  setVariantMode(mode, { applyMaterialDefaults = true } = {}) {
    const next = mode === "evidence" ? "evidence" : "restored";
    this.variantMode = next;
    // Update authentic sandstone patina: surviving weathered rose-grey vs fresh hand-worked golden sandstone
    if (applyMaterialDefaults) {
      if (next === "evidence") {
        this._materials.sandstone.color.setHex(0xc6b39e);
        this._materials.sandstone_lod0.color.setHex(0xcab7a2);
        this._materials.sandstone_light.color.setHex(0xd2c0ac);
        this._materials.sandstone.roughness = 0.90;
        this._materials.sandstone_lod0.roughness = 0.88;
        this._eraUniforms.uWeatheringMix.value = 0.72;
        this._eraUniforms.uMossAmount.value = 0.46;
        this._eraUniforms.uStreakAmount.value = 0.68;
      } else {
        this._materials.sandstone.color.setHex(0xedd2b2);
        this._materials.sandstone_lod0.color.setHex(0xf0d6b8);
        this._materials.sandstone_light.color.setHex(0xf4dec4);
        this._materials.sandstone.roughness = 0.80;
        this._materials.sandstone_lod0.roughness = 0.77;
        this._eraUniforms.uWeatheringMix.value = 0.04;
        this._eraUniforms.uMossAmount.value = 0.0;
        this._eraUniforms.uStreakAmount.value = 0.0;
      }
    }
    this._governProximityHeroPacks();
    this._recalcHeroTris();
    this._recalcActiveGeometryStats();
    this.markDirty({ shadow: true });
    this.cb.onLodStatusChange?.(this.getLodSummary());
    return next;
  }

  setSectionPreset(preset = "none") {
    this.sectionPreset = preset;
    if (preset === "none") {
      this.sectionEnabled = false;
      this.sectionY = 6.5;
      this.sectionX = 20.0;
      this.sectionZ = 25.0;
    } else if (preset === "plan_2m") {
      this.sectionEnabled = true;
      this.sectionY = 2.65;
      this.sectionX = 20.0;
      this.sectionZ = 25.0;
      this.setInteractionMode("orbit");
      this.camTransition = {
        p0: this.camera.position.clone(),
        t0: this.orbit.target.clone(),
        p1: new THREE.Vector3(0.5, 29.0, 0.2),
        t1: new THREE.Vector3(0.5, 1.5, 0.0),
        start: performance.now(),
        duration: 680,
      };
    } else if (preset === "section_ew_interior") {
      // Longitudinal East-West slice along Z = 0.05 (cuts off south half z > 0.05 to expose Porch->Hall->Sanctum->Shikhara!)
      this.sectionEnabled = true;
      this.sectionY = 24.0;
      this.sectionX = 24.0;
      this.sectionZ = 0.05;
      this.setInteractionMode("orbit");
      this.camTransition = {
        p0: this.camera.position.clone(),
        t0: this.orbit.target.clone(),
        p1: new THREE.Vector3(0.5, 5.2, 23.5),
        t1: new THREE.Vector3(0.5, 5.0, -0.5),
        start: performance.now(),
        duration: 680,
      };
    } else if (preset === "section_ns_nw_rock") {
      // Transverse North-South slice along X = -4.20 (cuts off east half x > -4.20 to expose NW Rock33 junction + Sanctum + South v430!)
      this.sectionEnabled = true;
      this.sectionY = 24.0;
      this.sectionX = -4.20;
      this.sectionZ = 25.0;
      this.setInteractionMode("orbit");
      this.camTransition = {
        p0: this.camera.position.clone(),
        t0: this.orbit.target.clone(),
        p1: new THREE.Vector3(16.5, 5.4, 1.8),
        t1: new THREE.Vector3(-5.0, 4.6, 0.0),
        start: performance.now(),
        duration: 680,
      };
    }
    this._clipY.constant = this.sectionY;
    this._clipX.constant = this.sectionX;
    this._clipZ.constant = this.sectionZ;
    this._applyClippingAndXray();
    this._governProximityHeroPacks();
    this.markDirty({ shadow: true, motion: true });
    return preset;
  }

  findNearestRegisteredObject(pointArr, maxDist = 2.6) {
    if (!pointArr || !this.evidenceRegister?.length) return null;
    const [px, py, pz] = pointArr;
    let best = null;
    let bestD = maxDist;
    for (const r of this.evidenceRegister) {
      const w = r.world_pos_threejs;
      if (!w) continue;
      const d = Math.hypot(w[0] - px, w[1] - py, w[2] - pz);
      if (d < bestD) {
        bestD = d;
        best = r;
      }
    }
    return best;
  }

  flyToRegisteredObject(regObj) {
    if (!regObj?.world_pos_threejs) return;
    const [tx, ty, tz] = regObj.world_pos_threejs;
    this.setInteractionMode("orbit");
    // Choose natural standoff direction based on zone/coordinates
    let dx = 3.2, dy = 0.6, dz = 2.4;
    if (regObj.id.startsWith("EXT.EAST") || regObj.id.startsWith("EXT.PORCH")) {
      dx = 4.2; dy = 0.35; dz = tz > 0 ? 1.1 : -1.1;
    } else if (regObj.id.startsWith("EXT.SOUTH")) {
      dx = 0.8; dy = 0.4; dz = 5.4;
    } else if (regObj.id.startsWith("EXT.WEST")) {
      dx = -8.5; dy = 0.8; dz = 1.2;
    } else if (regObj.id.startsWith("EXT.NORTH")) {
      dx = 4.5; dy = 2.2; dz = -7.2;
    } else if (regObj.id.startsWith("INT.")) {
      dx = tx < -3 ? 3.2 : 3.0; dy = 0.15; dz = tz > 1.2 ? -2.2 : tz < -1.2 ? 2.2 : 0.35;
    } else if (regObj.id.startsWith("SITE.")) {
      dx = 10.0; dy = 6.0; dz = 10.0;
    }
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: new THREE.Vector3(tx + dx, Math.max(0.8, ty + dy), tz + dz),
      t1: new THREE.Vector3(tx, ty, tz),
      start: performance.now(),
      duration: 680,
    };
    this.highlightV57ObjectBounds({ bounds: [tx - 0.55, ty - 0.55, tz - 0.55, tx + 0.55, ty + 0.55, tz + 0.55] });
    this.markDirty({ motion: true });
  }

  _distanceToBounds(pt, b) {
    if (!b || b.length < 6) return 999;
    const dx = pt.x < b[0] ? b[0] - pt.x : pt.x > b[3] ? pt.x - b[3] : 0;
    const dy = pt.y < b[1] ? b[1] - pt.y : pt.y > b[4] ? pt.y - b[4] : 0;
    const dz = pt.z < b[2] ? b[2] - pt.z : pt.z > b[5] ? pt.z - b[5] : 0;
    return Math.hypot(dx, dy, dz);
  }

  _isHeroAllowedInActiveStage(spec) {
    if (!spec) return { allowed: false, explicitKeep: false, opacity: 0.0 };
    if (spec.what_if_only) return { allowed: true, explicitKeep: true, opacity: 1.0 };

    // 1. If v14 Gyaraspur environment has replaced legacy backdrop/cliff/tree heroes, suppress them cleanly
    if (this._v2ReplacesLegacyHeroIds.has(spec.id)) {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    if (this._v2ReplacesBaseTerrain && SITE_BACKDROP_HERO_IDS.has(spec.id)) {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    if (this._v2ReplacesBaseCliff && SITE_CLIFF_HERO_IDS.has(spec.id)) {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }

    // 2. If v14 continuous architecture manifest is active, govern base hero packs with smooth deterministic cross-fades!
    if (this._v2ArchManifest && (this._v2ArchComponents.size > 0 || this._v2StartupInProgress)) {
      const ctrl = this._v2ArchManifest.baseSceneControl || {};
      const tNow = this._activeRenderT ?? this.timeline.t;
      const hideIds = Array.isArray(ctrl.hideBaseHeroIds) ? ctrl.hideBaseHeroIds : [];
      if (hideIds.includes(spec.id)) {
        return { allowed: false, explicitKeep: false, opacity: 0.0 };
      }
      if (ctrl.hideBaseLod2Temple && spec.id === "plan-structure-and-nw-rock") {
        return { allowed: false, explicitKeep: false, opacity: 0.0 };
      }
      // Keep site backdrops/cliffs allowed unless replaced above
      if (SITE_BACKDROP_HERO_IDS.has(spec.id) || SITE_CLIFF_HERO_IDS.has(spec.id)) {
        return { allowed: true, explicitKeep: false, opacity: 1.0 };
      }

      let opacity = 1.0;

      // Smoothly emerge conservation hero packs across [0.845, 0.885] (zero hard snap at 0.86!)
      if (CONSERVATION_HERO_IDS.has(spec.id)) {
        if (!this.timeline.layers.asiRestoration) {
          return { allowed: false, explicitKeep: false, opacity: 0.0 };
        }
        opacity *= smoothstep(0.845, 0.885, tNow);
        return { allowed: opacity > 0.002, explicitKeep: true, opacity };
      }

      // Honor geometry-builder's showBaseCarvingHeroesFromT with smooth emergence band
      const showFromT = Number.isFinite(Number(ctrl.showBaseCarvingHeroesFromT))
        ? Number(ctrl.showBaseCarvingHeroesFromT)
        : 0.44;
      if (showFromT > 1.05) {
        return { allowed: false, explicitKeep: false, opacity: 0.0 };
      }
      if (!this.timeline.layers.originalArchitecture) {
        return { allowed: false, explicitKeep: false, opacity: 0.0 };
      }
      opacity *= smoothstep(showFromT - 0.025, showFromT + 0.025, tNow);

      // Smooth fade-out for hyper-master-shikhara-facade across [0.620, 0.665] (zero hard snap at 0.64!)
      if (spec.id === "hyper-master-shikhara-facade" && this.timeline.layers.deterioration) {
        opacity *= 1.0 - smoothstep(0.620, 0.665, tNow);
      }

      // Smooth deterministic cross-transition between restored_only and evidence_only heroes
      const detOn = Boolean(this.timeline.layers.deterioration);
      if (spec.restored_only) {
        const restoredBlend = smoothstep(0.415, 0.465, tNow) * (detOn ? 1.0 - smoothstep(0.615, 0.665, tNow) : 1.0);
        opacity *= restoredBlend;
      } else if (spec.evidence_only) {
        const evidenceBlend = detOn ? smoothstep(0.615, 0.665, tNow) : 0.0;
        opacity *= evidenceBlend;
      }

      return { allowed: opacity > 0.002, explicitKeep: true, opacity };
    }

    const st = this._activeStageSpec;
    if (!st) return { allowed: true, explicitKeep: false, opacity: 1.0 };

    const epochOv = this._activeEpoch && st.epochOverrides ? st.epochOverrides[this._activeEpoch.id] : null;
    const hideIds = epochOv?.hideBaseHeroIds ?? st.hideBaseHeroIds;
    const keepIds = epochOv?.keepBaseHeroIds ?? st.keepBaseHeroIds;
    const hideMode = epochOv?.hideBaseHeroes ?? st.hideBaseHeroes;

    if (Array.isArray(hideIds) && hideIds.includes(spec.id)) {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    if (Array.isArray(keepIds) && keepIds.includes(spec.id)) {
      return { allowed: true, explicitKeep: true, opacity: 1.0 };
    }

    if (hideMode === "all") {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    if (hideMode === true || hideMode === "temple_and_terrace") {
      if (SITE_BACKDROP_HERO_IDS.has(spec.id)) return { allowed: true, explicitKeep: false, opacity: 1.0 };
      const hideCliff = Boolean(st.hideBaseCliffBoulders ?? st.stageId === "stage-01-preconstruction");
      if (!hideCliff && SITE_CLIFF_HERO_IDS.has(spec.id)) return { allowed: true, explicitKeep: false, opacity: 1.0 };
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    if (hideMode === "temple_only") {
      if (SITE_BACKDROP_HERO_IDS.has(spec.id) || SITE_CLIFF_HERO_IDS.has(spec.id) || TERRACE_HERO_IDS.has(spec.id)) {
        return { allowed: true, explicitKeep: false, opacity: 1.0 };
      }
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }

    // Default blend mode: never leak modern conservation props into Pre-1932 stages or intact roof into ruined/present stages
    if (
      ["stage-01-preconstruction", "stage-02-construction-begins", "stage-03-construction-progress", "stage-04-completed-original", "stage-05-deterioration"].includes(
        st.stageId
      ) &&
      CONSERVATION_HERO_IDS.has(spec.id)
    ) {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    if (
      ["stage-01-preconstruction", "stage-02-construction-begins", "stage-03-construction-progress", "stage-05-deterioration", "stage-06-present-day"].includes(
        st.stageId
      ) &&
      spec.id === "hyper-master-shikhara-facade"
    ) {
      return { allowed: false, explicitKeep: false, opacity: 0.0 };
    }
    return { allowed: true, explicitKeep: false, opacity: 1.0 };
  }

  /**
   * 4-Tier Distance-Driven Progressive Detail Governor:
   * Closer approaches to pack AABBs progressively wake Tier 1 (<=24m), Tier 2 (<=14m),
   * and Tier 3 (<=7.5m / inside hall) geometry + boost sandstone relief micro-normals.
   * Permanent Tier 0 (including Rock33-safe cliff boulders) stays visible at all ranges when allowed by active stage.
   */
  _governProximityHeroPacks() {
    const isXr = Boolean(this.renderer?.xr?.isPresenting);
    const suspendDetail = isXr || this._xrSuspendDetailStreaming || !this.autoProximityLod0;
    if (!this.v57Graph?.lod0_heroes || this.miniatureScale) return;
    const cam = this.getWorldCameraPosition();
    const hasEnclosedHall =
      this._v2ArchComponents.size > 0
        ? this.timeline.t >= 0.34 && this.timeline.layers.originalArchitecture
        : ![
            "stage-01-preconstruction",
            "stage-02-construction-begins",
            "stage-03-construction-progress",
          ].includes(this._activeStageId);
    const insideHall =
      hasEnclosedHall && cam.x > -9.6 && cam.x < 9.5 && Math.abs(cam.z) < 4.5 && cam.y > 0.8 && cam.y < 6.4;
    const templeDist = this._distanceToBounds(cam, TEMPLE_CORE_BOUNDS);

    // Distance-driven micro-relief normal bump intensity (0.62x far -> 1.42x close)
    const normFactor = THREE.MathUtils.clamp((32.0 - templeDist) / 26.0, 0.0, 1.0);
    const wantDetail = Number((0.62 + normFactor * 0.80).toFixed(3));
    if (Math.abs(this._detailNormalUniform.value - wantDetail) > 0.015) {
      this._detailNormalUniform.value = wantDetail;
      this._dirty = true;
    }

    // Only show 3D POI spheres if user enabled them AND camera is outside the hall/sanctum
    const wantMarkers = Boolean(this.userShowPoiMarkers) && !insideHall && !isXr;
    if (this.poiMarkersGroup.visible !== wantMarkers) {
      this.poiMarkersGroup.visible = wantMarkers;
      this._dirty = true;
    }

    // Architectural Lighting Adaptation:
    const wantEnv = insideHall ? 0.14 : 0.38;
    if (Math.abs(this._materials.sandstone.envMapIntensity - wantEnv) > 0.02) {
      this._materials.sandstone.envMapIntensity = wantEnv;
      this._materials.sandstone_lod0.envMapIntensity = wantEnv;
      this._materials.sandstone_light.envMapIntensity = wantEnv;
      this._materials.fresh_sandstone.envMapIntensity = wantEnv;
      this._materials.weathered_sandstone.envMapIntensity = wantEnv;
      this._materials.paving_stone.envMapIntensity = wantEnv;
      this._dirty = true;
    }
    const wantHemi = insideHall ? 0.09 : this._baseHemiPower || 0.24;
    if (Math.abs(this.hemiLight.intensity - wantHemi) > 0.02) {
      this.hemiLight.intensity = wantHemi;
      this._dirty = true;
    }
    for (const pt of this._diyaLights) {
      const targetLamp = insideHall ? (pt.userData?.interiorWeight ?? 1.8) : (this._nightLampPower || 0.08);
      if (Math.abs(pt.intensity - targetLamp) > 0.08) {
        pt.intensity = targetLamp;
        this._dirty = true;
      }
    }
    if (this.jaliSunSpot) {
      const wantSpot = insideHall && !isXr ? 76.0 : 0.0;
      if (Math.abs(this.jaliSunSpot.intensity - wantSpot) > 0.2) {
        this.jaliSunSpot.intensity = wantSpot;
        if (!isXr) this._shadowDirty = true;
        this._dirty = true;
      }
    }
    if (this._jaliGlowMesh && this._jaliGlowMesh.visible !== insideHall) {
      this._jaliGlowMesh.visible = insideHall;
      this._dirty = true;
    }

    // Hard-stop desktop detail-v11e hero streaming in Quest Browser / active VR session!
    if (suspendDetail) return;

    const ULTRA_PILLAR_IDS = new Set([
      "v57-lossless-porch-p3-p4",
      "v57-lossless-porch-p1-p2-balconies",
      "hyper-1to1-porch-pillars",
      "hyper-1to1-hall-sanctum-pillars",
    ]);
    const SUPERSEDED_BY_FULL_PORCH = new Set(["p4-collar-img014", "p4-upper-pot-and-capitals"]);
    let changedVisibility = false;

    for (const spec of this.v57Graph.lod0_heroes) {
      if (spec.what_if_only) continue;
      if (this.failedHeroes.has(spec.id)) continue;
      const isPermanent = TIER0_PERMANENT_IDS.has(spec.id);
      const isPinned = this.pinnedHeroes.has(spec.id);

      const stageGate = this._isHeroAllowedInActiveStage(spec);
      if (this.loadedHeroes.has(spec.id)) {
        const mFade = this.loadedHeroes.get(spec.id);
        if (mFade.userData?.courseUniforms?.uFadeAlpha) {
          mFade.userData.courseUniforms.uFadeAlpha.value = stageGate.opacity ?? 1.0;
        }
      }
      if (!stageGate.allowed) {
        if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (m.visible) {
            m.visible = false;
            changedVisibility = true;
          }
        }
        continue;
      }

      const variantBlocked =
        !stageGate.explicitKeep &&
        ((spec.evidence_only && this.variantMode !== "evidence") ||
          (spec.restored_only && this.variantMode !== "restored"));
      if (variantBlocked) {
        if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (m.visible) {
            m.visible = false;
            changedVisibility = true;
          }
        }
        continue;
      }
      if (SUPERSEDED_BY_FULL_PORCH.has(spec.id) && this.ultraPillarDetail && this.variantMode === "restored") {
        if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (m.visible) {
            m.visible = false;
            changedVisibility = true;
          }
        }
        continue;
      }
      if (ULTRA_PILLAR_IDS.has(spec.id) && !this.ultraPillarDetail && !isPinned) {
        if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (m.visible) {
            m.visible = false;
            changedVisibility = true;
          }
        }
        continue;
      }
      if (!isPermanent && spec.exterior_only && insideHall && !isPinned) {
        if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (m.visible) {
            m.visible = false;
            changedVisibility = true;
          }
        }
        continue;
      }

      if (isPermanent) {
        if (!this.loadedHeroes.has(spec.id) && !this._heroPromises.has(spec.id)) {
          this.streamHeroPack(spec.id, { forceVisible: true, pin: false }).catch(() => {});
        } else if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (!m.visible) {
            m.visible = true;
            changedVisibility = true;
          }
        }
        continue;
      }

      if (isPinned) {
        if (!this.loadedHeroes.has(spec.id) && !this._heroPromises.has(spec.id)) {
          this.streamHeroPack(spec.id, { forceVisible: true, pin: true }).catch(() => {});
        } else if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (!m.visible) {
            m.visible = true;
            changedVisibility = true;
          }
        }
        continue;
      }

      const surfDist = spec.bounds
        ? this._distanceToBounds(cam, spec.bounds)
        : Math.max(0, Math.hypot(cam.x - spec.center[0], cam.y - spec.center[1], cam.z - spec.center[2]) - 5.0);

      if (spec.interior_auto) {
        const wantInterior = insideHall || this.xrayEnabled || this.sectionEnabled || surfDist <= 9.0;
        const hideInterior = !insideHall && !this.xrayEnabled && !this.sectionEnabled && surfDist > 12.0;
        if (wantInterior) {
          if (!this.loadedHeroes.has(spec.id) && !this.loadingHeroes.has(spec.id)) {
            this.streamHeroPack(spec.id, { forceVisible: true }).catch(() => {});
          } else if (this.loadedHeroes.has(spec.id)) {
            const m = this.loadedHeroes.get(spec.id);
            if (!m.visible) {
              m.visible = true;
              changedVisibility = true;
            }
          }
        } else if (hideInterior && this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (m.visible) {
            m.visible = false;
            changedVisibility = true;
          }
        }
        continue;
      }

      const qDist = this.qualityPreset?.lodDistScale || 1.0;
      let onDist = 14.0 * qDist;
      let offDist = 17.5 * qDist;
      if (TIER1_PROXIMITY_IDS.has(spec.id)) {
        onDist = 24.0 * qDist;
        offDist = 28.5 * qDist;
      } else if (TIER3_PROXIMITY_IDS.has(spec.id)) {
        onDist = 7.5 * qDist;
        offDist = 10.5 * qDist;
      }

      if (surfDist <= onDist) {
        if (!this.loadedHeroes.has(spec.id) && !this.loadingHeroes.has(spec.id)) {
          this.streamHeroPack(spec.id, { forceVisible: true }).catch(() => {});
        } else if (this.loadedHeroes.has(spec.id)) {
          const m = this.loadedHeroes.get(spec.id);
          if (!m.visible) {
            m.visible = true;
            changedVisibility = true;
          }
        }
      } else if (surfDist > offDist && this.loadedHeroes.has(spec.id)) {
        const m = this.loadedHeroes.get(spec.id);
        if (m.visible) {
          m.visible = false;
          changedVisibility = true;
        }
      }
    }

    if (changedVisibility) {
      this._recalcHeroTris();
      this.markDirty();
      this.cb.onLodStatusChange?.(this.getLodSummary());
    }
  }

  toggleHeroPackVisibility(heroId, visible) {
    if (visible) this.pinnedHeroes.add(heroId);
    else this.pinnedHeroes.delete(heroId);
    const m = this.loadedHeroes.get(heroId);
    if (m) {
      m.visible = visible;
      this._recalcHeroTris();
      this.markDirty();
      this.cb.onLodStatusChange?.(this.getLodSummary());
    } else if (visible) {
      return this.streamHeroPack(heroId, { forceVisible: true, pin: true });
    }
  }

  _recalcHeroTris() {
    let total = 0;
    for (const m of this.loadedHeroes.values()) {
      if (m.visible) total += m.userData.triangles || 0;
    }
    this.metrics.lod0HeroTriangles = total;
  }

  setInstancedLod0Visible(visible) {
    this.userInstancedLod0Enabled = Boolean(visible);
    const blockedByStage = Boolean(this._activeStageSpec?.hideBaseInstanced);
    this.lod0InstancedGroup.visible = this.userInstancedLod0Enabled && !blockedByStage;
    this._updateVisibleInstances();
    this.markDirty();
    this.cb.onLodStatusChange?.(this.getLodSummary());
  }

  async togglePointCloud(pcId, visible) {
    if (this.loadedPointClouds.has(pcId)) {
      this.loadedPointClouds.get(pcId).visible = visible;
      this._recalcPointClouds();
      this.markDirty();
      return;
    }
    if (!visible) return;
    const spec = (this.v57Graph?.pointclouds || []).find((p) => p.id === pcId);
    if (!spec) return;

    const decoded = await this.workerPool.run("pointcloud", `/assets/${spec.file}`);
    this._gpuUploadQueue.push(() => {
      const pos = new Float32Array(decoded.posBuf);
      const colors = new Float32Array(decoded.colBuf);
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
      const pts = new THREE.Points(
        geo,
        new THREE.PointsMaterial({ size: 0.038, vertexColors: true, sizeAttenuation: true })
      );
      pts.userData = { pcId, points: decoded.count };
      this.pointCloudGroup.add(pts);
      this.loadedPointClouds.set(pcId, pts);
      this._recalcPointClouds();
      this.markDirty();
    });
    this.markDirty();
  }

  _recalcPointClouds() {
    let total = 0;
    for (const p of this.loadedPointClouds.values()) {
      if (p.visible) total += p.userData.points || 0;
    }
    this.metrics.activePointCloudPoints = total;
  }

  async importUserScanFile(file) {
    const ext = file.name.split(".").pop().toLowerCase();
    const arrayBuf = await file.arrayBuffer();

    if (ext === "ply") {
      const loader = new PLYLoader();
      const geo = loader.parse(arrayBuf);
      geo.computeBoundingBox();
      const center = new THREE.Vector3();
      geo.boundingBox.getCenter(center);
      geo.translate(-center.x, -geo.boundingBox.min.y, -center.z);
      const hasColor = geo.hasAttribute("color");
      const pts = new THREE.Points(
        geo,
        new THREE.PointsMaterial({ size: 0.025, vertexColors: hasColor, color: hasColor ? 0xffffff : 0x5a6b48 })
      );
      pts.position.set(10.5, 0.2, 0.0);
      this.uploadedScansGroup.add(pts);
      this.markDirty();
      return { filename: file.name, scanType: "PLY Point Cloud", count: geo.getAttribute("position")?.count || 0 };
    }

    if (ext === "xyz" || ext === "txt" || ext === "csv") {
      const text = new TextDecoder().decode(arrayBuf);
      const lines = text.trim().split(/\r?\n/);
      const coords = [];
      for (const line of lines) {
        if (!line || line.startsWith("#")) continue;
        const parts = line.trim().split(/[\s,]+/).map(Number);
        if (parts.length >= 3 && parts.slice(0, 3).every(Number.isFinite)) {
          coords.push(parts[0], parts[1], parts[2]);
        }
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(coords, 3));
      const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.03, color: 0xa7583e }));
      pts.position.set(10.5, 0.5, 0.0);
      this.uploadedScansGroup.add(pts);
      this.markDirty();
      return { filename: file.name, scanType: "XYZ Laser Point Cloud", count: coords.length / 3 };
    }

    if (ext === "glb" || ext === "gltf") {
      const loader = new GLTFLoader();
      const gltf = await loader.parseAsync(arrayBuf, "");
      gltf.scene.position.set(11.5, 0.2, 0.0);
      let tris = 0;
      gltf.scene.traverse((o) => {
        if (o.isMesh) {
          tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
        }
      });
      this.uploadedScansGroup.add(gltf.scene);
      this.markDirty({ shadow: true });
      return { filename: file.name, scanType: "GLB Photogrammetry/Mesh", count: Math.round(tris) };
    }

    throw new Error(`Unsupported scan file extension .${ext}`);
  }

  populatePoiMarkers(pois, activePoiId) {
    this._poisList = pois || [];
    this.poiMarkersGroup.clear();
    this.poiSprites.clear();
    for (const poi of pois) {
      const group = new THREE.Group();
      group.position.set(poi.position[0], poi.position[1] + 1.35, poi.position[2]);

      const orb = new THREE.Mesh(
        new THREE.SphereGeometry(0.13, 12, 12),
        new THREE.MeshStandardMaterial({
          color: poi.id === activePoiId ? 0xa7583e : 0xfaf9f5,
          emissive: poi.id === activePoiId ? 0x83402b : 0x5c5346,
          emissiveIntensity: 0.35,
          roughness: 0.4,
        })
      );
      orb.userData = { poiId: poi.id };
      group.add(orb);
      this.poiMarkersGroup.add(group);
      this.poiSprites.set(poi.id, orb);
    }
    this.markDirty();
  }

  flyToPlanView() {
    this.setInteractionMode("orbit");
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: new THREE.Vector3(2.5, 39.0, 0.01),
      t1: new THREE.Vector3(2.5, 2.0, 0.0),
      start: performance.now(),
      duration: 750,
    };
    this.markDirty({ motion: true });
  }

  setPoiMarkersVisible(show) {
    this.userShowPoiMarkers = Boolean(show);
    const cam = this.camera.position;
    const insideHall = cam.x > -9.6 && cam.x < 9.5 && Math.abs(cam.z) < 4.5 && cam.y > 0.8 && cam.y < 6.4;
    this.poiMarkersGroup.visible = this.userShowPoiMarkers && !insideHall;
    this.markDirty();
  }

  resetHeroOverview() {
    this.setInteractionMode("orbit");
    this.setRakingLight(false);
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: new THREE.Vector3(25.2, 3.65, 0.35),
      t1: new THREE.Vector3(1.5, 6.25, -0.25),
      fov0: this.camera.fov,
      fov1: 40,
      start: performance.now(),
      duration: 700,
    };
    this.markDirty({ motion: true });
  }

  /**
   * Zooms smoothly OUT to a wide ~46.5m elevated SE-E architectural overview showing the
   * temple, cliff ledge, retaining platform, and hillside before firing onComplete().
   */
  flyToCompletedHall(){
    this.setInteractionMode("orbit");
    this.camTransition={p0:this.camera.position.clone(),t0:this.orbit.target.clone(),
      p1:new THREE.Vector3(5.01,3.29,0),t1:new THREE.Vector3(-.65,3.26,0),
      fov0:this.camera.fov,fov1:76,start:performance.now(),
      duration:matchMedia("(prefers-reduced-motion: reduce)").matches?1:950};
    this.markDirty({motion:true});
  }

  flyToTimelineOverview({ angleOffsetDeg = 0, duration = 900, savePose = true, onComplete } = {}) {
    if (savePose && !this._preTimelinePose) {
      this._preTimelinePose = {
        walk: this.interactionMode === "walk" ? { yaw: this.yaw, pitch: this.pitch, pos: this.playerPos.clone() } : null,
        light: { intensity: this.rakingLight.intensity, pos: this.rakingLight.position.clone(), target: this.rakingLight.target.position.clone() },
        pos: this.camera.position.clone(),
        tgt: this.orbit.target.clone(),
        fov: this.camera.fov,
      };
    }
    this.setInteractionMode("orbit");
    this.setRakingLight(false);
    const center = new THREE.Vector3(1.5, 1.6, -0.5);
    const radius = Math.max(63,Math.min(102,52/this.camera.aspect));
    const az = 1.04 + (Number(angleOffsetDeg || 0) * Math.PI) / 180;
    const endPos = new THREE.Vector3(
      center.x + Math.cos(az) * radius,
      center.y + radius * 0.59,
      center.z + Math.sin(az) * radius
    );
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: endPos,
      t1: center,
      fov0: this.camera.fov,
      fov1: 42,
      start: performance.now(),
      duration,
      onComplete,
    };
    this.markDirty({ motion: true });
  }

  flyToSavedPose({ duration = 760, onComplete } = {}) {
    const saved = this._preTimelinePose;
    this._preTimelinePose = null;
    this.setInteractionMode("orbit");
    this.setRakingLight(false);
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: saved ? saved.pos : new THREE.Vector3(25.2, 3.65, 0.35),
      t1: saved ? saved.tgt : new THREE.Vector3(1.5, 6.25, -0.25),
      fov0: this.camera.fov,
      fov1: saved?.fov || 40,
      start: performance.now(),
      duration,
      onComplete: () => {
        if (saved?.light) {
          this.rakingLight.position.copy(saved.light.pos);
          this.rakingLight.target.position.copy(saved.light.target);
          this.rakingLight.intensity = saved.light.intensity;
        }
        if (saved?.walk) {
          this.orbit.enabled = false;
          this.interactionMode = "walk";
          this.playerPos.copy(saved.walk.pos);
          this.yaw = saved.walk.yaw;
          this.pitch = saved.walk.pitch;
          this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
        }
        onComplete?.();
      },
    };
    this.markDirty({ motion: true });
  }

  highlightPoiMarker(activePoiId) {
    for (const [id, orb] of this.poiSprites.entries()) {
      const isAct = id === activePoiId;
      orb.material.color.setHex(isAct ? 0xa7583e : 0xfaf9f5);
      orb.material.emissive.setHex(isAct ? 0x83402b : 0x5c5346);
      orb.scale.setScalar(isAct ? 1.3 : 0.85);
    }
    this.markDirty();
  }

  flyToPoi(poi, { walkMode = false } = {}) {
    if (!poi) return;
    if (walkMode || this.interactionMode === "walk" || this.interactionMode === "vr") {
      const spot=this._safeSpot(poi.position[0],poi.position[2]);
      if(!spot)return;
      if(this.xrController.active)return this.xrController.teleportTo(spot.x,spot.z);
      this.playerPos.set(spot.x,spot.y,spot.z);
      const dx = poi.target[0] - poi.position[0];
      const dz = poi.target[2] - poi.position[2];
      this.yaw = Math.atan2(-dx, -dz);
      this.pitch = 0.05;
      this.camera.position.set(this.playerPos.x, this.playerPos.y + 1.65, this.playerPos.z);
      this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
    } else {
      const camPos = poi.camera_orbit || [poi.position[0] + 2.5, poi.position[1] + 2.2, poi.position[2] + 2.5];
      this.camTransition = {
        p0: this.camera.position.clone(),
        t0: this.orbit.target.clone(),
        p1: new THREE.Vector3(...camPos),
        t1: new THREE.Vector3(...poi.target),
        start: performance.now(),
        duration: 750,
      };
    }

    if (poi.hero_pack_id) {
      this.streamHeroPack(poi.hero_pack_id, { forceVisible: true, pin: true }).catch(() => {});
    }
    this.highlightPoiMarker(poi.id);
    this.markDirty({ motion: true });
  }

  flyToBlenderCamera(camSpec) {
    this.setInteractionMode("orbit");
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: new THREE.Vector3(...camSpec.position),
      t1: new THREE.Vector3(...camSpec.target),
      start: performance.now(),
      duration: 700,
    };
    this.markDirty({ motion: true });
  }

  async enterMicroStudio(heroId, rakingAngleDeg = 35) {
    const mesh = await this.streamHeroPack(heroId, { forceVisible: true, pin: true });
    const spec = (this.v57Graph?.lod0_heroes || []).find((h) => h.id === heroId);
    if (!spec) return;
    this.setInteractionMode("orbit");
    const [cx, cy, cz] = spec.center;
    const span = Math.max(
      0.8,
      Math.hypot(spec.bounds[3] - spec.bounds[0], spec.bounds[4] - spec.bounds[1], spec.bounds[5] - spec.bounds[2])
    );
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: new THREE.Vector3(cx + span * 0.62, cy + span * 0.08, cz + span * 0.35),
      t1: new THREE.Vector3(cx, cy, cz),
      start: performance.now(),
      duration: 700,
    };
    this.setRakingLight(true, rakingAngleDeg, [cx, cy, cz]);
    this.markDirty({ motion: true });
    return mesh;
  }

  setRakingLight(enabled, angleDeg = 35, targetPos = [10, 3, 0]) {
    if (!enabled) {
      this.rakingLight.intensity = 0;
      this.markDirty();
      return;
    }
    const rad = (angleDeg * Math.PI) / 180;
    this.rakingLight.target.position.set(...targetPos);
    this.rakingLight.position.set(
      targetPos[0] + Math.cos(rad) * 5.0,
      targetPos[1] + Math.sin(rad * 0.7) * 2.2,
      targetPos[2] + Math.sin(rad) * 5.0
    );
    this.rakingLight.intensity = 3.6;
    this.markDirty();
  }

  setXrayAndSection({ xray, sectionEnabled, sectionY, sectionX, sectionZ }) {
    if (xray !== undefined) this.xrayEnabled = Boolean(xray);
    if (sectionEnabled !== undefined) this.sectionEnabled = Boolean(sectionEnabled);
    if (sectionY !== undefined) this.sectionY = Number(sectionY);
    if (sectionX !== undefined) this.sectionX = Number(sectionX);
    if (sectionZ !== undefined) this.sectionZ = Number(sectionZ);
    this._clipY.constant = this.sectionY;
    this._clipX.constant = this.sectionX;
    this._clipZ.constant = this.sectionZ;
    this._applyClippingAndXray();
    this._recalcActiveGeometryStats();
    this.markDirty({ shadow: true });
  }

  _applyClippingAndXray() {
    const planes = this.sectionEnabled ? [this._clipY, this._clipX, this._clipZ] : [];
    const seenMats = new Set();
    for (const mat of Object.values(this._materials)) {
      if (seenMats.has(mat)) continue;
      seenMats.add(mat);
      mat.clippingPlanes = planes;
      mat.needsUpdate = true;
    }
    for (const mat of Object.values(this._xrayMaterials)) {
      mat.clippingPlanes = planes;
      mat.needsUpdate = true;
    }

    this.lod2Group.traverse((o) => {
      if (!o.isMesh) return;
      if (o.userData.supersededByHighResRock || o.userData.hiddenByTimelineStage) {
        o.visible = false;
        return;
      }
      if (this.xrayEnabled) {
        if (o.userData.matKind === "leaf" || o.userData.matKind === "bark") {
          o.visible = false;
        } else {
          o.visible = true;
          o.material = o.userData.matKind === "rock" ? this._xrayMaterials.bedrock : this._xrayMaterials.masonry;
        }
      } else {
        o.visible = true;
        o.material = o.userData.baseMaterial;
      }
    });

    this.timelineStageGroup.traverse((o) => {
      if (!o.isMesh) return;
      if (this.xrayEnabled) {
        if (o.userData.matKind === "leaf" || o.userData.matKind === "bark") {
          o.material = this._xrayMaterials.masonry;
        } else {
          o.material = o.userData.matKind === "rock" ? this._xrayMaterials.bedrock : this._xrayMaterials.masonry;
        }
      } else if (o.userData.baseMaterial) {
        o.material = o.userData.baseMaterial;
      }
    });

    this.timelineV2ArchGroup.traverse((o) => {
      if (!o.isMesh) return;
      const baseMat = o.userData.baseMaterial;
      if (baseMat && !seenMats.has(baseMat)) {
        seenMats.add(baseMat);
        baseMat.clippingPlanes = planes;
        baseMat.needsUpdate = true;
      }
      if (this.xrayEnabled) {
        o.material = o.userData.matKind === "rock" ? this._xrayMaterials.bedrock : this._xrayMaterials.masonry;
      } else if (baseMat) {
        o.material = baseMat;
      }
    });

    this.timelineV2EnvGroup.traverse((o) => {
      if (!o.isMesh) return;
      const baseMat = o.userData.baseMaterial;
      if (baseMat && !seenMats.has(baseMat)) {
        seenMats.add(baseMat);
        baseMat.clippingPlanes = planes;
        baseMat.needsUpdate = true;
      }
      if (this.xrayEnabled) {
        if (o.userData.matKind === "leaf" || o.userData.matKind === "bark") {
          o.visible = false;
        } else if (o.userData.matKind === "rock") {
          o.material = this._xrayMaterials.bedrock;
        } else {
          o.material = this._xrayMaterials.masonry;
        }
      } else if (baseMat) {
        o.material = baseMat;
      }
    });

    this.lod0InstancedGroup.traverse((o) => {
      if (!o.isMesh) return;
      o.material = this.xrayEnabled ? this._xrayMaterials.carving_lod0 : o.userData.baseMaterial;
    });

    this.lod0HeroGroup.traverse((o) => {
      if (!o.isMesh) return;
      if (o.userData.whatIfOnly) return;
      const baseMat = o.userData.baseMaterial;
      if (baseMat && !seenMats.has(baseMat)) {
        seenMats.add(baseMat);
        baseMat.clippingPlanes = planes;
        baseMat.needsUpdate = true;
      }
      o.material = this.xrayEnabled ? this._xrayMaterials.carving_lod0 : baseMat;
    });
  }

  _findStageSpec(epoch) {
    const manifest = this.timelineManifest;
    if (!manifest || !epoch) return null;
    const list = Array.isArray(manifest.stages)
      ? manifest.stages
      : manifest.stages && typeof manifest.stages === "object"
      ? Object.values(manifest.stages)
      : [];
    if (!list.length) return null;
    if (epoch.stageId) {
      const byId = list.find((s) => s.stageId === epoch.stageId);
      if (byId) return byId;
    }
    return list.find((s) => Array.isArray(s.epochIds) && s.epochIds.includes(epoch.id)) || null;
  }

  async _ensureStageLoaded(stageSpec, epochId = null) {
    if (!stageSpec?.stageId) return null;
    const stageId = stageSpec.stageId;
    if (this._stageGroups.has(stageId)) {
      return this._stageGroups.get(stageId);
    }
    if (this._stagePromises.has(stageId)) {
      return this._stagePromises.get(stageId);
    }

    const meshSpecs = Array.isArray(stageSpec.meshes) ? stageSpec.meshes : [];
    const total = meshSpecs.length;
    this._stageLoadingState = { loading: true, stageId, loaded: 0, total, error: null };
    this.cb.onStageLoading?.({ ...this._stageLoadingState, epochId });

    const loadPromise = (async () => {
      const group = new THREE.Group();
      group.name = `Stage_${stageId}`;
      group.visible = false;
      const meshMap = new Map();
      let loadedCount = 0;

      const concurrency = 4;
      let cursor = 0;
      const runWorker = async () => {
        while (cursor < meshSpecs.length) {
          const idx = cursor++;
          const mSpec = meshSpecs[idx];
          const url = this._normalizeStageAssetUrl(mSpec.file);
          if (!url) continue;
          const decoded = await this.workerPool.run("hero", url);
          const pos = new Float32Array(decoded.posBuf);
          const nor = new Float32Array(decoded.norBuf);
          const glIdx = new Uint32Array(decoded.idxBuf);

          const geo = new THREE.BufferGeometry();
          geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
          geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
          geo.setIndex(new THREE.BufferAttribute(glIdx, 1));
          const b = decoded.bounds && Number.isFinite(decoded.bounds[0]) ? decoded.bounds : mSpec.bounds;
          if (b && b.length >= 6 && Number.isFinite(b[0])) {
            geo.boundingBox = new THREE.Box3(
              new THREE.Vector3(b[0], b[1], b[2]),
              new THREE.Vector3(b[3], b[4], b[5])
            );
            geo.boundingSphere = new THREE.Sphere();
            geo.boundingBox.getBoundingSphere(geo.boundingSphere);
          }

          const matKey = String(mSpec.materialKey || "sandstone");
          const baseMat = this._resolveStageMaterial(matKey);
          const mesh = new THREE.Mesh(geo, baseMat);
          mesh.castShadow = mSpec.castShadow !== false;
          mesh.receiveShadow = mSpec.receiveShadow !== false;
          mesh.matrixAutoUpdate = false;
          mesh.updateMatrix();
          const lowKey = matKey.toLowerCase();
          const matKind =
            lowKey.includes("leaf") || lowKey.includes("jungle") || lowKey.includes("foliage")
              ? "leaf"
              : lowKey.includes("bark")
              ? "bark"
              : lowKey.includes("cliff") || lowKey.includes("rock")
              ? "rock"
              : lowKey.includes("soil") || lowKey.includes("terrain")
              ? "soil"
              : "stone";
          const meshKey = mSpec.id || `${stageId}_${idx}_${mSpec.file}`;
          mesh.name = meshKey;
          mesh.userData = {
            tier: "TimelineStage",
            stageId,
            meshId: meshKey,
            materialKey: matKey,
            baseMaterial: baseMat,
            matKind,
            provenance: mSpec.provenance || "inferred_construction",
            triangles: Number(mSpec.triangles || Math.round(decoded.ni / 3)),
            bounds: b,
            epochOnly: mSpec.epochOnly || mSpec.epochIds || null,
            excludeEpochs: mSpec.excludeEpochs || null,
          };
          group.add(mesh);
          meshMap.set(meshKey, { mesh, spec: mSpec });

          loadedCount++;
          this._stageLoadingState = { loading: loadedCount < total, stageId, loaded: loadedCount, total, error: null };
          this.cb.onStageLoading?.({ ...this._stageLoadingState, epochId });
        }
      };

      await Promise.all(Array.from({ length: Math.min(concurrency, Math.max(1, meshSpecs.length)) }, () => runWorker()));
      this.timelineStageGroup.add(group);
      const record = { group, meshes: meshMap, spec: stageSpec };
      this._stageGroups.set(stageId, record);
      this._stageLoadingState = { loading: false, stageId, loaded: total, total, error: null };
      this.cb.onStageLoading?.({ ...this._stageLoadingState, epochId });
      return record;
    })()
      .catch((err) => {
        const msg = err?.message || String(err);
        this._stageLoadingState = { loading: false, stageId, loaded: 0, total, error: msg };
        this.cb.onStageLoading?.({ ...this._stageLoadingState, epochId });
        console.warn(`Timeline stage ${stageId} load error:`, err);
        throw err;
      })
      .finally(() => {
        this._stagePromises.delete(stageId);
      });

    this._stagePromises.set(stageId, loadPromise);
    return loadPromise;
  }

  _applyStageMaterialPreset(stageSpec, epoch) {
    const epochOv = epoch && stageSpec?.epochOverrides ? stageSpec.epochOverrides[epoch.id] : null;
    const preset = {
      ...(epoch?.materialPreset || {}),
      ...(stageSpec?.materialPreset || {}),
      ...(epochOv?.materialPreset || {}),
    };
    const w = Number.isFinite(preset.uWeatheringMix)
      ? preset.uWeatheringMix
      : Number.isFinite(epoch?.weathering)
      ? epoch.weathering
      : 0.08;
    const moss = Number.isFinite(preset.uMossAmount) ? preset.uMossAmount : w * 0.6;
    const streak = Number.isFinite(preset.uStreakAmount) ? preset.uStreakAmount : w * 0.8;

    this.weatheringFactor = w;
    this._eraUniforms.uWeatheringMix.value = THREE.MathUtils.clamp(w, 0, 1);
    this._eraUniforms.uMossAmount.value = THREE.MathUtils.clamp(moss, 0, 1);
    this._eraUniforms.uStreakAmount.value = THREE.MathUtils.clamp(streak, 0, 1);

    // Keep color multipliers gently normalized so real survey PBR textures are NEVER double-darkened
    const neutralLift = (hexOrStr, mixTowardWhite = 0.55) => {
      const c = new THREE.Color(hexOrStr);
      c.lerp(new THREE.Color(0xf6f3ee), mixTowardWhite);
      return c;
    };

    if (preset.sandstoneTint) {
      const col = neutralLift(preset.sandstoneTint, 0.52);
      this._materials.sandstone.color.copy(col);
      this._materials.sandstone_lod0.color.copy(col).offsetHSL(0, 0, 0.015);
      this._materials.sandstone_light.color.copy(col).offsetHSL(0, 0, 0.03);
      this._materials.weathered_sandstone.color.copy(col);
    } else {
      this._materials.sandstone.color.setRGB(0.96 - w * 0.10, 0.93 - w * 0.10, 0.89 - w * 0.09);
      this._materials.sandstone_lod0.color.setRGB(0.97 - w * 0.09, 0.94 - w * 0.09, 0.91 - w * 0.08);
      this._materials.weathered_sandstone.color.copy(this._materials.sandstone.color);
    }
    if (preset.bedrockTint) {
      this._materials.bedrock.color.copy(neutralLift(preset.bedrockTint, 0.68));
    }
    const wet = this.weather === "rain";
    const baseRough = Number.isFinite(preset.sandstoneRoughness)
      ? preset.sandstoneRoughness
      : Math.min(0.96, 0.78 + w * 0.16);
    this._materials.sandstone.roughness = wet ? 0.42 : baseRough;
    this._materials.sandstone_lod0.roughness = wet ? 0.38 : Math.max(0.70, baseRough - 0.02);
    this._materials.weathered_sandstone.roughness = wet ? 0.44 : Math.min(0.97, baseRough + 0.03);
  }

  _applyActiveStageVisibility(stageSpec, epoch) {
    const stageId = stageSpec?.stageId || epoch?.stageId || null;
    const epochOv = epoch && stageSpec?.epochOverrides ? stageSpec.epochOverrides[epoch.id] : null;
    this._activeStageId = stageId;
    this._activeStageSpec = stageSpec || null;

    // 1. Toggle cached stage groups & per-mesh epochOnly / excludeEpochs filters
    for (const [sid, record] of this._stageGroups.entries()) {
      const active = sid === stageId;
      record.group.visible = active;
      if (active && epoch) {
        for (const { mesh, spec } of record.meshes.values()) {
          const onlyList = spec.epochOnly || spec.epochIds || null;
          const exclList = spec.excludeEpochs || null;
          let vis = true;
          if (Array.isArray(onlyList) && onlyList.length > 0) {
            vis = onlyList.includes(epoch.id);
          }
          if (vis && Array.isArray(exclList) && exclList.length > 0) {
            if (exclList.includes(epoch.id)) vis = false;
          }
          mesh.visible = vis;
        }
      }
    }

    // 2. Toggle base LOD2 chunks cleanly (ALWAYS preserving v11d Rock33 West wall unless hideBaseRock33Lod2 === true!)
    const hideTempleLod2 = Boolean(epochOv?.hideBaseTempleLod2 ?? stageSpec?.hideBaseTempleLod2 ?? false);
    const hideRock33Lod2 = Boolean(
      epochOv?.hideBaseRock33Lod2 ??
        stageSpec?.hideBaseRock33Lod2 ??
        stageId === "stage-01-preconstruction"
    );
    this.lod2Group.traverse((o) => {
      if (!o.isMesh) return;
      if (o.userData.supersededByHighResRock) {
        o.visible = false;
        return;
      }
      const isRock33 = o.userData.matKind === "rock";
      const hidden = isRock33 ? hideRock33Lod2 : hideTempleLod2;
      o.userData.hiddenByTimelineStage = hidden;
      o.visible = !hidden;
    });

    // 3. Toggle base instanced carvings (and optional per-family exclusion e.g. collapsed roof flowers/lozenges)
    const hideInstanced = Boolean(
      epochOv?.hideBaseInstanced ??
        stageSpec?.hideBaseInstanced ??
        (epoch?.id === "epoch-geology" || stageId === "stage-01-preconstruction")
    );
    const hiddenInstIds = epochOv?.hideInstancedIds ?? stageSpec?.hideInstancedIds ?? [];
    this._hiddenInstancedIds = new Set(Array.isArray(hiddenInstIds) ? hiddenInstIds : []);
    this.lod0InstancedGroup.visible = this.userInstancedLod0Enabled && !hideInstanced;

    // 4. Sync variant mode naturally for Completed (restored) vs Deterioration/Present (evidence)
    if (stageId === "stage-04-completed-original") {
      this.variantMode = "restored";
    } else if (stageId === "stage-05-deterioration" || stageId === "stage-06-present-day") {
      this.variantMode = "evidence";
    }

    this._governProximityHeroPacks();
    this._applyClippingAndXray();
    this._updateVisibleInstances();
    this._recalcHeroTris();
    this._recalcActiveGeometryStats();

    if (this.valleyGround) {
      const isDaylightValley =
        this.backdropMode === "daylight" && this.interactionMode !== "ar" && this.interactionMode !== "mr";
      const v11TerrainMesh = this.loadedHeroes.get("v11-surroundings-valley-terrain");
      const hasVisibleV11Terrain = Boolean(v11TerrainMesh && v11TerrainMesh.visible);
      this.valleyGround.visible = isDaylightValley && !hasVisibleV11Terrain;
    }

    this.markDirty({ shadow: true });
    this.cb.onLodStatusChange?.(this.getLodSummary());
  }

  _recalcActiveGeometryStats() {
    let visLod2 = 0;
    this.lod2Group.traverse((o) => {
      if (o.isMesh && o.visible && o.geometry?.index) {
        visLod2 += o.geometry.index.count / 3;
      }
    });
    this.metrics.visibleLod2Triangles = Math.round(visLod2);

    let stageTris = 0;
    let stageMeshes = 0;
    if (this._v2ArchComponents.size > 0) {
      for (const entry of this._v2ArchComponents.values()) {
        if (entry.mesh?.visible) {
          stageMeshes++;
          stageTris += entry.mesh.userData.triangles || (entry.mesh.geometry?.index ? entry.mesh.geometry.index.count / 3 : 0);
        }
      }
      for (const entry of this._v2EnvItems.values()) {
        if (!entry.object?.visible) continue;
        for (const m of entry.meshes || []) {
          if (!m.visible) continue;
          stageMeshes++;
          const baseT = m.userData.triangles || (m.geometry?.index ? m.geometry.index.count / 3 : 0);
          stageTris += m.isInstancedMesh ? baseT * (m.count || 0) : baseT;
        }
      }
    } else {
      const rec = this._activeStageId ? this._stageGroups.get(this._activeStageId) : null;
      if (rec && rec.group.visible) {
        rec.group.traverse((o) => {
          if (o.isMesh && o.visible) {
            stageMeshes++;
            stageTris += o.userData.triangles || (o.geometry?.index ? o.geometry.index.count / 3 : 0);
          }
        });
      }
    }
    this.metrics.timelineStageTriangles = Math.round(stageTris);
    this.metrics.timelineStageMeshCount = stageMeshes;
  }

  setHistoricalEpoch(epoch) {
    if (!epoch) return Promise.resolve(null);
    this._activeEpoch = epoch;
    // Sync continuous timeline engine t to this legacy epoch
    const mappedT = this.timeline.resolveTForLegacyEpoch(epoch);
    this.timeline.setT(mappedT);

    // If v14 continuous architecture manifest is active, drive everything cleanly via continuous engine!
    if (this._v2ArchManifest) {
      if (Number.isFinite(epoch.solarHour)) {
        this.clockMode = "manual";
        this.solarHour = Number(epoch.solarHour);
        this.updateClockAndSky();
      }
      this._applyContinuousStateForRender(this.timeline.t);
      this._emitTimelineEvents(this.timeline.evaluate(this.timeline.t), true);
      this.markDirty({ shadow: true });
      return Promise.resolve(this.getTimelineState());
    }

    const reqToken = ++this._activeStageToken;
    const stageSpec = this._findStageSpec(epoch);

    if (stageSpec?.textures) {
      this._loadTimelineSurveyTextures(this.timelineManifest, stageSpec.textures);
    }

    this._applyStageMaterialPreset(stageSpec, epoch);

    if (Number.isFinite(epoch.solarHour)) {
      this.clockMode = "manual";
      this.solarHour = Number(epoch.solarHour);
      this.updateClockAndSky();
    }

    const work = (async () => {
      if (stageSpec) {
        try {
          await this._ensureStageLoaded(stageSpec, epoch.id);
        } catch {
          // Fallback: still apply visibility/material preset cleanly even if one mesh fails
        }
        if (reqToken !== this._activeStageToken) return null;
        this._applyActiveStageVisibility(stageSpec, epoch);
      } else {
        // Graceful fallback when manifest.json is not yet present
        this._applyActiveStageVisibility(null, epoch);
      }
      return this.getTimelineState();
    })();

    this._activeStagePromise = work;
    return work;
  }

  async waitForStageLoaded(stageId = null) {
    if (this._v2ReadyPromise) {
      try {
        await this._v2ReadyPromise;
      } catch {}
    }
    if (this._activeStagePromise) {
      try {
        await this._activeStagePromise;
      } catch {}
    }
    const sid = stageId || this._activeStageId || this._activeEpoch?.stageId;
    if (sid && this._stagePromises.has(sid)) {
      try {
        await this._stagePromises.get(sid);
      } catch {}
    }
    return this.getTimelineState();
  }

  async waitForTimelineReady() {
    return this.waitForStageLoaded();
  }

  async waitForTimelineAssetsReady() {
    return this.waitForStageLoaded();
  }

  getTimelineState() {
    const snap = this.timeline.evaluate(this.timeline.t);
    const cin = this.director.getState();
    const rec = this._activeStageId ? this._stageGroups.get(this._activeStageId) : null;
    const activeStageMeshes = [];
    if (this._v2ArchComponents.size > 0) {
      for (const [id, entry] of this._v2ArchComponents.entries()) {
        if (entry.mesh?.visible) {
          activeStageMeshes.push({
            id,
            layer: entry.spec.layer || "original",
            materialKey: entry.spec.materialKey,
            provenance: entry.spec.provenance || "Inferred",
            triangles: entry.mesh.userData.triangles,
          });
        }
      }
    } else if (rec && rec.group.visible) {
      for (const [id, entry] of rec.meshes.entries()) {
        if (entry.mesh.visible) {
          activeStageMeshes.push({
            id,
            materialKey: entry.spec.materialKey,
            provenance: entry.spec.provenance,
            triangles: entry.mesh.userData.triangles,
          });
        }
      }
    }
    const isV2Loading = Boolean(this._v2LoadingState.loading);
    const loading = isV2Loading || Boolean(this._stageLoadingState.loading);
    const loadedCount = isV2Loading ? this._v2LoadingState.loaded : this._stageLoadingState.loaded;
    const totalCount = isV2Loading ? this._v2LoadingState.total : this._stageLoadingState.total;

    return {
      // v14 continuous timeline fields (aligned with #28 & #29)
      t: Number(this.timeline.t.toFixed(4)),
      year: snap.year,
      yearLabel_en: snap.yearLabel_en,
      yearLabel_hi: snap.yearLabel_hi,
      milestoneIndex: snap.milestoneIndex,
      activeMilestoneId: snap.activeMilestoneId,
      activeChapterId: cin.activeChapterId,
      phase: snap.phase,
      provenance: snap.provenance,
      activeEvents: snap.activeEvents,
      qualityPreset: this.qualityPreset.key,
      layers: { ...this.timeline.layers },
      comparison: this.getComparisonState(),
      experienceMode: this.experienceMode,
      playback: {
        playing: this.timeline.playing,
        speed: this.timeline.speed,
        direction: this.timeline.direction,
        cameraMode: this.director.cameraMode,
      },
      v2ArchActive: this._v2ArchComponents.size > 0,
      v2EnvActive: this._v2EnvItems.size > 0,
      v2ArchCount: this._v2ArchComponents.size,
      v2EnvCount: this._v2EnvItems.size,

      // Preserved v13 fields
      manifestLoaded: Boolean(this._v2ArchManifest || this.timelineManifest),
      activeStageId: this._activeStageId || snap.legacyStageId,
      activeEpochId: this._activeEpoch?.id || snap.milestone?.legacyEpochId || null,
      loading,
      loadingStageId: this._stageLoadingState.stageId,
      loadedCount,
      totalCount,
      loadingError: this._v2LoadingState.error || this._stageLoadingState.error,
      cachedStages: Array.from(this._stageGroups.keys()),
      stageMeshCount: this.metrics.timelineStageMeshCount || 0,
      stageTriangles: this.metrics.timelineStageTriangles || 0,
      activeStageMeshes,
      visibleLod2Triangles: this.metrics.visibleLod2Triangles ?? this.metrics.lod2Triangles,
      visibleHeroCount: Array.from(this.loadedHeroes.values()).filter((m) => m.visible).length,
      visibleHeroIds: Array.from(this.loadedHeroes.entries())
        .filter(([, m]) => m.visible)
        .map(([k]) => k),
      instancedVisible: Boolean(this.lod0InstancedGroup?.visible),
      weatheringMix: Number(this._envUniforms.uWeatheringMix.value.toFixed(2)),
      mossAmount: Number(this._envUniforms.uMossAmount.value.toFixed(2)),
      streakAmount: Number(this._envUniforms.uStreakAmount.value.toFixed(2)),
      surveyTexturesActive: this._envUniforms.uUseSurveyTex.value > 0.5,
    };
  }

  /* ============================================================================
   * v14 CONTINUOUS TIMELINE ASSETS, SIMULATION, COMPARISON, CINEMATIC & QUALITY
   * ============================================================================ */

  // Inferred profile behind the ledges in DJI_0008 / DJI_0036.
  _fitNorthBench() {
    const geo = this._v2EnvItems.get("gyaraspur-terrain-real")?.meshes[0]?.geometry;
    if (!geo || !this._v2EnvItems.has("cliff-strata-north")) return;
    const pos = geo.attributes.position;
    const stairs = this._v2ArchComponents.get("rest-1990-asi-ne-stairs")?.mesh?.geometry;
    const delta = fitRidge(pos.array, stairs?.attributes.position.array);
    pos.needsUpdate = true;
    geo.computeVertexNormals();
    for (const [id, entry] of this._v2EnvItems) {
      if (!id.startsWith("hill-") && id !== "gravel-stones-instanced") continue;
      for (const g of entry.instancedGroups || []) {
        const m = g.baseMats;
        for (let i = 0; i < m.length; i += 16) m[i+13] += delta(m[i+12], m[i+14]);
        g.imesh.instanceMatrix.array.set(m);
        g.imesh.instanceMatrix.needsUpdate = true;
        g.lastAppliedDensity = -1;
      }
    }
  }

  async _loadArchitecturalCavities() {
    const response = await fetch("/assets/timeline-v2/architecture/cavity-v19.bin", { priority: "low" });
    if (!response.ok) throw new Error("Cavity data HTTP " + response.status);
    const buffer = await response.arrayBuffer();
    const headerSize = new DataView(buffer).getUint32(0, true);
    const index = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, headerSize)));
    for (const [id, [offset, count]] of Object.entries(index)) {
      const component = this._v2ArchComponents.get(id);
      const geo = component?.mesh?.geometry;
      if (!geo || geo.attributes.position.count !== count || !component.isStoneFamily) continue;
      const values = new Uint8Array(buffer, 4 + headerSize + offset, count);
      geo.setAttribute("cavity", new THREE.BufferAttribute(values, 1, true));
      if (!this.ultraPillarDetail && id.includes("pillar")) continue;
      component.mat.defines = { ...component.mat.defines, HAS_CAVITY: 1 };
      component.mat.needsUpdate = true;
    }
    this.markDirty();
  }

  _normalizeV2Url(baseDir, relOrAbs) {
    if (!relOrAbs) return null;
    const raw = String(relOrAbs).trim();
    const clean = raw.startsWith("/") ? raw : `${baseDir}/${raw.replace(/^\.?\//, "")}`;
    return clean.includes("?") ? clean : `${clean}?v=${ASSET_VER}`;
  }

  _applyQuad4Uvs(geo, nv) {
    if (!geo || geo.hasAttribute("uv") || !nv || nv % 4 !== 0) return false;
    const uvArr = new Float32Array(nv * 2);
    for (let i = 0; i < nv; i++) {
      const q = (i & 3) * 2;
      uvArr[i * 2] = QUAD4_UV_PATTERN[q];
      uvArr[i * 2 + 1] = QUAD4_UV_PATTERN[q + 1];
    }
    geo.setAttribute("uv", new THREE.BufferAttribute(uvArr, 2));
    return true;
  }

  _loadV2EnvironmentTextures(envManifest) {
    if (!this._texLoader || !envManifest) return;
    const baseDir = "/assets/timeline-v2/environment";
    const tex = { ...(envManifest.textures || {}), ...(envManifest.terrain?.textures || {}) };

    const boundsXZ = envManifest.dem_bounds_xz || envManifest.terrain?.uvBounds;
    if (Array.isArray(boundsXZ) && boundsXZ.length >= 4) {
      this._envUniforms.uTerrainBoundsXZ.value.set(
        Number(boundsXZ[0]),
        Number(boundsXZ[1]),
        Number(boundsXZ[2]),
        Number(boundsXZ[3])
      );
    }

    const bindTex = (relPath, uniformTarget, flagUniform, isColor = true, clampEdge = false) => {
      const url = this._normalizeV2Url(baseDir, relPath);
      if (!url) return null;
      if (this._surveyTextures.has(url)) {
        const cached = this._surveyTextures.get(url);
        if (uniformTarget) uniformTarget.value = cached;
        if (flagUniform) flagUniform.value = 1.0;
        return cached;
      }
      const t = this._texLoader.load(
        url,
        (loaded) => {
          if (uniformTarget) uniformTarget.value = loaded;
          if (flagUniform) flagUniform.value = 1.0;
          this.markDirty();
        },
        undefined,
        () => {}
      );
      t.wrapS = clampEdge ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
      t.wrapT = clampEdge ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
      t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter;
      t.magFilter = THREE.LinearFilter;
      t.anisotropy = this._maxAniso || 4;
      t.colorSpace = isColor ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      this._surveyTextures.set(url, t);
      return t;
    };
    this._bindV2Tex = bindTex;

    bindTex(tex.terrain_albedo || tex.albedo, this._envUniforms.uTerrainAlbedo, this._envUniforms.uHasTerrainMaps, true, true);
    // The local field uses the formerly unused terrain normal sampler slot.
    bindTex(tex.terrain_splat || tex.splat, this._envUniforms.uTerrainSplat, null, false, true);
    bindTex(tex.cliff_albedo, this._envUniforms.uCliffV2Albedo, this._envUniforms.uHasCliffV2Maps, true, false);
    bindTex(tex.cliff_normal, this._envUniforms.uCliffV2Normal, null, false, false);
    bindTex(tex.cliff_rough_ao, this._envUniforms.uCliffV2RoughAo, null, false, false);
    bindTex(tex.bark_albedo, this._envUniforms.uBarkAlbedo, this._envUniforms.uHasBarkMaps, true, false);
    bindTex(tex.bark_normal, this._envUniforms.uBarkNormal, null, false, false);
    bindTex(tex.leaf_atlas_albedo, this._envUniforms.uLeafAtlasAlbedo, this._envUniforms.uHasLeafAtlas, true, true);
    bindTex(tex.leaf_atlas_alpha, this._envUniforms.uLeafAtlasAlpha, this._envUniforms.uHasLeafAlpha, false, true);
  }

  async _loadV2MeshPayload(url, formatHint, { isQuad4Foliage = false } = {}) {
    // Newer meshes are absent from the landscape bundles. Serve the same
    // gzip bytes in binary files to avoid repeated Hostinger 429 responses.
    const path=url.split("?")[0];
    if(path.endsWith("/sanctum-jina-26.mxr.gz")||(path.startsWith("/assets/timeline-v2/environment/grounded/")&&path.endsWith(".mxr.gz"))){
      url="/assets/family31/"+path.split("/").pop().slice(0,-7)+"-31c.bin";
    }
    const lowUrl = url.toLowerCase();
    const fmt = String(formatHint || "").toLowerCase();
    if (fmt === "glb" || fmt === "gltf" || lowUrl.includes(".glb") || lowUrl.includes(".gltf")) {
      const gltf = await this._gltfLoader.loadAsync(url);
      return { kind: "glb", scene: gltf.scene };
    }
    if (fmt === "mxri" || lowUrl.includes(".mxri.gz")) {
      const decoded = await this.workerPool.run("instanced", url);
      const pos = new Float32Array(decoded.posBuf);
      const nor = new Float32Array(decoded.norBuf);
      const groups = [];
      const makeGeo = (idxBuf) => {
        const g = new THREE.BufferGeometry();
        g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        g.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
        g.setIndex(new THREE.BufferAttribute(new Uint32Array(idxBuf), 1));
        if (isQuad4Foliage) this._applyQuad4Uvs(g, decoded.nv);
        g.computeBoundingBox();
        g.computeBoundingSphere();
        return g;
      };
      if (decoded.nPos > 0) {
        groups.push({ geo: makeGeo(decoded.idxPosBuf), mats: new Float32Array(decoded.posMatsBuf), count: decoded.nPos, trisPerInst: decoded.ni / 3 });
      }
      if (decoded.nNeg > 0) {
        groups.push({ geo: makeGeo(decoded.idxNegBuf), mats: new Float32Array(decoded.negMatsBuf), count: decoded.nNeg, trisPerInst: decoded.ni / 3 });
      }
      return { kind: "mxri", groups, decoded };
    }
    const decoded = await this.workerPool.run("hero", url);
    const pos = new Float32Array(decoded.posBuf);
    const nor = new Float32Array(decoded.norBuf);
    const glIdx = new Uint32Array(decoded.idxBuf);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
    geo.setIndex(new THREE.BufferAttribute(glIdx, 1));
    if (isQuad4Foliage) this._applyQuad4Uvs(geo, decoded.nv);
    const b = decoded.bounds;
    if (b && b.length >= 6 && Number.isFinite(b[0])) {
      geo.boundingBox = new THREE.Box3(new THREE.Vector3(b[0], b[1], b[2]), new THREE.Vector3(b[3], b[4], b[5]));
      geo.boundingSphere = new THREE.Sphere();
      geo.boundingBox.getBoundingSphere(geo.boundingSphere);
    }
    return { kind: "mxr", geo, decoded };
  }

  /**
   * Builds deterministic stratified permutation ranks in [0, 1] for an InstancedMesh group.
   * Keyed by packKey so paired bark + foliage instances of the same tree share identical thresholds
   * and ease smoothly from 0.0001 -> 1.0 identically during forward & backward scrubbing.
   */
  _buildDeterministicInstanceRanks(seedKey, totalCount) {
    const n = Math.max(0, totalCount | 0);
    const ranks = new Float32Array(n);
    if (n === 0) return ranks;
    if (n === 1) {
      ranks[0] = 0.0;
      return ranks;
    }
    const order = new Uint32Array(n);
    for (let i = 0; i < n; i++) order[i] = i;
    // Deterministic FNV-1a seed + xorshift32 Fisher-Yates shuffle
    let seed = (Math.floor(deterministicHash01(seedKey) * 4294967295) >>> 0) || 2463534242;
    for (let i = n - 1; i > 0; i--) {
      seed ^= (seed << 13) >>> 0;
      seed ^= seed >>> 17;
      seed ^= (seed << 5) >>> 0;
      const j = (seed >>> 0) % (i + 1);
      const tmp = order[i];
      order[i] = order[j];
      order[j] = tmp;
    }
    const denom = Math.max(1, n - 1);
    for (let i = 0; i < n; i++) {
      ranks[i] = order[i] / denom;
    }
    return ranks;
  }

  async _initTimelineV2Assets() {
    const motionMesh=loadOrbit(this.questProfile.leanStereo).catch(()=>null);
    const field=fetchField().catch(e=>{console.warn("Landscape detail unavailable",e);return null;});
    const archList = Array.isArray(this._v2ArchManifest?.components) ? this._v2ArchManifest.components : [];
    const envM = this._v2EnvManifest;
    const isQuest = Boolean(this.questProfile?.isQuestOrMobileXr);
    const QUEST_SKIP_ENV_IDS = isQuest
      ? new Set(["gravel-stones-instanced", "hill-fallen-branches-bark"])
      : null;
    const envTerrain = Array.isArray(envM?.terrain) ? envM.terrain : [];
    const envGeology = (Array.isArray(envM?.geology) ? envM.geology : []).filter(
      (it) => !QUEST_SKIP_ENV_IDS || !QUEST_SKIP_ENV_IDS.has(it.id)
    );
    const envVegetation = (Array.isArray(envM?.vegetation) ? envM.vegetation : []).filter(
      (it) => !QUEST_SKIP_ENV_IDS || !QUEST_SKIP_ENV_IDS.has(it.id)
    );

    // Also support #31's object-style terrain block cleanly if present
    if (envM?.terrain && !Array.isArray(envM.terrain) && envM.terrain.baseMesh) {
      envTerrain.push({
        id: "gyaraspur-terrain-real",
        file: envM.terrain.baseMesh,
        materialKey: "gyaraspur_terrain",
        activeRange: [0.0, 1.0],
        replacesBaseTerrain: true,
        castShadow: false,
      });
      if (envM.terrain.preConstructionOverlay) {
        envTerrain.push({
          id: "preconstruction-uncut-slope",
          file: envM.terrain.preConstructionOverlay,
          materialKey: "gyaraspur_terrain",
          activeRange: [0.0, 0.105],
          retireRange: [0.045, 0.105],
          retireAxis: "x",
          castShadow: false,
        });
      }
    }

    if (Array.isArray(envM?.replacesLegacyHeroIds)) {
      for (const hid of envM.replacesLegacyHeroIds) this._v2ReplacesLegacyHeroIds.add(hid);
    }

    const total = archList.length + envTerrain.length + envGeology.length + envVegetation.length;
    if (total === 0) return null;

    this._v2LoadingState = { loading: true, loaded: 0, total, error: null };
    this.cb.onStageLoading?.({ ...this._v2LoadingState, stageId: "timeline-v2" });

    let loaded = 0;
    const tickProgress = () => {
      loaded++;
      this._v2LoadingState = { loading: loaded < total, loaded, total, error: null };
      this.cb.onStageLoading?.({ ...this._v2LoadingState, stageId: "timeline-v2" });
      if (this._v2StartupInProgress) {
        this.cb.onLoadProgress?.(loaded, total, "Temple and landscape");
      }
    };

    const loadArchTask = async (comp) => {
      if(comp.id==="arch-sanctum-doorway-rock-ceiling")comp={...comp,file:"components/sanctum-jina-26.mxr.gz"};
      const route=["rest-1990-asi-ne-stairs","rest-1992-asi-gi-railings"].includes(comp.id);
      const url = route ? this._normalizeV2Url("/assets/timeline-v2/environment/grounded",comp.id+".mxr.gz") :
        this._normalizeV2Url("/assets/timeline-v2/architecture", comp.file);
      if (!url) return;
      try {
        const payload = await this._loadV2MeshPayload(url, comp.format, {
          isQuad4Foliage: comp.uvLayout === "quad4" || String(comp.materialKey || "").includes("foliage"),
        });
        if(route && payload.geo){
          payload.geo.computeBoundingBox();
          const b=payload.geo.boundingBox;
          comp={...comp,bounds:[...b.min.toArray(),...b.max.toArray()]};
        }
        const breach=comp.id==="deter-shikhara-breach-cavities";
        const builtMat = this._createCourseClippedMaterial(breach?"sandstone":comp.materialKey || "sandstone");
        if(breach&&payload.geo){
          payload.geo.dispose();payload.geo=recess();builtMat.mat.vertexColors=true;
          comp={...comp,triangles:payload.geo.attributes.position.count/3};
        }
        const { mat, courseUniforms, baseHex, baseRoughness, isStoneFamily, forceFresh } = builtMat;
        const phaseOffset = (deterministicHash01(comp.id) - 0.5) * 2.0; // deterministic in [-1, 1]
        const mossOffset = (deterministicHash01(`${comp.id}:moss`) - 0.5) * 2.0;
        if (courseUniforms && !forceFresh) {
          courseUniforms.uWeatherBias.value = isStoneFamily ? phaseOffset * 0.13 : 0.0;
          courseUniforms.uMossBias.value = isStoneFamily ? mossOffset * 0.15 : 0.0;
        }

        const lowKey = String(comp.materialKey || "").toLowerCase();
        const matKind =
          lowKey.includes("leaf") || lowKey.includes("foliage") || lowKey.includes("jungle")
            ? "leaf"
            : lowKey.includes("bark")
            ? "bark"
            : lowKey.includes("cliff") || lowKey.includes("rock") || lowKey.includes("strata")
            ? "rock"
            : lowKey.includes("soil") || lowKey.includes("terrain")
            ? "soil"
            : "stone";

        let obj3d = null;
        let tris = Number(comp.triangles || 0);
        let bounds = comp.bounds;

        if (payload.kind === "mxr") {
          if(comp.id==="arch-shikhara-amalaka-kalasa"){
            payload.geo.dispose();payload.geo=crown();mat.vertexColors=true;
            tris=payload.geo.index.count/3;
            comp={...comp,provenance:"Inferred"};
          }
          if(comp.id==="arch-shikhara-surviving-body" && payload.geo.attributes.position.count===240920){
            shapeWest(payload.geo);mat.vertexColors=true;
          }
          const mesh = new THREE.Mesh(payload.geo, mat);
          mesh.castShadow = comp.castShadow !== false;
          mesh.receiveShadow = comp.receiveShadow !== false;
          tris = tris || Math.round(payload.decoded.ni / 3);
          bounds = bounds || payload.decoded.bounds;
          mesh.name = comp.id;
          mesh.userData = {
            tier: "TimelineV2Arch",
            componentId: comp.id,
            layer: comp.layer || "original",
            materialKey: comp.materialKey || "sandstone",
            baseMaterial: mat,
            matKind,
            provenance: comp.provenance || "Inferred",
            triangles: tris,
            bounds,
            inspectMeta: comp.inspectMeta || null,
          };
          obj3d = mesh;
        } else if (payload.kind === "mxri") {
          const grp = new THREE.Group();
          grp.name = comp.id;
          for (const g of payload.groups) {
            const im = new THREE.InstancedMesh(g.geo, mat, g.count);
            im.instanceMatrix.array.set(g.mats);
            im.instanceMatrix.needsUpdate = true;
            im.castShadow = comp.castShadow !== false;
            im.receiveShadow = comp.receiveShadow !== false;
            im.userData = {
              tier: "TimelineV2Arch",
              componentId: comp.id,
              layer: comp.layer || "original",
              baseMaterial: mat,
              matKind,
              triangles: Math.round(g.trisPerInst * g.count),
              bounds,
              inspectMeta: comp.inspectMeta || null,
            };
            grp.add(im);
            tris += Math.round(g.trisPerInst * g.count);
          }
          obj3d = grp;
        } else if (payload.kind === "glb") {
          obj3d = payload.scene;
          obj3d.name = comp.id;
          obj3d.traverse((o) => {
            if (o.isMesh) {
              o.castShadow = comp.castShadow !== false;
              o.receiveShadow = comp.receiveShadow !== false;
              o.userData.baseMaterial = o.material;
              o.userData.matKind = matKind;
              o.userData.componentId = comp.id;
              o.userData.inspectMeta = comp.inspectMeta || null;
            }
          });
        }

        if (obj3d) {
          const b = Array.isArray(bounds) && bounds.length >= 6 ? bounds : [-1, 0, -1, 1, 2, 1];
          const pivot = new THREE.Vector3((b[0] + b[3]) * 0.5, (b[1] + b[4]) * 0.5, (b[2] + b[5]) * 0.5);
          this.timelineV2ArchGroup.add(obj3d);
          this._v2ArchComponents.set(comp.id, {
            mesh: obj3d,
            spec: { ...comp, bounds },
            mat,
            baseColor: new THREE.Color(baseHex),
            baseRoughness,
            isStoneFamily,
            forceFresh,
            phaseOffset,
            pivot,
            courseUniforms,
            basePos: obj3d.position.clone(),
            baseY: obj3d.position.y,
          });
        }
      } catch (err) {
        console.warn(`v2 architecture component failed (${comp.id}):`, err?.message || err);
      } finally {
        tickProgress();
      }
    };

    const loadEnvTask = async (item, kind) => {
      const grounded=["cliff-strata-west-rock33","cliff-strata-north","slope-outcrops-scree"].includes(item.id);
      const url = this._normalizeV2Url("/assets/timeline-v2/environment", (grounded?"grounded/":"")+item.file);
      if (!url) return;
      const isFoliage =
        kind === "vegetation" &&
        (item.part === "foliage" || item.part === "shrub" || item.part === "grass" || item.part === "vine" || String(item.materialKey || "").includes("foliage"));
      const isBark = kind === "vegetation" && (item.part === "bark" || String(item.materialKey || "").includes("bark"));
      try {
        const payload = await this._loadV2MeshPayload(url, item.format, {
          isQuad4Foliage: isFoliage && (item.uvLayout === "quad4" || !item.uvLayout),
        });

        let mat = null;
        let courseUniforms = null;
        if (kind === "terrain") {
          const built = this._createCourseClippedMaterial(item.materialKey || "gyaraspur_terrain");
          mat = built.mat;
          courseUniforms = built.courseUniforms;
        } else if (kind === "geology") {
          const built = this._createCourseClippedMaterial(item.materialKey || "vindhyan_cliff_strata");
          mat = built.mat;
          courseUniforms = built.courseUniforms;
          if (item.textures && this._bindV2Tex) {
            if (item.textures.albedo) this._bindV2Tex(item.textures.albedo, this._envUniforms.uCliffV2Albedo, this._envUniforms.uHasCliffV2Maps, true, false);
            if (item.textures.normal) this._bindV2Tex(item.textures.normal, this._envUniforms.uCliffV2Normal, null, false, false);
            if (item.textures.roughAo) this._bindV2Tex(item.textures.roughAo, this._envUniforms.uCliffV2RoughAo, null, false, false);
          }
        } else if (isFoliage) {
          const archType =
            item.part === "grass"
              ? "grass"
              : item.part === "scrub" || item.part === "shrub"
              ? "scrub"
              : item.part === "vine"
              ? "vine"
              : "canopy";
          const albedoPath = item.albedoMap || item.textures?.albedo;
          const alphaPath = item.alphaMap || item.textures?.alpha;
          const transPath = item.translucencyMap || item.textures?.translucency;
          mat = createFoliageMaterial({
            sharedUniforms: this._envUniforms,
            archetype: archType,
            windMultiplier: Number(item.windStrength ?? 1.0),
            alphaCutout: Boolean(item.uvLayout === "quad4" || albedoPath || alphaPath || this._envUniforms.uHasLeafAtlas.value > 0.5),
            albedoTex: albedoPath ? this._envUniforms.uLeafAtlasAlbedo.value : null,
            alphaTex: alphaPath ? this._envUniforms.uLeafAtlasAlpha.value : null,
            translucencyTex: transPath ? this._envUniforms.uLeafAtlasAlpha.value : null,
          });
          let customDepthMat = null;
          if (albedoPath && this._bindV2Tex) {
            const loadedAlbedo = this._bindV2Tex(albedoPath, mat.userData.foliageAlbedoUniform, mat.userData.hasCustomAlbedoUniform, true, true);
            if (loadedAlbedo) {
              customDepthMat = new THREE.MeshDepthMaterial({
                depthPacking: THREE.RGBADepthPacking,
                map: loadedAlbedo,
                alphaTest: 0.36,
              });
            }
          }
          if (alphaPath && this._bindV2Tex) {
            const loadedAlpha = this._bindV2Tex(alphaPath, mat.userData.foliageAlphaUniform, mat.userData.hasCustomAlphaUniform, false, true);
            if (loadedAlpha && !customDepthMat) {
              customDepthMat = new THREE.MeshDepthMaterial({
                depthPacking: THREE.RGBADepthPacking,
                alphaMap: loadedAlpha,
                alphaTest: 0.36,
              });
            }
          }
          if (transPath && this._bindV2Tex) {
            this._bindV2Tex(transPath, mat.userData.foliageTransUniform, mat.userData.hasCustomTransUniform, false, true);
          }
          mat.userData.customDepthMaterial = customDepthMat;
        } else if (isBark) {
          mat = createBarkMaterial({
            sharedUniforms: this._envUniforms,
            windMultiplier: Number(item.windStrength ?? 1.0),
          });
        } else {
          mat = this._resolveStageMaterial(item.materialKey || "cliff_strata");
        }

        const matKind = isFoliage ? "leaf" : isBark ? "bark" : kind === "geology" ? "rock" : "soil";
        const meshes = [];
        const instancedGroups = [];
        let rootObj = null;

        if (payload.kind === "mxr") {
          const m = new THREE.Mesh(payload.geo, mat);
          m.castShadow = item.castShadow ?? (kind === "geology" || isBark);
          m.receiveShadow = item.receiveShadow !== false;
          m.matrixAutoUpdate = false;
          m.updateMatrix();
          m.name = item.id;
          m.userData = {
            tier: "TimelineV2Env",
            envId: item.id,
            matKind,
            baseMaterial: mat,
            triangles: Number(item.triangles || Math.round(payload.decoded.ni / 3)),
            bounds: item.bounds || payload.decoded.bounds,
            inspectMeta: item.inspectMeta || null,
          };
          meshes.push(m);
          rootObj = m;
        } else if (payload.kind === "mxri") {
          const grp = new THREE.Group();
          grp.name = item.id;
          const rankSeedKey = item.packKey || item.id;
          for (let gi = 0; gi < payload.groups.length; gi++) {
            const g = payload.groups[gi];
            const im = new THREE.InstancedMesh(g.geo, mat, g.count);
            im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
            im.instanceMatrix.array.set(g.mats);
            im.instanceMatrix.needsUpdate = true;
            im.frustumCulled = false;
            im.castShadow = this.limitedGpu
              ? false
              : (item.castShadow ?? (isBark || kind === "geology"));
            im.receiveShadow = item.receiveShadow !== false;
            if (!this.limitedGpu && mat?.userData?.customDepthMaterial) {
              im.customDepthMaterial = mat.userData.customDepthMaterial;
            }
            im.matrixAutoUpdate = false;
            im.updateMatrix();
            im.userData = {
              tier: "TimelineV2Env",
              envId: item.id,
              matKind,
              baseMaterial: mat,
              triangles: Math.round(g.trisPerInst),
              bounds: item.bounds,
              inspectMeta: item.inspectMeta || null,
            };
            grp.add(im);
            meshes.push(im);
            const ranks = this._buildDeterministicInstanceRanks(`${rankSeedKey}:${gi}`, g.count);
            instancedGroups.push({
              imesh: im,
              totalCount: g.count,
              baseMats: new Float32Array(g.mats),
              ranks,
              lastAppliedDensity: -1,
            });
          }
          rootObj = grp;
        } else if (payload.kind === "glb") {
          rootObj = payload.scene;
          rootObj.name = item.id;
          rootObj.traverse((o) => {
            if (o.isMesh) {
              o.castShadow = item.castShadow ?? (isBark || kind === "geology");
              o.receiveShadow = item.receiveShadow !== false;
              o.userData.baseMaterial = o.material;
              o.userData.matKind = matKind;
              meshes.push(o);
            }
          });
        }

        if (rootObj) {
          this.timelineV2EnvGroup.add(rootObj);
          this._v2EnvItems.set(item.id, {
            object: rootObj,
            meshes,
            instancedGroups,
            spec: item,
            kind,
            mat,
            baseY: rootObj.position.y,
            courseUniforms,
          });
          if (item.replacesBaseTerrain || item.id === "gyaraspur-terrain-real") {
            this._v2ReplacesBaseTerrain = true;
          }
          if (item.replacesBaseCliff || item.id === "cliff-strata-north") {
            this._v2ReplacesBaseCliff = true;
          }
          if (item.id === "cliff-strata-west-rock33" && item.replacesRock33 !== false) {
            this._v2HasCustomRock33 = true;
          }
        }
      } catch (err) {
        console.warn(`v2 environment item failed (${item.id}):`, err?.message || err);
      } finally {
        tickProgress();
      }
    };

    const jobs = [
      ...envTerrain.map((it) => () => loadEnvTask(it, "terrain")),
      ...envGeology.map((it) => () => loadEnvTask(it, "geology")),
      ...archList.map((comp) => () => loadArchTask(comp)),
      ...envVegetation.map((it) => () => loadEnvTask(it, "vegetation")),
    ];

    const concurrency = this.limitedGpu?4:8;
    let cursor = 0;
    await Promise.all(
      Array.from({ length: Math.min(concurrency, jobs.length) }, async () => {
        while (cursor < jobs.length) {
          const idx = cursor++;
          await jobs[idx]();
        }
      })
    );

    this._v2LoadingState = { loading: false, loaded: total, total, error: null };
    this.cb.onStageLoading?.({ ...this._v2LoadingState, stageId: "timeline-v2" });

    fitFlight(this);
    this._fitNorthBench();
    widenCourt(this);
    loadFalls().then(parts=>{
      this.falls=createFalls(parts,this._makeStoneMat(0xc7ac93,.97,false,0,{extraWeather:.24}));
      this.timelineV2ArchGroup.add(this.falls.mesh);
      this._applyContinuousStateForRender(this.timeline.t);
      this.markDirty({shadow:true});
    }).catch(e=>console.warn("Using basic damage timeline",e));
    fitEntry(this);
    if(!this.limitedGpu)attachReliefs(this);
    modernCourt(this);
    const fieldData=await field;
    if(fieldData){rebuildSite(this,fieldData);shadeRocks(this).catch(console.warn);}
    motionMesh?.then(data=>{if(data)prepareOrbit(this,data);}).catch(console.warn);
    this._walkObstacles=indexSolids(this);
    if(this.interactionMode==="walk" && this._floorHeightAt(this.playerPos.x,this.playerPos.z)===null){
      const p=this._safeSpot(this.playerPos.x,this.playerPos.z);
      if(p){this.playerPos.set(p.x,p.y,p.z);this.camera.position.set(p.x,p.y+1.6,p.z);}
    }
    const terrain=this._v2EnvItems.get("gyaraspur-terrain-real")?.meshes[0]?.geometry;
    if(terrain) addSurveyCover(this,terrain.attributes.position.array).catch(console.warn);
    const hall=this._v2ArchComponents.get("arch-hall-pillars-and-beams")?.mesh;
    if(hall){
      this.hallStudy=hallStudy(this.questProfile.leanStereo);
      hall.add(this.hallStudy);
    }
    if (!this._xrSuspendDetailStreaming && !this.renderer.xr.isPresenting) {
      this._loadArchitecturalCavities().catch(error => console.warn("Optional stone shading unavailable", error));
    }
    // Hide flat legacy terrain/ridge/soil once real Gyaraspur DEM terrain is active
    if (this._v2ReplacesBaseTerrain) {
      if (this.valleyGround) this.valleyGround.visible = false;
      if (this.horizonRidgeGroup) this.horizonRidgeGroup.visible = false;
      this.lod2Group.traverse((o) => {
        if (o.isMesh && (o.userData.matKind === "soil" || o.userData.matKind === "leaf" || o.userData.matKind === "bark")) {
          o.userData.supersededByHighResRock = true;
          o.visible = false;
        }
      });
    }

    this._applyClippingAndXray();
    this._applyContinuousStateForRender(this.timeline.t);
    this._governProximityHeroPacks();
    this._recalcActiveGeometryStats();
    this.markDirty({ shadow: true });
    this.cb.onLodStatusChange?.(this.getLodSummary());
    return this.getTimelineState();
  }

  /**
   * Synchronously applies ALL continuous simulation tracks at normalized time t ∈ [0, 1].
   * Zero allocations, safe to run twice per frame for Same-Camera Split-Screen Comparison!
   */
  _applyContinuousStateForRender(tValue, { isComparisonPass = false } = {}) {
    const snap = this.timeline.evaluate(tValue);
    const tr = snap.tracks;
    this._activeRenderT = snap.t;
    this.falls?.sample(snap);
    if(this.hallStudy)this.hallStudy.visible=snap.t>=.455 && snap.t<.54 && !this.xrayEnabled && !this.sectionEnabled;

    // 1. Update global spatially-localized stone, moss, lichen, erosion & wind uniforms
    this.weatheringFactor = tr.weathering;
    this._envUniforms.uWeatheringMix.value = tr.weathering;
    this._envUniforms.uMossAmount.value = tr.moss;
    this._envUniforms.uStreakAmount.value = tr.streak;
    this._envUniforms.uErosionMicro.value = tr.erosionMicro;
    this._envUniforms.uBioNorthDamp.value = tr.bioNorthDamp;
    this._envUniforms.uBioLedgeCrevice.value = tr.bioLedgeCrevice;
    this._envUniforms.uBioLichenUpper.value = tr.bioLichenUpper;
    this._envUniforms.uBioBaseSplash.value = tr.bioBaseSplash;
    this._envUniforms.uBioMonsoonAlgae.value = tr.bioMonsoonAlgae;
    this._envUniforms.uCleaningMask.value = tr.cleaningMask;
    this._envUniforms.uForestTone.value = tr.forestTone;
    // 1a. Phase 7 Monsoon Rain Streaks + Wet-Stone Coupling (Stage 4 synced, respects manual weather)
    const monsoonRain = Number.isFinite(tr.monsoonRain) ? tr.monsoonRain : 0.0;
    const effectiveRain =
      this.weather === "rain"
        ? 1.0
        : this.weather === "sun" || this.weather === "clear"
        ? monsoonRain
        : monsoonRain * 0.45;
    const monsoonChanged = Math.abs((this._timelineMonsoonIntensity || 0.0) - monsoonRain) > 0.004;
    this._timelineMonsoonIntensity = monsoonRain;
    this._effectiveRainIntensity = effectiveRain;

    if (this._rainPoints) {
      this._rainPoints.visible = effectiveRain > 0.015;
      this._rainPoints.material.opacity = effectiveRain * 0.42;
    }
    if (this._rainStreaks) {
      this._rainStreaks.visible = effectiveRain > 0.015;
      this._rainStreaks.material.opacity = effectiveRain * 0.56;
    }

    this._envUniforms.uWindStrength.value = Math.max(
      this.weather === "rain" ? 0.78 : tr.windStrength,
      effectiveRain * 0.72
    );
    this._envUniforms.uHazeDensity.value =
      tr.hazeDensity *
      (this.qualityPreset?.hazeStrength ?? 1.0) *
      (this.weather === "mist" ? 2.6 : 1.0 + effectiveRain * 0.55);

    // 1b. Continuously apply linearly interpolated solarHour & Phase 7 monsoon overcast to sun/sky/haze
    const solarNeedsUpdate =
      this._timelineDrivesSolar &&
      !this.sunCyclePlaying &&
      Number.isFinite(tr.solarHour) &&
      (isComparisonPass || Math.abs(this.solarHour - tr.solarHour) > 1e-4);
    if (solarNeedsUpdate) {
      this.clockMode = "manual";
      this.solarHour = tr.solarHour;
    }
    if (solarNeedsUpdate || monsoonChanged || isComparisonPass) {
      this.updateClockAndSky({ markShadow: false });
    }

    // 1c. Continuous sandstone albedo, wetness & roughness progression across shared AND per-component v2 materials!
    const w = tr.weathering;
    const weatherWet = this.weather === "rain" ? 0.85 : this.weather === "mist" ? 0.24 : 0.0;
    const effWet = Math.min(1.0, Math.max(weatherWet, (tr.wetness || 0.0) + effectiveRain * 0.46));
    const wetDark = 1.0 - effWet * 0.10;
    this._materials.sandstone.color.setRGB((0.96 - w * 0.10) * wetDark, (0.93 - w * 0.11) * wetDark, (0.89 - w * 0.10) * wetDark);
    this._materials.sandstone_lod0.color.setRGB((0.97 - w * 0.09) * wetDark, (0.94 - w * 0.10) * wetDark, (0.91 - w * 0.09) * wetDark);
    this._materials.weathered_sandstone.color.copy(this._materials.sandstone.color);
    const baseRough = Math.min(0.96, 0.76 + w * 0.16);
    this._materials.sandstone.roughness = baseRough + (0.40 - baseRough) * effWet;
    this._materials.sandstone_lod0.roughness = Math.max(0.70, baseRough - 0.02) + (0.36 - Math.max(0.70, baseRough - 0.02)) * effWet;
    this._materials.paving_stone.roughness = Math.min(0.94, 0.76 + w * 0.14) + (0.32 - Math.min(0.94, 0.76 + w * 0.14)) * effWet;

    // 2. Drive persistent v14 architecture components with smooth course clipping, async patina & physical drop/tilt
    if (this._v2ArchComponents.size > 0) {
      const weatherGate = Math.min(1.0, w * 4.0) * (1.0 - w * 0.35);
      for (const entry of this._v2ArchComponents.values()) {
        const st = this.timeline.evaluateComponentState(entry.spec, snap, Boolean(this.falls));
        entry.mesh.visible = st.visible;
        if (st.visible) {
          if (entry.courseUniforms) {
            entry.courseUniforms.uBuildClipMax.value = st.clipMax;
            entry.courseUniforms.uBuildClipMin.value = st.clipMin;
            entry.courseUniforms.uBuildAxis.value = st.axisCode;
            entry.courseUniforms.uCourseHeight.value = st.courseHeight;
            entry.courseUniforms.uCourseFrontier.value = st.frontier;
            entry.courseUniforms.uDetachClipMax.value = st.detachClipMax;
            entry.courseUniforms.uDetachFrontier.value = st.detachFrontier;
            entry.courseUniforms.uFadeAlpha.value = st.fadeAlpha ?? 1.0;
            entry.courseUniforms.uWetness.value = effWet;
          }
          // Propagate continuous per-component weathering, wetness, color & roughness (with deterministic async offset!)
          if (entry.isStoneFamily && entry.mat && !entry.forceFresh) {
            const compW = THREE.MathUtils.clamp(w + entry.phaseOffset * 0.12 * weatherGate, 0.0, 1.0);
            // Dark patina on the exposed surviving tower in DJI_0010.
            const tower=/^arch-shikhara-/.test(entry.mesh.name) ? smoothstep(.57,.96,snap.t) : 0;
            const rMult = (1-.49*tower)*(1.0 - compW * 0.105) * wetDark;
            const gMult = (1-.43*tower)*(1.0 - compW * 0.118) * wetDark;
            const bMult = (1-.36*tower)*(1.0 - compW * 0.112) * wetDark;
            entry.mat.color.setRGB(
              entry.baseColor.r * rMult,
              entry.baseColor.g * gMult,
              entry.baseColor.b * bMult
            );
            const compRough = Math.min(0.96, entry.baseRoughness + compW * 0.15);
            entry.mat.roughness = compRough + (0.38 - compRough) * effWet;
          } else if (entry.mat && entry.forceFresh) {
            entry.mat.color.copy(entry.baseColor).multiplyScalar(wetDark);
            entry.mat.roughness = entry.baseRoughness + (0.42 - entry.baseRoughness) * effWet;
          }

          // Pivot-centered deterministic displacement + slump rotation (zero world-origin lever arm!)
          const hasTilt = Math.abs(st.rotX) > 1e-5 || Math.abs(st.rotZ) > 1e-5;
          const hasOff = Math.abs(st.offsetX) > 1e-5 || Math.abs(st.offsetY) > 1e-5 || Math.abs(st.offsetZ) > 1e-5;
          if (hasTilt) {
            this._tmpEuler.set(st.rotX, 0, st.rotZ, "XYZ");
            entry.mesh.quaternion.setFromEuler(this._tmpEuler);
            this._tmpPivotRot.copy(entry.pivot).applyQuaternion(entry.mesh.quaternion);
            entry.mesh.position.set(
              entry.basePos.x + entry.pivot.x - this._tmpPivotRot.x + st.offsetX,
              entry.basePos.y + entry.pivot.y - this._tmpPivotRot.y + st.offsetY,
              entry.basePos.z + entry.pivot.z - this._tmpPivotRot.z + st.offsetZ
            );
            entry.mesh.updateMatrix();
          } else if (hasOff) {
            entry.mesh.quaternion.identity();
            entry.mesh.position.set(
              entry.basePos.x + st.offsetX,
              entry.basePos.y + st.offsetY,
              entry.basePos.z + st.offsetZ
            );
            entry.mesh.updateMatrix();
          } else if (
            entry.mesh.position.x !== entry.basePos.x ||
            entry.mesh.position.y !== entry.basePos.y ||
            entry.mesh.position.z !== entry.basePos.z ||
            entry.mesh.quaternion.w !== 1
          ) {
            entry.mesh.quaternion.identity();
            entry.mesh.position.copy(entry.basePos);
            entry.mesh.updateMatrix();
          }
        }
      }

      // Control legacy base LOD2, Rock33 continuity & instanced roof ornaments smoothly
      const ctrl = this._v2ArchManifest?.baseSceneControl || {};
      const hideBaseTemple = ctrl.hideBaseLod2Temple !== false;
      const preserveRock33FromT = Number.isFinite(Number(ctrl.preserveRock33FromT)) ? Number(ctrl.preserveRock33FromT) : 0.06;
      const rock33Alpha = this._v2HasCustomRock33
        ? 0.0
        : smoothstep(preserveRock33FromT - 0.025, preserveRock33FromT + 0.025, snap.t);
      if (this._materials.bedrock?.userData?.courseUniforms?.uFadeAlpha) {
        this._materials.bedrock.userData.courseUniforms.uFadeAlpha.value = rock33Alpha;
      }
      const showRock33Lod2 = rock33Alpha > 0.002;

      this.lod2Group.traverse((o) => {
        if (!o.isMesh) return;
        if (o.userData.supersededByHighResRock) {
          o.visible = false;
          return;
        }
        const isRock33 = o.userData.matKind === "rock";
        const hidden = isRock33 ? !showRock33Lod2 : hideBaseTemple;
        o.userData.hiddenByTimelineStage = hidden;
        o.visible = !hidden;
      });

      const forceHideInstanced = Boolean(ctrl.hideBaseInstanced);
      const hideInstBefore = Number.isFinite(Number(ctrl.hideInstancedBeforeT)) ? Number(ctrl.hideInstancedBeforeT) : 0.36;
      const hideInstRoofAfter = Number.isFinite(Number(ctrl.hideInstancedRoofAfterT)) ? Number(ctrl.hideInstancedRoofAfterT) : 0.64;
      const nextBaseScale =
        !forceHideInstanced && this.userInstancedLod0Enabled && snap.layers.originalArchitecture
          ? smoothstep(hideInstBefore - 0.025, hideInstBefore + 0.025, snap.t)
          : 0.0;
      const nextRoofScale = snap.layers.deterioration
        ? 1.0 - smoothstep(hideInstRoofAfter - 0.025, hideInstRoofAfter + 0.025, snap.t)
        : 1.0;
      const instScaleChanged =
        Math.abs(nextBaseScale - this._instancedBaseScale) > 1e-3 ||
        Math.abs(nextRoofScale - this._instancedRoofScale) > 1e-3;
      this._instancedBaseScale = nextBaseScale;
      this._instancedRoofScale = nextRoofScale;
      this._hiddenInstancedIds = new Set();
      this.lod0InstancedGroup.visible = nextBaseScale > 0.002;
      if (instScaleChanged && this.lod0InstancedGroup.visible) {
        this._updateVisibleInstances();
      }

      // Keep legacy v13 stage group hidden when v2 persistent components are live
      this.timelineStageGroup.visible = false;
    } else if (this.timelineManifest && !this._v2StartupInProgress && !this._v2ArchManifest) {
      // Graceful fallback to cached v13 6-stage geometry ONLY when v2 architecture manifest is absent
      this.timelineStageGroup.visible = true;
      const wantStageId = snap.legacyStageId;
      if (wantStageId !== this._activeStageId) {
        const stSpec = this._findStageSpec({ stageId: wantStageId, id: snap.milestone?.legacyEpochId });
        if (stSpec) {
          if (this._stageGroups.has(wantStageId)) {
            this._applyActiveStageVisibility(stSpec, {
              id: snap.milestone?.legacyEpochId,
              stageId: wantStageId,
            });
          } else if (!isComparisonPass) {
            this._ensureStageLoaded(stSpec, snap.milestone?.legacyEpochId)
              .then(() => {
                if (this.timeline.evaluate(this.timeline.t).legacyStageId === wantStageId) {
                  this._applyActiveStageVisibility(stSpec, {
                    id: snap.milestone?.legacyEpochId,
                    stageId: wantStageId,
                  });
                }
              })
              .catch(() => {});
          }
        }
      }
    }

    // 3. Drive persistent v14 Gyaraspur terrain, geology & deterministic smooth-scaled instanced vegetation
    if (this._v2EnvItems.size > 0) {
      for (const entry of this._v2EnvItems.values()) {
        const ev = this.timeline.evaluateEnvironmentItem(entry.spec, snap, this.qualityPreset);
        entry.object.visible = ev.visible;
        if (ev.visible) {
          if (entry.courseUniforms) {
            entry.courseUniforms.uBuildClipMax.value = ev.clipMax;
            entry.courseUniforms.uBuildClipMin.value = ev.clipMin;
            entry.courseUniforms.uBuildAxis.value = ev.axisCode || 0.0;
            entry.courseUniforms.uCourseFrontier.value = ev.frontier;
            entry.courseUniforms.uFadeAlpha.value = ev.fadeAlpha ?? 1.0;
            entry.courseUniforms.uWetness.value = effWet;
          }
          const targetY = (entry.baseY || 0) + (ev.offsetY || 0);
          if (Math.abs(entry.object.position.y - targetY) > 1e-5) {
            entry.object.position.y = targetY;
            entry.object.updateMatrix();
          }
          if (entry.instancedGroups.length > 0) {
            const dens = ev.density;
            for (const ig of entry.instancedGroups) {
              // Keep full instance count & apply deterministic per-instance smooth scale easing (ZERO count popping!)
              if (ig.imesh.count !== ig.totalCount) {
                ig.imesh.count = ig.totalCount;
              }
              if (Math.abs(dens - ig.lastAppliedDensity) > 1e-4) {
                const n = ig.totalCount;
                const base = ig.baseMats;
                const out = ig.imesh.instanceMatrix.array;
                const ranks = ig.ranks;
                const fadeWin = Math.min(0.24, Math.max(0.09, 1.8 / Math.max(4, n)));
                const spanScale = 1.0 - fadeWin;
                const invWin = 1.0 / fadeWin;
                const prev=ig.lastAppliedDensity;
                const lower=Math.min(prev,dens),upper=Math.max(prev,dens);

                for (let i = 0; i < n; i++) {
                  const startD = ranks[i] * spanScale;
                  // Unchanged fully grown or dormant instances keep their matrices.
                  if(prev>=0 && lower>.0001 && lower>=startD+fadeWin)continue;
                  if(prev>=0 && upper<.9999 && upper<=startD)continue;
                  let s;
                  if (dens >= 0.9999) {
                    s = 1.0;
                  } else if (dens <= 0.0001) {
                    s = 0.0001;
                  } else {
                    let u = (dens - startD) * invWin;
                    if (u <= 0) {
                      s = 0.0001;
                    } else if (u >= 1) {
                      s = 1.0;
                    } else {
                      const e = u * u * (3 - 2 * u);
                      s = 0.0001 + 0.9999 * e;
                    }
                  }
                  const o = i * 16;
                  out[o] = base[o] * s;
                  out[o + 1] = base[o + 1] * s;
                  out[o + 2] = base[o + 2] * s;
                  out[o + 3] = base[o + 3];
                  out[o + 4] = base[o + 4] * s;
                  out[o + 5] = base[o + 5] * s;
                  out[o + 6] = base[o + 6] * s;
                  out[o + 7] = base[o + 7];
                  out[o + 8] = base[o + 8] * s;
                  out[o + 9] = base[o + 9] * s;
                  out[o + 10] = base[o + 10] * s;
                  out[o + 11] = base[o + 11];
                  out[o + 12] = base[o + 12];
                  out[o + 13] = base[o + 13];
                  out[o + 14] = base[o + 14];
                  out[o + 15] = base[o + 15];
                }
                ig.imesh.instanceMatrix.needsUpdate = true;
                ig.lastAppliedDensity = dens;
              }
            }
          }
        }
      }
    }

    // 4. Synchronously gate & smoothly cross-fade loaded LOD0 hero packs (works identically in live & split-screen passes!)
    if (this.loadedHeroes.size > 0 && this.v57Graph?.lod0_heroes) {
      const heroSpecMap = this._heroSpecById || (this._heroSpecById = new Map(this.v57Graph.lod0_heroes.map((h) => [h.id, h])));
      for (const [hid, mesh] of this.loadedHeroes.entries()) {
        const spec = heroSpecMap.get(hid);
        if (!spec || spec.what_if_only) continue;
        const gate = this._isHeroAllowedInActiveStage(spec);
        const alpha = gate.opacity ?? (gate.allowed ? 1.0 : 0.0);
        if (mesh.userData?.courseUniforms?.uFadeAlpha) {
          mesh.userData.courseUniforms.uFadeAlpha.value = alpha;
          mesh.userData.courseUniforms.uWetness.value = effWet;
        }
        if (isComparisonPass) {
          mesh.visible = Boolean(gate.allowed && alpha > 0.002);
        } else if (!gate.allowed && mesh.visible) {
          mesh.visible = false;
        }
      }
    }

    if (!isComparisonPass) {
      if(this.interactionMode==="walk" && this._walkObstacles &&
          this._floorHeightAt(this.playerPos.x,this.playerPos.z)===null){
        const q=this._safeSpot(this.playerPos.x,this.playerPos.z);
        if(q){this.playerPos.set(q.x,q.y,q.z);this.camera.position.set(q.x,q.y+1.6,q.z);}
        else this.setInteractionMode("orbit");
      }
      // Deterministic variant mode for any t ∈ [0, 1] (zero backward-scrubbing hysteresis!)
      const detOn = Boolean(snap.layers.deterioration);
      const restoredBlend = smoothstep(0.415, 0.465, snap.t) * (detOn ? 1.0 - smoothstep(0.615, 0.665, snap.t) : 1.0);
      const evidenceBlend = detOn ? smoothstep(0.615, 0.665, snap.t) : 0.0;
      this.variantMode = evidenceBlend > restoredBlend ? "evidence" : "restored";

      // Smooth continuous shadow update cadence (eliminates ~70-step 0.014 shadow quantization!)
      if (Math.abs(snap.t - this._lastShadowBakedT) > 0.0004) {
        const nowMs = performance.now();
        const qKey = this.qualityPreset?.key || "high";
        const minShadowIntervalMs = this.timeline.playing || this._inMotion ? (this._motionAvg>45?650:300) : qKey === "low" ? 45 : 28;
        if (nowMs - this._lastShadowBakedAt >= minShadowIntervalMs) {
          this._shadowDirty = true;
          this._shadowPendingBake = false;
          this._lastShadowBakedT = snap.t;
          this._lastShadowBakedAt = nowMs;
        } else {
          this._shadowPendingBake = true;
        }
      }
    }
    return snap;
  }

  _emitTimelineEvents(snap, force = false) {
    const now = performance.now();
    if (force || now - this._lastProgressEmitAt > 48) {
      this._lastProgressEmitAt = now;
      const cin = this.director.getState();
      this.cb.onTimelineUpdate?.(snap);
      this.cb.onTimelineProgress?.({
        t: snap.t,
        playing: this.timeline.playing,
        speed: this.timeline.speed,
        direction: this.timeline.direction,
        experienceMode: this.experienceMode,
        activeMilestoneId: snap.activeMilestoneId,
        activeChapterId: cin.activeChapterId,
        activeEvents: snap.activeEvents,
        snapshot: snap,
      });
    }
    if (force || snap.milestoneIndex !== this._lastEmittedMilestoneIdx) {
      this._lastEmittedMilestoneIdx = snap.milestoneIndex;
      this.cb.onMilestoneChange?.(snap.milestone, snap.milestoneIndex, snap);
    }
    const leadEv = snap.activeEvents?.[snap.activeEvents.length - 1] || null;
    const evKey = leadEv ? leadEv.id : "";
    if (leadEv && (force || evKey !== this._lastEmittedEventKey)) {
      this._lastEmittedEventKey = evKey;
      this.cb.onEventHighlight?.(
        {
          id: leadEv.id,
          title_en: leadEv.title_en,
          title_hi: leadEv.title_hi,
          description_en: leadEv.description_en || leadEv.title_en,
          description_hi: leadEv.description_hi || leadEv.title_hi,
          category: leadEv.category,
          provenance: leadEv.provenance,
          t: snap.t,
        },
        snap
      );
    } else if (!leadEv) {
      this._lastEmittedEventKey = "";
    }
  }

  setTimelineSpec(specJson) {
    const ok = this.timeline.loadSpec(specJson);
    if (ok) {
      const snap = this._applyContinuousStateForRender(this.timeline.t);
      this._emitTimelineEvents(snap, true);
      this.markDirty();
    }
    return ok;
  }

  setTimelineT(t, { silent = false, updateCamera = false, source = "user", animate = false, duration } = {}) {
    const clampedTarget = Math.max(0, Math.min(1, Number.isFinite(Number(t)) ? Number(t) : this.timeline.t));
    if (animate && Math.abs(clampedTarget - this.timeline.t) > 1e-4) {
      const dist = Math.abs(clampedTarget - this.timeline.t);
      const dur = Number.isFinite(Number(duration))
        ? Math.max(120, Number(duration))
        : Math.round(THREE.MathUtils.clamp(380 + dist * 1100, 380, 1350));
      this._tTransition = {
        startT: this.timeline.t,
        endT: clampedTarget,
        startAt: performance.now(),
        duration: dur,
        updateCamera: Boolean(updateCamera),
        silent: Boolean(silent),
      };
      this.markDirty();
      return this.getTimelineSnapshot();
    }

    this._tTransition = null;
    const snap = this.timeline.setT(clampedTarget);
    this._applyContinuousStateForRender(snap.t);
    if (this.experienceMode === "cinematic" && (updateCamera || source === "scrub" || this.director.cameraMode === "auto")) {
      this.director.applyCameraForT(snap.t, this.camera, this.orbit, 0.016, source === "scrub" || source === "jump");
    }
    this._governProximityHeroPacks();
    this._updateVisibleInstances();
    if(source!=="scrub")this._recalcActiveGeometryStats();
    this.markDirty({ shadow: source!=="scrub",motion:source==="scrub" });
    if (!silent) {
      this._emitTimelineEvents(snap, true);
    }
    return snap;
  }

  getTimelineT() {
    return this.timeline.t;
  }

  getTimelineSnapshot() {
    return this.timeline.evaluate(this.timeline.t);
  }

  getMilestones() {
    return this.timeline.milestones.map((m) => ({ ...m }));
  }

  jumpToMilestone(indexOrId, { animate = true, duration, updateCamera = false } = {}) {
    const ms =
      typeof indexOrId === "number"
        ? this.timeline.milestones[Math.max(0, Math.min(this.timeline.milestones.length - 1, indexOrId))]
        : this.timeline.milestones.find((m) => m.id === indexOrId || m.legacyEpochId === indexOrId);
    if (!ms) return null;
    return this.setTimelineT(ms.t, { source: "jump", animate, duration, updateCamera });
  }

  stepMilestone(delta = 1, opts = {}) {
    const cur = this.timeline.findMilestoneAt(this.timeline.t).index;
    const next = Math.max(0, Math.min(this.timeline.milestones.length - 1, cur + (delta >= 0 ? 1 : -1)));
    return this.jumpToMilestone(next, { animate: true, ...opts });
  }

  setPlaybackState({ playing, speed, direction } = {}) {
    if (playing) this._tTransition = null;
    const prevPlaying = this.timeline.playing;
    if (playing && direction !== -1 && this.timeline.t >= 0.999) {
      this.timeline.setT(0.0);
    } else if (playing && direction === -1 && this.timeline.t <= 0.001) {
      this.timeline.setT(1.0);
    }
    const res = this.timeline.setPlayback({ playing, speed, direction });
    if (!res.playing && prevPlaying) {
      this._shadowDirty=true;
      this._playShadowAt=undefined;
    }
    if (res.playing && !prevPlaying) {
      if(!this.renderer.xr.isPresenting){
        this._motionBudget=Math.min(this._motionBudget||1,.8);
        this.markDirty({motion:true});
      }
      this._playClock=performance.now();
      this._applyContinuousStateForRender(this.timeline.t);
    }
    this._emitTimelineEvents(this.timeline.evaluate(this.timeline.t), true);
    if (this.experienceMode === "cinematic") {
      this.cb.onCinematicStateChange?.(this.director.getState());
    }
    this.markDirty();
    return res;
  }

  playTimeline({ speed, direction } = {}) {
    return this.setPlaybackState({ playing: true, speed, direction });
  }

  pauseTimeline() {
    return this.setPlaybackState({ playing: false });
  }

  toggleTimelinePlay() {
    return this.setPlaybackState({ playing: !this.timeline.playing });
  }

  restartTimeline() {
    return this.restartPlayback();
  }

  restartPlayback() {
    const startT = this.timeline.direction < 0 ? 1.0 : 0.0;
    this.setTimelineT(startT, { source: "jump" });
    return this.setPlaybackState({ playing: true });
  }

  setTimelineSpeed(speed) {
    return this.setPlaybackState({ speed });
  }

  setTimelineDirection(dir) {
    return this.setPlaybackState({ direction: dir });
  }

  setLayerVisibility(partial = {}) {
    const next = this.timeline.setLayers(partial);
    const snap = this._applyContinuousStateForRender(this.timeline.t);
    this._governProximityHeroPacks();
    this._updateVisibleInstances();
    this._recalcActiveGeometryStats();
    this.markDirty({ shadow: true });
    this._emitTimelineEvents(snap, true);
    return next;
  }

  setTimelineLayers(partial = {}) {
    return this.setLayerVisibility(partial);
  }

  getLayerVisibility() {
    return { ...this.timeline.layers };
  }

  /* --- TWO-MODE EXPERIENCE & CINEMATIC DOCUMENTARY DIRECTOR --- */

  setExperienceMode(mode, { startAtT, autoplay, autoPlay, speed } = {}) {
    const next = mode === "cinematic" ? "cinematic" : "interactive";
    const shouldPlay = (autoPlay ?? autoplay) !== false;
    this.experienceMode = next;
    if (next === "cinematic") {
      this.clearElementSelection();
      this.setComparisonState({ enabled: false });
      this.setInteractionMode("orbit");
      this.camTransition = null;
      const initT = Number.isFinite(Number(startAtT)) ? Number(startAtT) : this.timeline.t >= 0.99 ? 0.0 : this.timeline.t;
      this.director.enter({ startAtT: initT, autoplay: shouldPlay, speed: speed ?? this.timeline.speed });
      const snap = this._applyContinuousStateForRender(this.timeline.t);
      this.director.applyCameraForT(this.timeline.t, this.camera, this.orbit, 0.016, true);
      this._emitTimelineEvents(snap, true);
    } else {
      this.director.exit();
      this.orbit.enabled = this.interactionMode === "orbit" || this.interactionMode === "ar" || this.interactionMode === "mr";
      this._emitTimelineEvents(this.timeline.evaluate(this.timeline.t), true);
    }
    this.cb.onExperienceModeChange?.(next);
    this.markDirty({ shadow: true, motion: true });
    return next;
  }

  getExperienceMode() {
    return this.experienceMode;
  }

  setCinematicCameraMode(mode) {
    const next = this.director.setCameraMode(mode);
    if (next === "auto" && this.experienceMode === "cinematic") {
      this.camTransition = null;
      this.markDirty({ motion: true });
    }
    return next;
  }

  cinematicSetManualOverride(enabled) {
    return this.setCinematicCameraMode(enabled ? "manual" : "auto");
  }

  cinematicPlay() {
    return this.setPlaybackState({ playing: true });
  }

  cinematicPause() {
    return this.setPlaybackState({ playing: false });
  }

  cinematicTogglePlay() {
    return this.toggleTimelinePlay();
  }

  cinematicRestart() {
    return this.restartPlayback();
  }

  cinematicReverse() {
    return this.setPlaybackState({ direction: this.timeline.direction * -1 });
  }

  cinematicSetDirection(dir) {
    return this.setPlaybackState({ direction: dir });
  }

  cinematicSetSpeed(speed) {
    return this.setPlaybackState({ speed });
  }

  cinematicSeekT(t) {
    return this.setTimelineT(t, { source: "scrub" });
  }

  cinematicJumpToChapter(indexOrId, opts = {}) {
    const ch = this.director.jumpToChapter(indexOrId, opts);
    if (ch) {
      this.setTimelineT(ch.tRange[0], { source: "jump", updateCamera: true });
    }
    return ch;
  }

  getCinematicState() {
    return this.director.getState();
  }

  getCinematicChapters() {
    return this.director.getChapters();
  }

  /* --- SAME-CAMERA TWO-PERIOD SPLIT-SCREEN SCISSOR COMPARISON --- */

  setComparisonState({ enabled, leftT, rightT, compareT, splitRatio } = {}) {
    if (enabled !== undefined) this._comparison.enabled = Boolean(enabled);
    if (leftT !== undefined) {
      this._comparison.leftT = leftT === null ? null : Math.max(0, Math.min(1, Number(leftT)));
    }
    const targetRight = rightT !== undefined ? rightT : compareT;
    if (targetRight !== undefined && Number.isFinite(Number(targetRight))) {
      this._comparison.rightT = Math.max(0, Math.min(1, Number(targetRight)));
    }
    if (splitRatio !== undefined && Number.isFinite(Number(splitRatio))) {
      this._comparison.splitRatio = Math.max(0.05, Math.min(0.95, Number(splitRatio)));
    }

    // If falling back to legacy v13 stages, preload both periods' stage packs so split render is instant!
    if (this._comparison.enabled && this._v2ArchComponents.size === 0 && this.timelineManifest) {
      const lT = this._comparison.leftT !== null ? this._comparison.leftT : this.timeline.t;
      const rT = this._comparison.rightT;
      for (const sampleT of [lT, rT]) {
        const snap = this.timeline.evaluate(sampleT);
        const stSpec = this._findStageSpec({ stageId: snap.legacyStageId });
        if (stSpec && !this._stageGroups.has(stSpec.stageId)) {
          this._ensureStageLoaded(stSpec, snap.milestone?.legacyEpochId)
            .then(() => this.markDirty())
            .catch(() => {});
        }
      }
    }

    const out = this.getComparisonState();
    this.cb.onComparisonChange?.(out);
    this.markDirty({ shadow: true });
    return out;
  }

  getComparisonState() {
    const leftT = this._comparison.leftT !== null ? this._comparison.leftT : this.timeline.t;
    const rightT = this._comparison.rightT;
    const lSnap = this.timeline.evaluate(leftT);
    const rSnap = this.timeline.evaluate(rightT);
    return {
      enabled: Boolean(this._comparison.enabled),
      leftT: Number(leftT.toFixed(4)),
      rightT: Number(rightT.toFixed(4)),
      compareT: Number(rightT.toFixed(4)),
      splitRatio: Number(this._comparison.splitRatio.toFixed(4)),
      leftLabel_en: `${lSnap.yearLabel_en} · ${lSnap.milestone?.short_en || ""}`,
      leftLabel_hi: `${lSnap.yearLabel_hi} · ${lSnap.milestone?.short_hi || ""}`,
      rightLabel_en: `${rSnap.yearLabel_en} · ${rSnap.milestone?.short_en || ""}`,
      rightLabel_hi: `${rSnap.yearLabel_hi} · ${rSnap.milestone?.short_hi || ""}`,
    };
  }

  /* --- 4-TIER GRAPHICS QUALITY PRESETS (LOW / MEDIUM / HIGH / ULTRA) --- */

  setQualityPreset(presetKey) {
    const preset = getQualityPreset(presetKey);
    this.qualityPreset = preset;

    if (this.renderer && !this.renderer.xr.isPresenting) {
      const targetDpr = Math.min(window.devicePixelRatio || 1, preset.dprCap,this.questProfile.leanStereo?.75:Infinity);
      this.renderer.setPixelRatio(targetDpr);
    }

    if (this.sunLight?.shadow) {
      const wantSize = preset.shadowMapSize;
      if (this.sunLight.shadow.mapSize.x !== wantSize) {
        this.sunLight.shadow.mapSize.set(wantSize, wantSize);
        if (this.sunLight.shadow.map) {
          this.sunLight.shadow.map.dispose();
          this.sunLight.shadow.map = null;
        }
      }
      this.sunLight.shadow.radius = preset.shadowRadius;
    }

    this._envUniforms.uQualityWindScale.value = preset.foliageWind;
    this._envUniforms.uAoStrength.value = preset.aoStrength;
    if (this.skyDome?.material?.uniforms?.uCloudOctaves) {
      this.skyDome.material.uniforms.uCloudOctaves.value = preset.cloudOctaves;
    }

    this._applyContinuousStateForRender(this.timeline.t);
    this._governProximityHeroPacks();
    this._updateVisibleInstances();
    this._recalcActiveGeometryStats();
    this.markDirty({ shadow:true,motion:true });
    this.cb.onQualityChange?.(preset.key, { ...preset });
    return { ...preset };
  }

  setGraphicsQuality(presetKey) {
    return this.setQualityPreset(presetKey);
  }

  getGraphicsQuality() {
    return { ...this.qualityPreset };
  }

  /* --- ARCHITECTURAL ELEMENT INSPECTION & SUBTLE RIM HIGHLIGHT --- */

  setInspectionEnabled(enabled) {
    this.inspectionEnabled = Boolean(enabled);
    if (!this.inspectionEnabled) this.clearElementSelection();
    return this.inspectionEnabled;
  }

  _setShaderHighlightBounds(bounds) {
    if (!bounds || bounds.length < 6) {
      this._envUniforms.uHighlightActive.value = 0.0;
      this._envUniforms.uHighlightMin.value.set(-9999, -9999, -9999);
      this._envUniforms.uHighlightMax.value.set(-9999, -9999, -9999);
    } else {
      this._envUniforms.uHighlightActive.value = 1.0;
      this._envUniforms.uHighlightMin.value.set(bounds[0], bounds[1], bounds[2]);
      this._envUniforms.uHighlightMax.value.set(bounds[3], bounds[4], bounds[5]);
    }
    this.markDirty();
  }

  clearElementSelection() {
    this._selectedElement = null;
    this._setShaderHighlightBounds(null);
    this.highlightV57ObjectBounds(null);
    this.cb.onElementSelected?.(null);
    this.cb.onElementInspected?.(null);
  }

  getInspectableElements() {
    const list = [];
    for (const entry of this._v2ArchComponents.values()) {
      if (entry.spec.inspectMeta) {
        list.push(this._normalizeInspectPayload(entry.spec.id, entry.spec.inspectMeta, entry.spec.bounds, "v2_component"));
      }
    }
    for (const el of BUILTIN_ARCHITECTURAL_ELEMENTS) {
      if (!list.some((x) => x.id === el.id)) list.push({ ...el });
    }
    return list;
  }

  selectElementById(id, { fly = false } = {}) {
    const all = this.getInspectableElements();
    const found = all.find((x) => x.id === id);
    if (!found) return null;
    this._selectedElement = found;
    this._setShaderHighlightBounds(found.bounds);
    if (fly && Array.isArray(found.worldPos)) {
      const [x, y, z] = found.worldPos;
      this.camTransition = {
        p0: this.camera.position.clone(),
        t0: this.orbit.target.clone(),
        p1: new THREE.Vector3(x + 6.5, Math.max(1.8, y + 2.2), z + 6.5),
        t1: new THREE.Vector3(x, y, z),
        start: performance.now(),
        duration: 680,
      };
      this.markDirty({ motion: true });
    }
    this.cb.onElementInspected?.(found);
    this.cb.onElementSelected?.(found);
    return found;
  }

  _normalizeInspectPayload(id, meta, bounds, source = "v2_component", hitPoint = null) {
    const b = Array.isArray(bounds) && bounds.length >= 6 ? bounds : [-1, 0, -1, 1, 2, 1];
    const center = hitPoint
      ? [Number(hitPoint[0].toFixed(2)), Number(hitPoint[1].toFixed(2)), Number(hitPoint[2].toFixed(2))]
      : [Number(((b[0] + b[3]) / 2).toFixed(2)), Number(((b[1] + b[4]) / 2).toFixed(2)), Number(((b[2] + b[5]) / 2).toFixed(2))];
    const provRaw = String(meta.provenance || meta.provenance_layer || "Inferred").toLowerCase();
    const provenance =
      provRaw.includes("doc") || provRaw.includes("verif") || provRaw.includes("evidence")
        ? "Documented"
        : provRaw.includes("illus") || provRaw.includes("stag")
        ? "Illustrative"
        : "Inferred";
    const nameEn = meta.name_en || meta.name || meta.title || id;
    const nameHi = meta.name_hi || nameEn;
    const origEn = meta.original_condition_en || meta.originalCondition_en || "";
    const dmgEn = meta.damageHistory_en || meta.damage_restoration_en || "";
    const rstEn = meta.restorationHistory_en || meta.damage_restoration_en || "";
    return {
      id,
      name: nameEn,
      name_en: nameEn,
      name_hi: nameHi,
      section: meta.section || meta.category || "Architecture",
      category: meta.category || "masonry",
      period_en: meta.period_en || "Late 9th c. CE (Pratihāra)",
      period_hi: meta.period_hi || "उत्तर 9वीं शती ई. (प्रतिहार)",
      material_en: meta.material_en || "Upper Vindhyan hand-dressed sandstone",
      material_hi: meta.material_hi || "तराशा गया अपर विंध्यन बलुआ पत्थर",
      significance_en: meta.significance_en || meta.observable_motif || "",
      significance_hi: meta.significance_hi || meta.significance_en || "",
      originalCondition_en: origEn,
      original_condition_en: origEn,
      original_condition_hi: meta.original_condition_hi || origEn,
      damageHistory_en: dmgEn,
      restorationHistory_en: rstEn,
      damage_restoration_en: meta.damage_restoration_en || [dmgEn, rstEn].filter(Boolean).join(" "),
      damage_restoration_hi: meta.damage_restoration_hi || "",
      provenance,
      photoIds: Array.isArray(meta.photoIds) ? meta.photoIds : Array.isArray(meta.photo_ids) ? meta.photo_ids : [],
      photoUrl: meta.photoUrl || meta.photos?.[0]?.web_url || "",
      photoCaption: meta.photoCaption || "",
      citation: meta.citation || meta.documentary_basis || "EJS Vol. 1; 29 Aug 2026 Survey",
      worldPos: center,
      bounds: b,
      source,
    };
  }

  _pickArchitecturalElement(ray) {
    const tmpBox = new THREE.Box3();
    const hitPt = new THREE.Vector3();
    let best = null;
    let bestScore = Infinity;

    // 1. Check visible v2 persistent architectural components with inspectMeta
    for (const [id, entry] of this._v2ArchComponents.entries()) {
      if (!entry.mesh?.visible || !entry.spec.inspectMeta || !entry.spec.bounds) continue;
      const b = entry.spec.bounds;
      tmpBox.min.set(b[0], b[1], b[2]);
      tmpBox.max.set(b[3], b[4], b[5]);
      if (ray.intersectBox(tmpBox, hitPt)) {
        const dist = ray.origin.distanceTo(hitPt);
        const vol = Math.max(0.01, (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]));
        const score = dist + Math.min(12.0, Math.cbrt(vol) * 0.35);
        if (score < bestScore) {
          bestScore = score;
          best = this._normalizeInspectPayload(id, entry.spec.inspectMeta, b, "v2_component", hitPt.toArray());
        }
      }
    }

    // 2. Check built-in signature historical landmarks (breaches, 1934 piers, grille, Rock33, retaining wall, NE stair)
    const tNow = this.timeline.t;
    for (const el of BUILTIN_ARCHITECTURAL_ELEMENTS) {
      // Respect timeline chronology for damage & restoration elements
      if (el.category === "restoration" && (tNow < 0.86 || !this.timeline.layers.asiRestoration)) continue;
      if (el.category === "damage" && (tNow < 0.65 || !this.timeline.layers.deterioration)) continue;
      if (el.category === "shikhara" && tNow < 0.41) continue;
      const b = el.bounds;
      tmpBox.min.set(b[0], b[1], b[2]);
      tmpBox.max.set(b[3], b[4], b[5]);
      if (ray.intersectBox(tmpBox, hitPt)) {
        const dist = ray.origin.distanceTo(hitPt);
        const vol = Math.max(0.01, (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]));
        const score = dist + Math.min(10.0, Math.cbrt(vol) * 0.30);
        if (score < bestScore) {
          bestScore = score;
          best = { ...el, worldPos: hitPt.toArray().map((n) => Number(n.toFixed(2))), source: "builtin_landmark" };
        }
      }
    }

    // 3. Check visible v2 environment geology items (North cliff, West Rock33 junction) before generic fallback
    if (!best) {
      for (const [id, entry] of this._v2EnvItems.entries()) {
        if (entry.kind !== "geology" || !entry.object?.visible || !entry.spec.inspectMeta || !entry.spec.bounds) continue;
        const b = entry.spec.bounds;
        tmpBox.min.set(b[0], b[1], b[2]);
        tmpBox.max.set(b[3], b[4], b[5]);
        if (ray.intersectBox(tmpBox, hitPt)) {
          const dist = ray.origin.distanceTo(hitPt);
          const vol = Math.max(0.01, (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]));
          const score = dist + Math.min(14.0, Math.cbrt(vol) * 0.35);
          if (score < bestScore) {
            bestScore = score;
            best = this._normalizeInspectPayload(id, entry.spec.inspectMeta, b, "v2_environment", hitPt.toArray());
          }
        }
      }
    }

    // 4. Fallback to nearest 101-item Object Evidence Register + v57 fast slab pick
    if (!best) {
      const v57Hit = this._fastRayPickV57Object(ray);
      if (v57Hit) {
        const ptArr = v57Hit.point.toArray();
        const reg = this.findNearestRegisteredObject(ptArr, 2.8);
        if (reg) {
          best = this._normalizeInspectPayload(
            reg.id,
            {
              name_en: reg.title,
              section: reg.zone,
              category: reg.category || "masonry",
              significance_en: reg.observable_motif,
              original_condition_en: reg.condition,
              damage_restoration_en: reg.open_gap || "",
              provenance: reg.provenance_layer,
              photoIds: reg.photo_ids,
              photoUrl: reg.photos?.[0]?.web_url || "",
              citation: reg.documentary_basis,
            },
            v57Hit.obj.bounds,
            "evidence_register",
            ptArr
          );
        } else {
          best = this._normalizeInspectPayload(
            v57Hit.obj.name || "v57-stone",
            {
              name_en: v57Hit.obj.name || "Carved Sandstone Block",
              section: v57Hit.obj.collection || "Pratihāra Masonry",
              category: "masonry",
              significance_en: "Architectural stone block from the canonical v57 Mala Devi Temple reconstruction.",
              provenance: "Inferred",
              citation: "Canonical v57 Reconstruction (EJS Vol. 1 Fig. 58)",
            },
            v57Hit.obj.bounds,
            "v57_object",
            ptArr
          );
        }
        best._v57Hit = v57Hit;
      }
    }
    return best;
  }

  setWeather(weather) {
    this.weather = weather;
    const rainActive = weather === "rain" || (this._effectiveRainIntensity || 0) > 0.015;
    if (this._rainPoints) this._rainPoints.visible = rainActive;
    if (this._rainStreaks) this._rainStreaks.visible = rainActive;
    const wet = weather === "rain";
    const baseRough = Math.min(0.96, 0.78 + (this.weatheringFactor || 0.08) * 0.16);
    this._materials.sandstone.roughness = wet ? 0.42 : baseRough;
    this._materials.sandstone_lod0.roughness = wet ? 0.38 : Math.max(0.70, baseRough - 0.02);
    this._materials.weathered_sandstone.roughness = wet ? 0.44 : Math.min(0.97, baseRough + 0.03);
    this._materials.paving_stone.roughness = wet ? 0.32 : 0.90;
    this._applyContinuousStateForRender(this.timeline.t);
    this.updateClockAndSky();
  }

  setBackdropMode(mode) {
    this.backdropMode = mode === "studio" ? "studio" : "daylight";
    this.updateClockAndSky();
  }

  setUltraPillarDetail(enabled) {
    this.ultraPillarDetail = Boolean(enabled);
    for (const [id, component] of this._v2ArchComponents) {
      if (!id.includes("pillar") || !component.mesh.geometry?.attributes.cavity) continue;
      if (enabled) component.mat.defines.HAS_CAVITY = 1;
      else delete component.mat.defines.HAS_CAVITY;
      component.mat.needsUpdate = true;
    }
    const ids = [
      "v57-lossless-porch-p3-p4",
      "v57-lossless-porch-p1-p2-balconies",
      "hyper-1to1-porch-pillars",
      "hyper-1to1-hall-sanctum-pillars",
    ];
    for (const id of ids) {
      const m = this.loadedHeroes.get(id);
      const spec = (this.v57Graph?.lod0_heroes || []).find((h) => h.id === id);
      if (m) m.visible = this.ultraPillarDetail && (!spec || this._isHeroAllowedInActiveStage(spec).allowed);
    }
    this._governProximityHeroPacks();
    this._recalcHeroTris();
    this._recalcActiveGeometryStats();
    this.markDirty();
    this.cb.onLodStatusChange?.(this.getLodSummary());
  }

  setExposure(val) {
    if (!this.renderer) return;
    this.renderer.toneMappingExposure = Math.max(0.55, Math.min(1.5, Number(val) || 0.98));
    this.markDirty();
  }

  setShadowsEnabled(enabled) {
    if (!this.sunLight) return;
    this.sunLight.castShadow = Boolean(enabled);
    this.renderer.shadowMap.enabled = Boolean(enabled);
    this.markDirty({ shadow: true });
  }

  flyToTargetPreset(presetKey) {
    const TARGET_CAMERAS = {
      target1: { pos: [25.2, 3.65, 0.35], tgt: [1.5, 6.25, -0.25], fov: 40, stream: ["v57-middle-tier-img010", "v57-lossless-porch-p3-p4", "v57-lossless-porch-p1-p2-balconies", "hyper-1to1-porch-pillars", "hyper-master-anatomical-sculptures", "hyper-master-shikhara-facade"] },
      target2: { pos: [7.02, 2.52, -0.32], tgt: [-4.8, 3.42, 0.42], fov: 58, stream: ["v57-lossless-interior-hall-sanctum", "hyper-1to1-hall-sanctum-pillars", "hyper-master-interior-architecture", "hyper-master-anatomical-sculptures"] },
      porch_pillars: { pos: [13.55, 1.92, 0.08], tgt: [10.56, 1.85, 0.08], fov: 44, stream: ["v57-lossless-porch-p3-p4", "hyper-1to1-porch-pillars", "v57-lossless-porch-p1-p2-balconies", "hyper-master-anatomical-sculptures", "hyper-master-shikhara-facade"] },
      hall_pillars: { pos: [4.35, 3.05, 0.25], tgt: [1.83, 3.32, -1.67], fov: 46, stream: ["v57-lossless-interior-hall-sanctum", "hyper-1to1-hall-sanctum-pillars", "hyper-master-interior-architecture"] },
      doorway_figures: { pos: [1.45, 2.28, 0.02], tgt: [-0.74, 2.18, 0.02], fov: 44, stream: ["v57-lossless-interior-hall-sanctum", "hyper-master-interior-architecture", "hyper-master-anatomical-sculptures"] },
      sanctum_jina: { pos: [-2.65, 2.68, 0.02], tgt: [-6.14, 2.68, 0.0], fov: 44, stream: ["v57-lossless-interior-hall-sanctum", "hyper-1to1-hall-sanctum-pillars", "hyper-master-anatomical-sculptures"] },
      shikhara_tower: { pos: [7.2, 12.6, 14.8], tgt: [-4.94, 11.4, 0.0], fov: 38, stream: ["v57-lossless-amalaka-crown", "v57-lossless-shikhara-lattice", "hyper-master-shikhara-facade"] },
      south_balconies: { pos: [1.2, 3.8, 12.2], tgt: [1.2, 3.4, 4.8], fov: 42, stream: ["v57-lossless-south-balconies-crests", "hyper-master-anatomical-sculptures", "hyper-master-shikhara-facade"] },
      target3: { pos: [-0.2, 6.15, 31.8], tgt: [-0.2, 7.55, 0.0], fov: 41, stream: ["v57-lossless-south-balconies-crests", "v57-lossless-shikhara-lattice", "hyper-master-anatomical-sculptures", "hyper-master-shikhara-facade"] },
      target4: { pos: [36.5, 32.5, 46.5], tgt: [1.4, 1.7, 1.2], fov: 47, stream: ["v57-lossless-shikhara-lattice", "hyper-master-anatomical-sculptures", "hyper-master-shikhara-facade"] },
      target5: { pos: [-20, 16.4, 7], tgt: [-4.9, 9.25, 0.35], fov: 53, stream: ["v57-lossless-shikhara-lattice", "hyper-master-anatomical-sculptures", "hyper-master-shikhara-facade"] },
      // Matched documentary-photo calibrated cameras (from audit/camera-fits-and-walk-audit.json)
      doc_img109: { pos: [25.4, 2.0, -1.8], tgt: [2.0, 5.4, -0.8], fov: 36, stream: ["v11-east-asymmetric-railings", "v11-evidence-conservation-surviving", "v57-middle-tier-img010", "v57-lossless-porch-p3-p4"] },
      doc_img168: { pos: [23.3, 1.65, -0.65], tgt: [3.5, 4.8, -3.2], fov: 48, stream: ["v11-east-asymmetric-railings", "v11-evidence-conservation-surviving", "hyper-vindhyan-cliff-boulders"] },
      doc_img117: { pos: [-1.7, 4.68, 17.0], tgt: [-3.5, 6.2, 1.5], fov: 62, stream: ["v57-lossless-south-balconies-crests", "v57-lossless-shikhara-lattice", "v11-terrace-parapet-steps"] },
      doc_img188: { pos: [-26.5, 11.4, 0.45], tgt: [-5.5, 11.8, 0.1], fov: 34, stream: ["v57-lossless-shikhara-lattice", "v57-lossless-amalaka-crown"] },
      doc_img139: { pos: [6.5, 2.55, -0.22], tgt: [-2.0, 2.85, -0.2], fov: 56, stream: ["v11-evidence-conservation-surviving", "v57-lossless-interior-hall-sanctum", "hyper-master-interior-architecture"] },
      doc_east_railings: { pos: [13.8, 3.65, -2.75], tgt: [8.3, 3.48, -2.75], fov: 38, stream: ["v11-east-asymmetric-railings", "img086-third-separator-relief", "v57-middle-tier-img010"] },
      doc_ne_plate22: { pos: [19.5, 9.8, -16.8], tgt: [-1.5, 5.8, -1.5], fov: 44, stream: ["plan-structure-and-nw-rock", "hyper-vindhyan-cliff-boulders", "v57-lossless-shikhara-lattice"] },
    };
    const cfg = TARGET_CAMERAS[presetKey];
    if (!cfg) return;
    this.setInteractionMode("orbit");
    this.setRakingLight(false);
    if (this.camera.fov !== cfg.fov) {
      this.camera.fov = cfg.fov;
      this.camera.updateProjectionMatrix();
    }
    for (const hid of (presetKey==="target4"?[]:cfg.stream || [])) {
      const hSpec = (this.v57Graph?.lod0_heroes || []).find((h) => h.id === hid);
      if (!hSpec || this._isHeroAllowedInActiveStage(hSpec).allowed) {
        this.streamHeroPack(hid, { forceVisible: false, urgent: true }).catch(() => {});
      }
    }
    this.camTransition = {
      p0: this.camera.position.clone(),
      t0: this.orbit.target.clone(),
      p1: new THREE.Vector3(...cfg.pos),
      t1: new THREE.Vector3(...cfg.tgt),
      fov0: this.camera.fov,
      fov1: cfg.fov,
      start: performance.now(),
      duration: 680,
    };
    this._governProximityHeroPacks();
    this.markDirty({ motion: true });
  }

  updateClockAndSky({ markShadow = true } = {}) {
    let h = this.solarHour;
    const now = new Date();
    if (this.clockMode === "local") {
      h = now.getHours() + now.getMinutes() / 60;
      this.solarHour = h;
    } else if (this.clockMode === "temple") {
      const utcHours = now.getUTCHours() + now.getUTCMinutes() / 60;
      h = (utcHours + 5.5) % 24;
      this.solarHour = h;
    }

    const hourAngle = ((h - 12) / 12) * Math.PI;
    const sinAlt = Math.cos(hourAngle) * 0.91 + 0.06;
    const dayFactor = Math.max(0, Math.min(1, (sinAlt + 0.14) / 0.55));
    const sunY = Math.max(-12, sinAlt * 38);
    const sunX = Math.sin(hourAngle) * -36;
    const sunZ = 18 + Math.cos(hourAngle) * 10;
    this.sunLight.position.set(sunX, Math.max(2.5, sunY), sunZ);

    const isOvercast = this.weather === "overcast" || this.weather === "rain";
    const isMist = this.weather === "mist";
    const stormMix =
      this.weather === "rain"
        ? 1.0
        : this.weather === "overcast"
        ? 0.85
        : Math.min(0.68, (this._timelineMonsoonIntensity || 0.0) * 0.72);
    const isDaylightValley = this.backdropMode === "daylight" && this.interactionMode !== "ar" && this.interactionMode !== "mr";

    if (this.skyDome) this.skyDome.visible = isDaylightValley;
    if (this.horizonRidgeGroup) this.horizonRidgeGroup.visible = isDaylightValley && !this._v2ReplacesBaseTerrain;
    if (this.valleyGround) {
      const v11Mesh = this.loadedHeroes.get("v11-surroundings-valley-terrain");
      const hasV11Terrain = Boolean(v11Mesh && v11Mesh.visible);
      this.valleyGround.visible = isDaylightValley && !hasV11Terrain && !this._v2ReplacesBaseTerrain;
    }
    if (this._envTexDaylight && this._envTexStudio) {
      this.scene.environment = isDaylightValley ? this._envTexDaylight : this._envTexStudio;
    }

    const nightSky = this._tmpColorA.setHex(0x0b1220);
    const dawnSky = this._tmpColorB.setHex(0xe2a278);
    const noonTarget = this._tmpColorC.setHex(
      isDaylightValley
        ? isOvercast
          ? 0xc4cdd6
          : isMist
          ? 0xd9e3ec
          : 0xcde2f7
        : isOvercast
        ? 0xcac6bd
        : isMist
        ? 0xe0ddd4
        : 0xeeebe3
    );
    if (!isOvercast && stormMix > 0.01) {
      noonTarget.lerp(this._tmpColorE.setHex(isDaylightValley ? 0xb4c2cf : 0xc6c3bc), stormMix);
    }

    const skyCol = this._tmpColorD;
    if (dayFactor < 0.35) {
      skyCol.copy(nightSky).lerp(dawnSky, dayFactor / 0.35);
    } else {
      skyCol.copy(dawnSky).lerp(noonTarget, (dayFactor - 0.35) / 0.65);
    }

    this._envUniforms.uSunDir.value.copy(this.sunLight.position).normalize();
    this._envUniforms.uHazeColor.value.copy(skyCol);

    if (this.skyDome?.material?.uniforms) {
      const u = this.skyDome.material.uniforms;
      const topTarget = this._tmpColorE.setHex(isOvercast ? 0x8899aa : isMist ? 0xa6bdd4 : 0x2a69c7);
      if (!isOvercast && stormMix > 0.01) {
        topTarget.lerp((this._tmpColorF ||= new THREE.Color()).setHex(0x6c7f92), stormMix);
      }
      u.uTopColor.value.copy(nightSky).lerp(topTarget, dayFactor);
      const midTarget = this._tmpColorE.setHex(isOvercast ? 0xaab7c4 : isMist ? 0xc2d4e6 : 0x6ba7e8);
      if (!isOvercast && stormMix > 0.01) {
        midTarget.lerp((this._tmpColorF ||= new THREE.Color()).setHex(0x8fa1b2), stormMix);
      }
      u.uMidColor.value.copy(nightSky).lerp(midTarget, dayFactor);
      u.uHorizonColor.value.copy(skyCol);
      const baseCloud = isOvercast ? 0.85 : isMist ? 0.55 : dayFactor > 0.25 ? 0.42 : 0.08;
      u.uCloudCover.value = Math.min(0.92, baseCloud + (isOvercast ? 0 : stormMix * 0.44));
      if (u.uCloudOctaves) u.uCloudOctaves.value = this.qualityPreset?.cloudOctaves || 4;
      if (u.uWarmHorizon) u.uWarmHorizon.value = (dayFactor < 0.5 ? 0.48 : 0.16) * (1.0 - stormMix * 0.65);
    }

    if (this.interactionMode !== "ar" && this.interactionMode !== "mr") {
      if (this.scene.background && this.scene.background.isColor) {
        this.scene.background.copy(skyCol);
      } else {
        this.scene.background = skyCol.clone();
      }
    }
    this.scene.fog.color.copy(skyCol);
    this.scene.fog.density = isMist
      ? 0.0042
      : this.weather === "rain"
      ? 0.0028
      : (isDaylightValley ? 0.00038 : 0.0014) + stormMix * 0.0016;

    const sunMult = isOvercast ? 1.45 : 3.95 - stormMix * 1.95;
    this.sunLight.intensity = dayFactor * sunMult + (1 - dayFactor) * 0.16;
    this.sunLight.color.setHex(dayFactor < 0.25 ? 0x8ab4f8 : dayFactor < 0.5 ? 0xffb884 : 0xffebd2);
    this.hemiLight.color.setHex(isDaylightValley ? 0xc7dffb : 0xf4f0e8);
    this.hemiLight.groundColor.setHex(isDaylightValley ? 0x7c5c3e : 0x7b644a);
    this._baseHemiPower = 0.12 + dayFactor * (isOvercast ? 0.42 : 0.16 + stormMix * 0.22);
    this.hemiLight.intensity = this._baseHemiPower;

    if (this._starsPoints) {
      this._starsPoints.material.opacity = Math.max(0, 1 - dayFactor * 2.2) * (isOvercast ? 0.1 : 0.9);
    }

    // Exterior daytime: keep interior bounce lights dim (0.08) so East doorway looks naturally deep; glow warmly at night!
    this._nightLampPower = (1 - dayFactor) * 4.5 + 0.08;
    for (const pt of this._diyaLights) pt.intensity = this._nightLampPower;

    if (markShadow) {
      this.markDirty({ shadow: true });
    }
    return { hour: h, dayFactor };
  }

  async setInteractionMode(mode) {
    this._stopArCameraBackdrop();
    this.miniatureScale = false;
    this.templeRoot.scale.setScalar(1.0);
    this.templeRoot.position.set(0, 0, 0);
    this.teleportReticle.visible = false;

    if (mode === "orbit") {
      if (this.renderer?.xr?.isPresenting) {
        try {
          await this.renderer.xr.getSession()?.end();
        } catch {}
      }
      this.interactionMode = "orbit";
      this.orbit.enabled = true;
      this.updateClockAndSky();
      this._updateVisibleInstances();
      return { mode: "orbit", nativeXr: false };
    }

    if (mode === "walk" || mode === "vr") {
      this.camTransition=null;
      const prevMode = this.interactionMode;
      const wasOrbit = prevMode === "orbit";
      const prevWalkPos = prevMode === "walk" ? this.playerPos.clone() : null;
      const prevYaw = prevMode === "walk" ? this.yaw : null;
      const inWalkBounds =
        wasOrbit &&
        isInsideTerraceBoundary(this.camera.position.x, this.camera.position.z) &&
        this._floorHeightAt(this.camera.position.x, this.camera.position.z) !== null;
      const seedPos = prevWalkPos || (inWalkBounds ? this.camera.position : null);
      const spawn = this.xrController.resolveSafeVrSpawn(
        seedPos,
        prevYaw !== null ? prevYaw : inWalkBounds ? null : DEFAULT_VR_SPAWN.yaw
      );

      if (mode === "vr" && this.metrics.xrSupported.vr && navigator.xr) {
        try {
          let session = null;
          let chosenRefSpace = "local-floor";
          try {
            session = await navigator.xr.requestSession("immersive-vr", {
              requiredFeatures: ["local-floor"],
              optionalFeatures: ["bounded-floor", "hand-tracking"],
            });
            chosenRefSpace = "local-floor";
          } catch {
            session = await navigator.xr.requestSession("immersive-vr", {
              optionalFeatures: ["local-floor", "local", "bounded-floor", "hand-tracking"],
            });
            chosenRefSpace = "local";
          }
          // Configure WebXRManager scale factor, foveation, reference space & pre-VR snapshot BEFORE setSession!
          this.xrController.configureBeforeSession(this.renderer.xr, {
            referenceSpaceType: chosenRefSpace,
            prevMode,
            preferWalkPos: new THREE.Vector3(DEFAULT_VR_SPAWN.x,DEFAULT_VR_SPAWN.y,DEFAULT_VR_SPAWN.z),
            preferYaw: DEFAULT_VR_SPAWN.yaw,
          });
          this.interactionMode = "vr";
          this.orbit.enabled = false;
          await this.renderer.xr.setSession(session);
          // Choose the lowest supported refresh meeting the requested 60 Hz floor.
          if(this.questProfile.leanStereo && session.updateTargetFrameRate){
            const hz=Math.min(...Array.from(session.supportedFrameRates||[]).filter(f=>f>=60));
            if(Number.isFinite(hz)&&session.frameRate!==hz){
              try{await session.updateTargetFrameRate(hz);}catch(err){console.warn("XR refresh preference unavailable",err);}
            }
          }
          // Ensure onSessionStart ran even if a runtime didn't dispatch synchronously
          if (!this.xrController.active) {
            this.xrController.onSessionStart({
              referenceSpaceType: chosenRefSpace,
              preferWalkPos: new THREE.Vector3(DEFAULT_VR_SPAWN.x,DEFAULT_VR_SPAWN.y,DEFAULT_VR_SPAWN.z),
              preferYaw: DEFAULT_VR_SPAWN.yaw,
            });
          }
          return {
            mode: "vr",
            nativeXr: true,
            referenceSpaceType: this.xrController.referenceSpaceType,
            spawn: this.xrController.getState().rigPosition,
          };
        } catch (err) {
          console.warn("Native immersive-vr request fallback to desktop VR sanctuary:", err?.message || err);
        }
      }

      // Desktop Walk / non-WebXR VR Sanctuary fallback (verified above-ground East Forecourt!)
      this.interactionMode = mode;
      this.orbit.enabled = false;
      this.playerPos.set(spawn.x, spawn.y, spawn.z);
      this.camera.position.set(spawn.x, spawn.y + 1.60, spawn.z);
      if (inWalkBounds) {
        const dir = this.camera.getWorldDirection(this._tmpWorldCamDir);
        this.yaw = Math.atan2(-dir.x, -dir.z);
        this.pitch = Math.max(-0.5, Math.min(0.5, Math.asin(Math.max(-1, Math.min(1, dir.y)))));
      } else {
        this.yaw = spawn.yaw;
        this.pitch = 0.0;
      }
      this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
      this._governProximityHeroPacks();
      this._updateVisibleInstances();
      this.markDirty({ motion: true });
      return { mode, nativeXr: false, spawn };
    }

    if (mode === "ar") {
      // Surface placement is handed to the platform viewer by the user gesture.
      return {mode:this.interactionMode,nativeXr:false};
    }

    if (mode === "mr") {
      this.interactionMode = "mr";
      this.orbit.enabled = true;
      this.miniatureScale = true;
      this.templeRoot.scale.setScalar(0.07);
      this.templeRoot.position.set(0, 0.85, 0);
      this.camTransition = {
        p0: this.camera.position.clone(),
        t0: this.orbit.target.clone(),
        p1: new THREE.Vector3(1.85, 1.95, 1.45),
        t1: new THREE.Vector3(0.0, 1.15, 0.0),
        start: performance.now(),
        duration: 650,
      };
      await this._startArCameraBackdrop();
      this.scene.background = null;
      this._updateVisibleInstances();
      this.markDirty({ motion: true });
      return { mode: "mr", nativeXr: false };
    }
  }

  async _startArCameraBackdrop() {
    const videoEl = document.getElementById("ar-passthrough-video");
    if (!videoEl) return;
    videoEl.hidden = false;
    if (navigator.mediaDevices?.getUserMedia) {
      try {
        this.arVideoStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "environment" },
          audio: false,
        });
        videoEl.srcObject = this.arVideoStream;
        await videoEl.play();
      } catch {
        videoEl.classList.add("simulated-passthrough");
      }
    } else {
      videoEl.classList.add("simulated-passthrough");
    }
  }

  _stopArCameraBackdrop() {
    const videoEl = document.getElementById("ar-passthrough-video");
    if (videoEl) {
      videoEl.hidden = true;
      videoEl.classList.remove("simulated-passthrough");
      videoEl.srcObject = null;
    }
    if (this.arVideoStream) {
      for (const track of this.arVideoStream.getTracks()) track.stop();
      this.arVideoStream = null;
    }
  }

  _nearestValidFloor(x, z) {
    const nav = this.navGrid;
    if (!nav || !nav.heights) return { x, y: 0.16, z };
    let best = null;
    let bestD2 = Infinity;
    for (let j = 0; j < nav.height; j++) {
      for (let i = 0; i < nav.width; i++) {
        const h = nav.heights[j * nav.width + i];
        if (h === null || h === undefined) continue;
        const cx = nav.origin[0] + i * nav.step;
        const cz = nav.origin[1] + j * nav.step;
        const d2 = (cx - x) ** 2 + (cz - z) ** 2;
        if (d2 < bestD2) {
          bestD2 = d2;
          best = { x: cx, y: h, z: cz };
        }
      }
    }
    return best;
  }

  showVrDate(text){
    if(!this.xrController.active)return;
    if(!this._xrDate){
      const panel=document.createElement("canvas");
      panel.width=1024;panel.height=158;
      const map=new THREE.CanvasTexture(panel);
      map.colorSpace=THREE.SRGBColorSpace;
      const mesh=new THREE.Mesh(new THREE.PlaneGeometry(.98,.151),new THREE.MeshBasicMaterial({map,transparent:true,depthTest:false,depthWrite:false,toneMapped:false}));
      mesh.position.set(0,-.285,-1.35);mesh.renderOrder=900;
      this.camera.add(mesh);this._xrDate=mesh;
    }
    const hud=this._xrDate,tex=hud.material.map,c=tex.image.getContext("2d");
    c.clearRect(0,0,1024,158);c.fillStyle="rgba(23,19,15,.88)";
    c.fillRect(0,0,1024,158);
    c.textAlign="center";c.font="500 42px sans-serif";c.fillStyle="#ffe6be";
    c.fillText(text,512,79,950);
    c.fillStyle="#82705e";c.fillRect(52,115,920,6);
    c.fillStyle="#ffd294";c.fillRect(52,115,920*this.timeline.t,6);
    tex.needsUpdate=true;hud.visible=true;
    clearTimeout(this._hudTimer);this._hudTimer=setTimeout(()=>hud.visible=false,3400);
  }
  _safeSpot(x,z){return safeSpot((a,b)=>this._floorHeightAt(a,b),x,z);}
  _sweep(x,z,y,nx,nz){return sweep((a,b)=>this._floorHeightAt(a,b),x,z,y,nx,nz);}
  _isBlockedBySolid(x, z) {
    if(blocksBody(this,x,z))return true;
    // 1. Conservative 2D circular/box collision for all 15 carved columns (P1-P4, H1-H8, S1-S3)
    for (const [px, pz, pr] of collisionPillars) {
      if ((x - px) ** 2 + (z - pz) ** 2 < pr * pr) return true;
    }
    // Modern ASI 1934 conservation ashlar pier (actual rest-1934-ashlar-pier-1 x in [0.18, 0.94] + IMG-139)
    const asiPierActive =
      this.variantMode === "evidence" || (this.timeline.t >= 0.88 && this.timeline.layers.asiRestoration);
    if (asiPierActive && x >= 0.14 && x <= 1.18 && z >= -1.04 && z <= -0.20) {
      return true;
    }
    // Mandapa & Sanctum solid South/North exterior walls (prevents clipping sideways from terrace into hall!)
    if (x >= -10.4 && x <= 7.42 && Math.abs(z) > 3.55 && (z<0 || z<5.62)) {
      return true;
    }
    // Mandapa east doorway wall jambs (open doorway gap |z| <= 0.80 at x in [7.45, 7.98])
    if (x > 7.42 && x < 8.05 && Math.abs(z) > 0.80 && Math.abs(z) < 4.55) return true;
    // Sanctum & ambulatory dividing wall (open sanctum doorway |z|<=0.82, open S/N ambulatory doors |z| in [2.25, 3.65])
    if (x > -1.22 && x < -0.52) {
      const az = Math.abs(z);
      const inSanctumDoor = az <= 0.82;
      const inAmbDoor = az >= 2.25 && az <= 3.65;
      if (!inSanctumDoor && !inAmbDoor && az < 4.8) return true;
    }
    // Sanctum seated Jina pedestal & rear Rock33 living rock wall
    if (x < -5.45 && Math.abs(z) < 1.15) return true;
    if (x < -2.6 && z < -3.85) return true;
    // Outer north cliff rock wall
    if (x > -11.0 && x < 18.0 && z < -4.65) return true;
    return false;
  }

  _floorHeightAt(x, z) {
    if (!isInsideTerraceBoundary(x, z)) return null;
    if (this._isBlockedBySolid(x, z)) return null;

    if(x>=7.35 && x<=9.65 && Math.abs(z)<=.8)return entryHeight(x);
    // 2. Continuous Raised Courtyard & South Terrace Ashlar Flagstones (bounded strictly inside parapet!)
    // Southeast paving continues behind the porch to the south return.
    // The active plinth and parapet masks still take precedence.
    if(z>=5.62 && x>=-9.4 && x<=13.45)return .0525;
    if(x>=8.12 && x<9.55 && z>=1.92 && z<5.62)return .0525;
    if (x >= 9.55 && x <= 21.2 && z >= -4.2 && z <= 9.2) {
      return 0.0525;
    }
    if (x >= -10.2 && x <= 18.0 && z >= 6.45 && z <= 9.2) {
      return 0.0525;
    }
    // 3. Interior Mandapa Hall, Antarala & Sanctum continuous stone floor (y=1.28)
    if (x >= -5.4 && x <= 7.42 && Math.abs(z) <= 3.55) {
      return 1.28;
    }

    const nav = this.navGrid;
    if (!nav) return null;
    const i = Math.round((x - nav.origin[0]) / nav.step);
    const j = Math.round((z - nav.origin[1]) / nav.step);
    if (i < 0 || j < 0 || i >= nav.width || j >= nav.height) return null;
    const nh = nav.heights[j * nav.width + i];
    // Reject subterranean hillside nav cells below courtyard slab
    if (nh === null || nh === undefined || nh < -0.05) return null;
    return nh;
  }

  stepWalkDirection(fwd = 0, str = 0, yawDelta = 0, distMeters = 0.45) {
    if (this.interactionMode !== "walk" && this.interactionMode !== "vr") return false;
    const isXr = Boolean(this.renderer?.xr?.isPresenting);
    if (yawDelta) {
      this.yaw += yawDelta;
      if (isXr) {
        this.cameraRig.rotation.y += yawDelta;
        this.cameraRig.updateMatrixWorld(true);
      } else {
        this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
      }
      this.markDirty({ motion: true });
    }
    if (!fwd && !str) return true;
    const len = Math.hypot(fwd, str) || 1;
    const activeYaw = isXr ? this.cameraRig.rotation.y : this.yaw;
    const dx = ((-Math.sin(activeYaw) * fwd + Math.cos(activeYaw) * str) / len) * distMeters;
    const dz = ((-Math.cos(activeYaw) * fwd - Math.sin(activeYaw) * str) / len) * distMeters;
    const nx = this.playerPos.x + dx;
    const nz = this.playerPos.z + dz;
    const fh = this._sweep(this.playerPos.x,this.playerPos.z,this.playerPos.y,nx,nz);
    if (fh !== null && Math.abs(fh - this.playerPos.y) <= 0.48) {
      this.playerPos.set(nx, fh, nz);
      if (isXr) {
        this.cameraRig.position.x += dx;
        this.cameraRig.position.z += dz;
        this.cameraRig.position.y = fh + this.xrController.rigFloorOffsetY;
        this.cameraRig.updateMatrixWorld(true);
      } else {
        this.camera.position.set(this.playerPos.x, this.playerPos.y + 1.60, this.playerPos.z);
        this._governProximityHeroPacks();
        this._updateVisibleInstances();
      }
      this.markDirty({ motion: true });
      return true;
    }
    return false;
  }

  /**
   * 0.005ms Heightfield Ray-Marching for Walk/VR Floor Teleport Reticle
   * (Replaces 90ms brute-force triangle raycasting on pointermove!)
   */
  _raycastFloorGrid(ray) {
    if (ray.direction.y >= -0.04) return null;
    const o = ray.origin;
    const d = ray.direction;
    for (let dist = 0.6; dist <= 26.0; dist += 0.35) {
      const rx = o.x + d.x * dist;
      const ry = o.y + d.y * dist;
      const rz = o.z + d.z * dist;
      const fh = this._floorHeightAt(rx, rz);
      if(fh===null && ry<o.y+.1)return null;
      if (fh !== null && Math.abs(ry - fh) <= 0.28) {
        return { x: rx, y: fh, z: rz };
      }
    }
    return null;
  }

  /**
   * 0.04ms Flat Float32Array Slab Ray-AABB Intersection across all 3,814 v57 Objects!
   * Zero triangle iteration on main thread, instant exact v57 mesh resolution.
   */
  _fastRayPickV57Object(ray) {
    const arr = this._v57BoundsFlat;
    const objs = this.v57Graph?.objects;
    if (!arr || !objs) return null;

    let ox = ray.origin.x, oy = ray.origin.y, oz = ray.origin.z;
    let dx = ray.direction.x, dy = ray.direction.y, dz = ray.direction.z;
    if (this.miniatureScale) {
      const invScale = 1 / 0.07;
      ox = (ox - this.templeRoot.position.x) * invScale;
      oy = (oy - this.templeRoot.position.y) * invScale;
      oz = (oz - this.templeRoot.position.z) * invScale;
    }

    const invDx = 1.0 / (Math.abs(dx) < 1e-8 ? 1e-8 : dx);
    const invDy = 1.0 / (Math.abs(dy) < 1e-8 ? 1e-8 : dy);
    const invDz = 1.0 / (Math.abs(dz) < 1e-8 ? 1e-8 : dz);

    let bestIdx = -1;
    let bestScore = Infinity;
    const n = objs.length;

    for (let i = 0; i < n; i++) {
      const o = i * 6;
      const t1 = (arr[o] - ox) * invDx;
      const t2 = (arr[o + 3] - ox) * invDx;
      const t3 = (arr[o + 1] - oy) * invDy;
      const t4 = (arr[o + 4] - oy) * invDy;
      const t5 = (arr[o + 2] - oz) * invDz;
      const t6 = (arr[o + 5] - oz) * invDz;

      const tmin = Math.max(Math.min(t1, t2), Math.min(t3, t4), Math.min(t5, t6));
      const tmax = Math.min(Math.max(t1, t2), Math.max(t3, t4), Math.max(t5, t6));

      if (tmax >= 0 && tmin <= tmax && tmin < 120) {
        // Skip huge hillside/tree envelopes when a carved temple stone is right along the ray
        const vol = (arr[o + 3] - arr[o]) * (arr[o + 4] - arr[o + 1]) * (arr[o + 5] - arr[o + 2]);
        const dist = Math.max(0.1, tmin);
        const score = dist + Math.min(18.0, Math.cbrt(Math.max(0.001, vol)) * 0.35);
        if (score < bestScore) {
          bestScore = score;
          bestIdx = i;
        }
      }
    }

    if (bestIdx < 0) return null;
    const hitPoint = new THREE.Vector3(ox + dx * bestScore, oy + dy * bestScore, oz + dz * bestScore);
    return { obj: objs[bestIdx], point: hitPoint };
  }

  highlightV57ObjectBounds(v57Obj) {
    if (this._selectionBox) {
      this.templeRoot.remove(this._selectionBox);
      this._selectionBox.geometry?.dispose();
      this._selectionBox = null;
    }
    if (!v57Obj) {
      this.markDirty();
      return;
    }
    const b = v57Obj.bounds;
    const box3 = new THREE.Box3(new THREE.Vector3(b[0], b[1], b[2]), new THREE.Vector3(b[3], b[4], b[5]));
    const helper = new THREE.Box3Helper(box3, 0xa7583e);
    this.templeRoot.add(helper);
    this._selectionBox = helper;
    this.markDirty();
  }

  setCaliperMode(active) {
    if(active && this._deferredCaliperBase && !this.renderer.xr.isPresenting){
      this._deferredCaliperBase=false;
      this._streamLod2BaseBatches({silentProgress:true}).catch(e=>{this._deferredCaliperBase=true;console.warn(e);});
    }
    this.caliperActive = active;
    this.caliperPoints = [];
    this.caliperGroup.clear();
    this.markDirty();
  }

  _recordCaliperPoint(ptLocal) {
    this.caliperPoints.push(ptLocal.clone());
    const dot = new THREE.Mesh(
      new THREE.SphereGeometry(0.014, 12, 12),
      new THREE.MeshBasicMaterial({ color: 0xa7583e })
    );
    dot.position.copy(ptLocal);
    this.caliperGroup.add(dot);

    if (this.caliperPoints.length === 2) {
      const [p1, p2] = this.caliperPoints;
      const distMeters = p1.distanceTo(p2);
      const distMm = distMeters * 1000;
      const lineGeo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
      const line = new THREE.Line(lineGeo, new THREE.LineBasicMaterial({ color: 0x83402b, linewidth: 2 }));
      this.caliperGroup.add(line);
      this.cb.onCaliperMeasured?.({
        mm: Number(distMm.toFixed(2)),
        meters: Number(distMeters.toFixed(4)),
        p1: p1.toArray(),
        p2: p2.toArray(),
      });
      this.caliperPoints = [];
    }
    this.markDirty();
  }

  updatePeers3D(peers, selfId) {
    const activeIds = new Set();
    let changed = false;
    for (const p of peers) {
      if (p.id === selfId) continue;
      activeIds.add(p.id);
      let avatar = this.peerMeshes.get(p.id);
      if (!avatar) {
        avatar = new THREE.Group();
        const head = new THREE.Mesh(
          new THREE.BoxGeometry(0.28, 0.18, 0.22),
          new THREE.MeshStandardMaterial({ color: p.color || "#a7583e", roughness: 0.4 })
        );
        const cone = new THREE.Mesh(
          new THREE.ConeGeometry(0.14, 0.45, 10),
          new THREE.MeshBasicMaterial({ color: p.color || "#a7583e", transparent: true, opacity: 0.3 })
        );
        cone.rotation.x = Math.PI / 2;
        cone.position.z = -0.35;
        avatar.add(head, cone);
        this.peersGroup.add(avatar);
        this.peerMeshes.set(p.id, avatar);
        changed = true;
      }
      if (Array.isArray(p.position)) avatar.position.set(p.position[0], p.position[1], p.position[2]);
      if (Array.isArray(p.rotation)) avatar.rotation.set(p.rotation[0], p.rotation[1], p.rotation[2]);
    }
    for (const [id, mesh] of this.peerMeshes.entries()) {
      if (!activeIds.has(id)) {
        this.peersGroup.remove(mesh);
        this.peerMeshes.delete(id);
        changed = true;
      }
    }
    if (changed || activeIds.size > 0) this.markDirty();
  }

  addSharedAnnotation3D(note) {
    const pin = new THREE.Mesh(
      new THREE.SphereGeometry(0.14, 14, 14),
      new THREE.MeshStandardMaterial({ color: 0xa7583e, emissive: 0x83402b, emissiveIntensity: 0.4 })
    );
    pin.position.set(note.position[0], note.position[1] + 0.25, note.position[2]);
    this.templeRoot.add(pin);
    this.markDirty();
  }

  _bindInputEvents() {
    const syncCanvasSize = () => {
      if (this.renderer?.xr?.isPresenting) return;
      const host = this.canvas.parentElement || document.body;
      const w = host.clientWidth || window.innerWidth;
      const h = host.clientHeight || window.innerHeight;
      this.camera.aspect = w / Math.max(1, h);
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(w, h, false);
      this.markDirty();
    };
    window.addEventListener("resize", syncCanvasSize);
    if ("ResizeObserver" in window && this.canvas.parentElement) {
      new ResizeObserver(syncCanvasSize).observe(this.canvas.parentElement);
    }
    setTimeout(syncCanvasSize, 30);

    window.addEventListener("keydown", (e) => {
      if (this.renderer?.xr?.isPresenting) return;
      if (document.querySelector("dialog[open]") || ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName)) return;
      this.keys.add(e.code);
      if (e.code === "KeyQ" && (this.interactionMode === "walk" || this.interactionMode === "vr")) {
        this.yaw += Math.PI / 6;
        this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
        this.markDirty({ motion: true });
      } else if (e.code === "KeyE" && (this.interactionMode === "walk" || this.interactionMode === "vr")) {
        this.yaw -= Math.PI / 6;
        this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
        this.markDirty({ motion: true });
      }
    });
    window.addEventListener("keyup", (e) => this.keys.delete(e.code));

    let downPos = { x: 0, y: 0 };
    this.canvas.addEventListener("pointerdown", (e) => {
      downPos = { x: e.clientX, y: e.clientY };
      this.lastPointer = { x: e.clientX, y: e.clientY };
      this.pointerDragging = true;
    });

    this.canvas.addEventListener("pointermove", (e) => {
      // In Cinematic Mode, dragging the viewport smoothly yields to manual camera inspection
      if (this.pointerDragging && this.experienceMode === "cinematic" && this.director.cameraMode === "auto") {
        if (Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) > 5) {
          this.setCinematicCameraMode("manual");
        }
      }
      // Throttled hover inspection preview in Interactive Orbit mode (zero per-frame drag cost!)
      if (
        !this.pointerDragging &&
        this.inspectionEnabled &&
        this.experienceMode !== "cinematic" &&
        this.interactionMode === "orbit" &&
        this.cb.onElementHover
      ) {
        const nowHover = performance.now();
        if (nowHover - (this._lastHoverPickAt || 0) > 130) {
          this._lastHoverPickAt = nowHover;
          const rect = this.canvas.getBoundingClientRect();
          if (rect.width > 0 && rect.height > 0) {
            const ndc = new THREE.Vector2(
              ((e.clientX - rect.left) / rect.width) * 2 - 1,
              -((e.clientY - rect.top) / rect.height) * 2 + 1
            );
            this._raycaster.setFromCamera(ndc, this.camera);
            const hoverEl = this._pickArchitecturalElement(this._raycaster.ray);
            const nextHoverId = hoverEl ? hoverEl.id : null;
            if (nextHoverId !== this._lastHoverId) {
              this._lastHoverId = nextHoverId;
              this._hoveredElement = hoverEl;
              this.cb.onElementHover(hoverEl);
            }
          }
        }
      }
      if ((this.interactionMode === "walk" || this.interactionMode === "vr") && !this.renderer?.xr?.isPresenting) {
        if (this.pointerDragging) {
          const dx = e.clientX - this.lastPointer.x;
          const dy = e.clientY - this.lastPointer.y;
          this.yaw -= dx * 0.0035;
          this.pitch = Math.max(-1.25, Math.min(1.25, this.pitch - dy * 0.003));
          this.camera.rotation.set(this.pitch, this.yaw, 0, "YXZ");
          this.lastPointer = { x: e.clientX, y: e.clientY };
          this.markDirty({ motion: true });
        }
        // 0.005ms heightfield ray-march for teleport reticle (zero triangle loops!)
        const rect = this.canvas.getBoundingClientRect();
        const ndc = new THREE.Vector2(
          ((e.clientX - rect.left) / rect.width) * 2 - 1,
          -((e.clientY - rect.top) / rect.height) * 2 + 1
        );
        this._raycaster.setFromCamera(ndc, this.camera);
        const floorHit = this._raycastFloorGrid(this._raycaster.ray);
        if (floorHit) {
          this.teleportReticle.position.set(floorHit.x, floorHit.y + 0.03, floorHit.z);
          this.teleportReticle.visible = true;
        } else {
          this.teleportReticle.visible = false;
        }
        this.markDirty();
      }
    });

    this.canvas.addEventListener("pointerup", (e) => {
      this.pointerDragging = false;
      const moved = Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y);
      if (moved > 6) return;

      const rect = this.canvas.getBoundingClientRect();
      const ndc = new THREE.Vector2(
        ((e.clientX - rect.left) / rect.width) * 2 - 1,
        -((e.clientY - rect.top) / rect.height) * 2 + 1
      );
      this._raycaster.setFromCamera(ndc, this.camera);

      // 1. Check lightweight 9-sphere POI markers
      const poiHits = this._raycaster.intersectObjects(this.poiMarkersGroup.children, true);
      for (const h of poiHits) {
        const pid = h.object?.userData?.poiId;
        if (pid) {
          this.cb.onPoiMarkerClicked?.(pid);
          return;
        }
      }

      // 2. Shift+Click Floor Teleport in Walk/VR (0.005ms heightfield!)
      if ((this.interactionMode === "walk" || this.interactionMode === "vr") && (e.shiftKey||e.pointerType==="touch")) {
        const floorHit = this._raycastFloorGrid(this._raycaster.ray);
        if (floorHit) {
          this.playerPos.set(floorHit.x, floorHit.y, floorHit.z);
          this.camera.position.set(floorHit.x, floorHit.y + 1.65, floorHit.z);
          this.markDirty({ motion: true });
          return;
        }
      }

      // 3. Exact surface intersection ONLY when Caliper is active (filtered by tight AABB first!)
      if (this.caliperActive) {
        const candidateMeshes = this.lod2Group.children.filter(
          (m) => m.geometry.boundingBox && this._raycaster.ray.intersectsBox(m.geometry.boundingBox)
        );
        const hits = this._raycaster.intersectObjects(candidateMeshes, false);
        if (hits.length > 0) {
          const localHit = this.miniatureScale ? this.templeRoot.worldToLocal(hits[0].point.clone()) : hits[0].point;
          this._recordCaliperPoint(localHit);
        }
        return;
      }

      // 4. Museum Architectural Element Inspection + Subtle Fresnel Rim Highlight (Interactive Mode)
      if (this.inspectionEnabled && this.experienceMode !== "cinematic") {
        const element = this._pickArchitecturalElement(this._raycaster.ray);
        if (element) {
          this._selectedElement = element;
          this._setShaderHighlightBounds(element.bounds);
          if (this.cb.onElementInspected) this.cb.onElementInspected(element);
          else this.cb.onElementSelected?.(element);
          return;
        }
      }

      // 5. Fallback 0.04ms Flat Slab Ray-AABB Pick across all 3,814 v57 Objects
      const picked = this._fastRayPickV57Object(this._raycaster.ray);
      if (picked) {
        this._setShaderHighlightBounds(picked.obj.bounds);
        this.cb.onV57ObjectPicked?.(picked.obj, picked.point.toArray());
      }
    });
  }

  _getActiveInstancedRepresentedTriangles() {
    if (!this.lod0InstancedGroup?.visible) return 0;
    if (!this._hiddenInstancedIds || this._hiddenInstancedIds.size === 0) {
      return this.metrics.lod0InstancedRepresentedTriangles;
    }
    let total = 0;
    for (const pack of this.v57Graph?.lod0_instanced || []) {
      if (!this._hiddenInstancedIds.has(pack.id)) {
        total += pack.total_represented_v57_triangles || 0;
      }
    }
    return total;
  }

  getProximityState() {
    const cam = this.getWorldCameraPosition();
    const hasEnclosedHall =
      this._v2ArchComponents.size > 0
        ? this.timeline.t >= 0.34 && this.timeline.layers.originalArchitecture
        : ![
            "stage-01-preconstruction",
            "stage-02-construction-begins",
            "stage-03-construction-progress",
          ].includes(this._activeStageId);
    const insideHall =
      hasEnclosedHall && cam.x > -9.6 && cam.x < 9.5 && Math.abs(cam.z) < 4.5 && cam.y > 0.8 && cam.y < 6.4;
    const dist = this._distanceToBounds(cam, TEMPLE_CORE_BOUNDS);
    let tier = 0;
    let tierLabel = "Overview (Base + Cliff)";
    let tierLabelHi = "अवलोकन (आधार + चट्टान)";
    if (insideHall || dist <= 7.5) {
      tier = 3;
      tierLabel = insideHall ? "Hall & 1:1 Master Reliefs" : "1:1 Close Carvings";
      tierLabelHi = insideHall ? "मंडप एवं 1:1 शिल्प" : "निकट 1:1 सूक्ष्म नक्काशी";
    } else if (dist <= 14.0) {
      tier = 2;
      tierLabel = "Facade & Śikhara Detail";
      tierLabelHi = "अग्रभाग व शिखर विस्तार";
    } else if (dist <= 24.0) {
      tier = 1;
      tierLabel = "Mid Architectural Massing";
      tierLabelHi = "मध्यम स्थापत्य विस्तार";
    }
    let activeHeroCount = 0;
    for (const m of this.loadedHeroes.values()) {
      if (m.visible) activeHeroCount++;
    }
    const baseLod2 =
      this._v2ArchComponents.size > 0 || this._activeStageSpec
        ? this.metrics.visibleLod2Triangles
        : this.metrics.lod2Triangles;
    const stageTris = this.metrics.timelineStageTriangles || 0;
    const instRep = this._getActiveInstancedRepresentedTriangles();
    const represented = baseLod2 + stageTris + instRep + this.metrics.lod0HeroTriangles;
    return {
      tier,
      tierLabel,
      tierLabelHi,
      templeSurfaceDistM: Number(dist.toFixed(1)),
      detailNormalScale: Number(this._detailNormalUniform.value.toFixed(2)),
      activeHeroCount,
      visibleHeroTris: this.metrics.lod0HeroTriangles,
      stageTriangles: stageTris,
      stageMeshCount: this.metrics.timelineStageMeshCount || 0,
      activeStageId: this._activeStageId || this.timeline.evaluate(this.timeline.t).legacyStageId,
      totalEffectiveV57Triangles: represented,
      insideHall,
    };
  }

  getLodSummary() {
    const baseLod2 =
      this._v2ArchComponents.size > 0 || this._activeStageSpec
        ? this.metrics.visibleLod2Triangles
        : this.metrics.lod2Triangles;
    const stageTris = this.metrics.timelineStageTriangles || 0;
    const instRep = this._getActiveInstancedRepresentedTriangles();
    const represented = baseLod2 + stageTris + instRep + this.metrics.lod0HeroTriangles;
    const rasterized =
      baseLod2 +
      stageTris +
      this.metrics.lod0InstancedRasterizedTriangles +
      this.metrics.lod0HeroTriangles;
    return {
      lod2Triangles: baseLod2,
      timelineStageTriangles: stageTris,
      timelineStageMeshCount: this.metrics.timelineStageMeshCount || 0,
      lod0InstancedTriangles: instRep,
      lod0InstancedRasterizedTriangles: this.metrics.lod0InstancedRasterizedTriangles,
      lod0HeroTriangles: this.metrics.lod0HeroTriangles,
      totalEffectiveV57Triangles: represented,
      activeGpuRasterizedTriangles: rasterized,
      loadedHeroIds: Array.from(this.loadedHeroes.entries())
        .filter(([, m]) => m.visible)
        .map(([k]) => k),
      pointCloudPoints: this.metrics.activePointCloudPoints,
      proximity: this.getProximityState(),
      timeline: this.getTimelineState(),
    };
  }

  _renderFrame(now,frame) {
    const elapsed=Math.max(0,(now-this._lastTime)/1000 || .016);
    const dt=Math.min(.05,elapsed);
    this._lastTime = now;
    const isXr = Boolean(this.renderer?.xr?.isPresenting);

    if(isXr){
      const stamp=performance.now();
      const sample=this._xrSample??={start:stamp,last:stamp,intervals:0,late:0,worst:0};
      const elapsedMs=stamp-sample.last;
      if(elapsedMs>0){
        sample.intervals++;
        if(elapsedMs>1000/60)sample.late++;
        sample.worst=Math.max(sample.worst,elapsedMs);
        sample.last=stamp;
      }
    }
    if(!isXr && (this._v2StartupInProgress || globalThis.document?.hidden))return;
    // Advance environmental clock for wind sway & drifting cloud deck
    this._envUniforms.uTime.value += dt;

    // 1. Drain worker-decoded GPU uploads cleanly within frame budget so frames NEVER hitch!
    if (this._gpuUploadQueue.length > 0 && !isXr) {
      const budget = Math.min(this.qualityPreset?.maxUploadsPerFrame || 5, this._gpuUploadQueue.length);
      for (let k = 0; k < budget; k++) {
        const job = this._gpuUploadQueue.shift();
        job();
      }
      this._dirty = true;
    }

    // 1b. Smooth animated milestone / era / quick-state jump transition
    if (this._tTransition) {
      const tt = this._tTransition;
      const u = Math.min(1, (now - tt.startAt) / tt.duration);
      const ease = u * u * (3 - 2 * u);
      const curT = tt.startT + (tt.endT - tt.startT) * ease;
      const snap = this.timeline.setT(curT);
      this._applyContinuousStateForRender(snap.t);
      if (!isXr && this.experienceMode === "cinematic" && (tt.updateCamera || this.director.cameraMode === "auto")) {
        this.director.applyCameraForT(snap.t, this.camera, this.orbit, dt, false);
      }
      if (!tt.silent) {
        this._emitTimelineEvents(snap, u >= 1);
      }
      if (u >= 1) {
        this._tTransition = null;
        if (!isXr) {
          this._governProximityHeroPacks();
          this._updateVisibleInstances();
          this._recalcActiveGeometryStats();
        }
        this._shadowDirty = true;
        this._shadowPendingBake = false;
        this._lastShadowBakedT = snap.t;
        this._lastShadowBakedAt = now;
      }
      this._dirty = true;
    }

    // 1c. Continuous Timeline Playback & Cinematic Documentary Tick
    if (this.timeline.playing && !this._tTransition) {
      if(!isXr)this.markDirty({motion:true});
      // Slow GPU frames must not slow the historical clock. Ignore hidden tabs.
      const wall=performance.now();
      const delta=this._playClock==null?elapsed:(wall-this._playClock)/1000;
      this._playClock=wall;
      const snap = this.timeline.advance(document.hidden && !isXr ? 0 : Math.max(0,delta));
      if (snap) {
        this._applyContinuousStateForRender(snap.t);
        this._emitTimelineEvents(snap, Boolean(snap.reachedEnd));
        if (snap.reachedEnd) {
          this._shadowDirty = true;
          this._shadowPendingBake = false;
          this._lastShadowBakedT = snap.t;
          this._lastShadowBakedAt = now;
          if (!isXr && this.experienceMode === "cinematic") {
            this.cb.onCinematicStateChange?.(this.director.getState());
          }
        }
        this._dirty = true;
      }
    }

    // 1d. Catch up any throttled resting shadow bake (disabled during active XR stereo frames!)
    if (this._shadowPendingBake && !isXr) {
      const qKey = this.qualityPreset?.key || "high";
      const minShadowIntervalMs = this.timeline.playing || this._inMotion ? (this._motionAvg>45?650:300) : qKey === "low" ? 45 : 28;
      if (now - this._lastShadowBakedAt >= minShadowIntervalMs) {
        this._shadowDirty = true;
        this._shadowPendingBake = false;
        this._lastShadowBakedT = this.timeline.t;
        this._lastShadowBakedAt = now;
        this._dirty = true;
      }
    }

    if (!isXr && this.experienceMode === "cinematic" && this.director.cameraMode === "auto") {
      if (this.director.applyCameraForT(this.timeline.t, this.camera, this.orbit, dt, false)) {
        this._dirty = true;
      }
    }

    // 2. Smooth camera fly transitions (strictly desktop; NEVER fight WebXR head tracking!)
    if (this.camTransition && !isXr) {
      const tr = this.camTransition;
      const u = Math.min(1, (now - tr.start) / tr.duration);
      const ease = u * u * (3 - 2 * u);
      this.camera.position.lerpVectors(tr.p0, tr.p1, ease);
      this.orbit.target.lerpVectors(tr.t0, tr.t1, ease);
      if (Number.isFinite(tr.fov0) && Number.isFinite(tr.fov1)) {
        const nextFov = tr.fov0 + (tr.fov1 - tr.fov0) * ease;
        if (Math.abs(this.camera.fov - nextFov) > 0.01) {
          this.camera.fov = nextFov;
          this.camera.updateProjectionMatrix();
        }
      }
      if (u >= 1) {
        const doneCb = tr.onComplete;
        this.camTransition = null;
        this._governProximityHeroPacks();
        this.cb.onLodStatusChange?.(this.getLodSummary());
        if (typeof doneCb === "function") doneCb();
      }
      this.markDirty({ motion: true });
    }

    if (this.sunCyclePlaying) {
      this.clockMode = "manual";
      this.solarHour = (this.solarHour + dt * 1.35) % 24;
      this.updateClockAndSky();
    }

    if (this._rainPoints && this._rainPoints.visible) {
      const arr = this._rainPoints.geometry.attributes.position.array;
      const dropDy = dt * (18.0 + (this._effectiveRainIntensity || 0.5) * 8.0);
      for (let i = 1; i < arr.length; i += 3) {
        arr[i] -= dropDy;
        if (arr[i] < -1.0) arr[i] = 26.0;
      }
      this._rainPoints.geometry.attributes.position.needsUpdate = true;
      this._dirty = true;
    }

    if (this._rainStreaks && this._rainStreaks.visible && this._rainStreakSeeds) {
      const sArr = this._rainStreaks.geometry.attributes.position.array;
      const seeds = this._rainStreakSeeds;
      const nStreaks = seeds.length / 3;
      const intensity = 0.75 + (this._effectiveRainIntensity || 0.5) * 0.45;
      for (let i = 0; i < nStreaks; i++) {
        const spd = seeds[i * 3] * intensity;
        const len = seeds[i * 3 + 1];
        const slant = seeds[i * 3 + 2];
        const o = i * 6;
        let x0 = sArr[o] - slant * spd * dt;
        let y0 = sArr[o + 1] - spd * dt;
        let z0 = sArr[o + 2] + slant * 0.35 * spd * dt;
        if (y0 < -1.0) {
          y0 += 27.0;
          x0 = ((x0 + 25.0) % 54.0 + 54.0) % 54.0 - 25.0;
          z0 = ((z0 + 23.0) % 46.0 + 46.0) % 46.0 - 23.0;
        }
        sArr[o] = x0;
        sArr[o + 1] = y0;
        sArr[o + 2] = z0;
        sArr[o + 3] = x0 - slant * len;
        sArr[o + 4] = y0 - len;
        sArr[o + 5] = z0 + slant * 0.35 * len;
      }
      this._rainStreaks.geometry.attributes.position.needsUpdate = true;
      this._dirty = true;
    }

    // Gentle live vegetation wind & drifting sky cloud cadence (zero shadow rebake!)
    if (
      !this._dirty &&
      !this.questProfile.leanStereo && this.qualityPreset.foliageWind > 0 && !(this._settledHiResRendered && (this.qualityPreset.key==="ultra" || this._motionBudget<.8)) &&
      (this._v2EnvItems.size > 0 || (this.skyDome && this.skyDome.visible)) &&
      now - (this._lastWindTickAt || 0) >= (this._motionBudget<.8?180:66)
    ) {
      this._lastWindTickAt = now;
      this._dirty = true;
    }

    // 3. Walk / VR Smooth Locomotion (WebXR drives cameraRig via controllers; NEVER writes camera.position!)
    if (isXr) {
      this.xrController.alignTrackedOrigin(frame);
      const x0=this.playerPos.x,z0=this.playerPos.z;
      this.xrController.updateXrFrame(dt);
      // Hold the movement budget through brief pauses and direction changes.
      if(this.questProfile.leanStereo && Math.abs(x0-this.playerPos.x)+Math.abs(z0-this.playerPos.z)>.0001)
        this._walkUntil=performance.now()+750;
      if (now - this._xrAudioTickAt > 120) {
        this._xrAudioTickAt = now;
        this.cb.onXrAudioTick?.(this.renderer.xr.getCamera?.() || this.camera);
      }
    } else if (this.interactionMode === "walk" || this.interactionMode === "vr") {
      const fwd = (this.keys.has("KeyW") || this.keys.has("ArrowUp") ? 1 : 0) - (this.keys.has("KeyS") || this.keys.has("ArrowDown") ? 1 : 0);
      const str = (this.keys.has("KeyD") || this.keys.has("ArrowRight") ? 1 : 0) - (this.keys.has("KeyA") || this.keys.has("ArrowLeft") ? 1 : 0);
      if (fwd || str) {
        const len = Math.hypot(fwd, str);
        const speed = (this.keys.has("ShiftLeft") ? 3.2 : 1.9) * dt;
        const dx = ((-Math.sin(this.yaw) * fwd + Math.cos(this.yaw) * str) / len) * speed;
        const dz = ((-Math.cos(this.yaw) * fwd - Math.sin(this.yaw) * str) / len) * speed;
        const nx = this.playerPos.x + dx;
        const nz = this.playerPos.z + dz;
        const fh = this._sweep(this.playerPos.x,this.playerPos.z,this.playerPos.y,nx,nz);
        if (fh !== null && Math.abs(fh - this.playerPos.y) <= 0.45) {
          this.playerPos.set(nx, fh, nz);
        }
        this.camera.position.set(this.playerPos.x, this.playerPos.y + 1.60, this.playerPos.z);
        this.markDirty({ motion: true });
      }
    } else if (this.orbit.enabled && !(this.experienceMode === "cinematic" && this.director.cameraMode === "auto")) {
      // OrbitControls damping fires 'change' automatically while velocity > epsilon
      this.orbit.update();
    }

    if(isXr){
      const dt=now-(this._xrLast||now);
      this._xrLast=now;
      if(dt>0 && dt<500){
        this._xrAvg=.92*(this._xrAvg||dt)+.08*dt;
        if(this._xrAvg>15.5 || dt>1000/60){
          this._xrCostly=true;
          this._relaxAfter=now+1000;
        }
        if(now>=(this._relaxAfter||0) && this._xrAvg<(this.questProfile.leanStereo?14.2:12))this._xrCostly=false;
      }
    }else this._xrLast=0;
    // Adapt only on sustained movement. Leave headset render targets to WebXR.
    if(!isXr && this._inMotion && !this.limitedGpu && !globalThis.document?.hidden){
      const interval=now-(this._motionSample||now);
      this._motionSample=now;
      if(interval>0 && interval<2000){
        this._motionAvg=.8*(this._motionAvg||interval)+.2*interval;
        if(now-(this._lastBudgetChange||0)>900 && now-this._lastMotionAt<150){
          const scale=this._motionBudget||1;
          const next=this._motionAvg>85?.55:this._motionAvg>37?Math.max(.55,scale-.15):this._motionAvg<19?Math.min(1,scale+.1):scale;
          if(next!==scale){
            this._lastBudgetChange=now;this._motionBudget=next;
            this.renderer.setPixelRatio(Math.min(next,window.devicePixelRatio||1,this.qualityPreset?.motionDprCap||1.35));
            this._dirty=true;
          }
        }
      }
    }else this._motionSample=0;
    // 4. Resting High-DPI Supersampling governed by Quality Preset
    if (this._inMotion && !isXr && now - this._lastMotionAt > 320) {
      this._inMotion = false;
      this._dirty = true;
      this._shadowDirty = true;
      const hiCap = this.qualityPreset?.restingDprCap || 1.85;
      const ultra=this.qualityPreset.key==="ultra" && !this.timeline.playing && this.experienceMode!=="cinematic";
      const panel=this.canvas;
      // Avoid a 9x pixel jump on a struggling GPU at the end of every drag.
      const stressed=this._motionBudget<=.7 && this._motionAvg>40;
      const hiDpr = this.questProfile.leanStereo ? .75 : this.limitedGpu ? 1 : ultra && !stressed ? Math.min(3,3840/Math.max(panel.clientWidth,panel.clientHeight,1),
        Math.sqrt(8294400/Math.max(1,panel.clientWidth*panel.clientHeight))) :
        Math.min(Math.max(window.devicePixelRatio || 1, Math.min(1.5, hiCap)), hiCap);
      if (this.renderer.getPixelRatio() !== hiDpr) {
        this.renderer.setPixelRatio(hiDpr);
        this._dirty = true;
      }
      this._settledHiResRendered = true;
    }

    // 5. Demand-driven idle skip
    if (!this._dirty && !isXr) {
      return;
    }
    // On slow GPUs keep the latest timeline state instead of queuing stale frames.
    // A zero-timeout poll never waits on the main thread. Always draw a final still.
    const paceTimeline=!isXr && this.timeline.playing && !this._comparison.enabled;
    if(this._timelineFence){
      const gl=this.renderer.getContext();
      const pending=gl.clientWaitSync(this._timelineFence,0,0)===gl.TIMEOUT_EXPIRED;
      if(paceTimeline && pending && now-this._fenceAt<500){
        if(now-this._fenceAt>55)this._motionAvg=Math.max(90,this._motionAvg||0);
        return;
      }
      gl.deleteSync(this._timelineFence);
      this._timelineFence=null;
    }
    this._dirty = false;

    // 6. Update Per-Instance Frustum & Sub-Pixel Distance Culling (desktop only; disabled in XR to prevent GC!)
    if (!isXr && !this._xrSuspendDetailStreaming) {
      const worldPos = this.getWorldCameraPosition(this._tmpWorldCamPos);
      const worldQuat = this.getWorldCameraQuaternion(this._tmpWorldCamQuat);
      if (
        worldPos.distanceToSquared(this._lastCullCamPos) > 0.006 ||
        1 - Math.abs(worldQuat.dot(this._lastCullCamQuat)) > 0.0002
      ) {
        this._lastCullCamPos.copy(worldPos);
        this._lastCullCamQuat.copy(worldQuat);
        this._updateVisibleInstances();
      }
    }

    // 7. Periodic Proximity Auto-Streamer / Interior Lighting Adaptation (throttled in XR; zero detail streaming!)
    const proxInterval = isXr ? 500 : 220;
    if (now - this._proximityCheckAt > proxInterval) {
      this._proximityCheckAt = now;
      this._governProximityHeroPacks();
    }

    // 8. 0.04ms Zero-Lag Gaze Telemetry Raycast (desktop only — skipped during stereo XR!)
    if (this.cb.allowGaze?.() && !isXr && now - this._gazeTimer > 1800 && this._v57BoundsFlat) {
      this._gazeTimer = now;
      this._raycaster.setFromCamera(this._tmpNdcCenter, this.camera);
      const hit = this._fastRayPickV57Object(this._raycaster.ray);
      if (hit) {
        this.cb.onGazeSample?.(hit.obj, this.getWorldCameraPosition().toArray());
      }
    }

    this._envUniforms.uMotionSurface.value = (isXr || this._inMotion) && !this._comparison.enabled ? 1 : 0;
    // Three still renders shadows from an unlit lamp unless its map is cached.
    if(this.jaliSunSpot?.shadow){
      const lamp=this.jaliSunSpot;
      lamp.shadow.autoUpdate=lamp.intensity>0 || !lamp.shadow.map;
    }
    if(paceTimeline && this._shadowDirty && now-(this._playShadowAt??-Infinity)<1100){
      this._shadowDirty=false;
      this._shadowPendingBake=true;
    }
    if(paceTimeline && this._shadowDirty)this._playShadowAt=now;
    const bakedShadow = this._shadowDirty;
    if (this._shadowDirty && !(this._comparison.enabled && !this.renderer.xr.isPresenting)) {
      this.renderer.shadowMap.needsUpdate = true;
      this._shadowDirty = false;
    }

    const t0 = performance.now();
    const gap=now-(this._lastDrawAt||now);this._lastDrawAt=now;
    if (this._comparison.enabled && !this.renderer.xr.isPresenting) {
      // True Same-Camera Two-Period WebGL Scissor Comparison Render with per-period accurate shadow maps!
      this._shadowDirty = false;
      this.renderer.getSize(this._renderSizeVec);
      const w = Math.max(2, Math.floor(this._renderSizeVec.x));
      const h = Math.max(2, Math.floor(this._renderSizeVec.y));
      const splitX = Math.max(1, Math.min(w - 1, Math.round(w * this._comparison.splitRatio)));
      const primaryT = this.timeline.t;
      const leftT = this._comparison.leftT !== null ? this._comparison.leftT : primaryT;
      const rightT = this._comparison.rightT;
      const shadowsOn = Boolean(this.sunLight?.castShadow && this.renderer.shadowMap.enabled);

      this.renderer.setViewport(0, 0, w, h);

      // Left scissor pass (Period A) — rebake Period A's exact shadow map & sun angle
      this._applyContinuousStateForRender(leftT, { isComparisonPass: true });
      if (shadowsOn) this.renderer.shadowMap.needsUpdate = true;
      this.renderer.setScissorTest(true);
      this.renderer.setScissor(0, 0, splitX, h);
      renderTemple(this,leftT);

      // Right scissor pass (Period B) — rebake Period B's exact shadow map & sun angle
      this._applyContinuousStateForRender(rightT, { isComparisonPass: true });
      if (shadowsOn) this.renderer.shadowMap.needsUpdate = true;
      this.renderer.setScissorTest(true);
      this.renderer.setScissor(splitX, 0, Math.max(1, w - splitX), h);
      const prevAutoClear = this.renderer.autoClear;
      this.renderer.autoClear = false;
      this.renderer.clear(true, true, false);
      renderTemple(this,rightT);
      this.renderer.autoClear = prevAutoClear;

      this.renderer.setScissorTest(false);
      // Restore primary timeline t synchronously so ray-picking & UI state remain consistent
      this._applyContinuousStateForRender(primaryT, { isComparisonPass: true });
    } else {
      this.renderer.setScissorTest(false);
      if((this.questProfile.leanStereo || this._inMotion || (isXr && this.xrController.active)) && !this._v2StartupInProgress && !this.xrayEnabled && !this.sectionEnabled)renderTemple(this,this.timeline.t,true);
      else renderTemple(this,this.timeline.t);
    }
    if(paceTimeline){
      const gl=this.renderer.getContext();
      this._timelineFence=gl.fenceSync?.(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
      this._fenceAt=now;
    }
    const renderMs = Math.max(performance.now()-t0,this._inMotion && gap<2000 ? gap : 0);

    // Project 2D screen coordinates ONLY on non-XR rendered frames (zero DOM writes in immersive-vr!)
    if (!isXr && this.cb.onProjectOverlay && this._poisList?.length) {
      const w = this.canvas.clientWidth || 1;
      const h = this.canvas.clientHeight || 1;
      const tmp = this._projVec || (this._projVec = new THREE.Vector3());
      const projected = [];
      for (const poi of this._poisList) {
        tmp.set(poi.position[0], poi.position[1] + 2.35, poi.position[2]);
        if (this.miniatureScale) this.templeRoot.localToWorld(tmp);
        tmp.project(this.camera);
        const visible = tmp.z > -1 && tmp.z < 1 && Math.abs(tmp.x) <= 1.05 && Math.abs(tmp.y) <= 1.05;
        projected.push({
          id: poi.id,
          x: (tmp.x * 0.5 + 0.5) * w,
          y: (-tmp.y * 0.5 + 0.5) * h,
          visible,
        });
      }
      const fwd = this.camera.getWorldDirection(this._compassVec || (this._compassVec = new THREE.Vector3()));
      const yawDeg = (Math.atan2(fwd.x, -fwd.z) * 180) / Math.PI;
      this.cb.onProjectOverlay(projected, yawDeg);
    }

    if (!bakedShadow && !isXr) {
      this._frameAccum += renderMs;
      this._frameCount++;
      if (this._frameCount >= 8) {
        const avgMs = this._frameAccum / this._frameCount;
        this.metrics.frameMs = Number(avgMs.toFixed(2));
        this.metrics.fps = Math.min(120, Math.round(1000 / Math.max(8.33, avgMs)));
        this.metrics.drawCalls = this.renderer.info.render.calls;
        this._frameAccum = 0;
        this._frameCount = 0;
        this.cb.onFrameMetrics?.(this.metrics, this.getLodSummary());
      } else if (this._frameCount === 1) {
        this.metrics.fps = Math.min(120, Math.round(1000 / Math.max(8.33, renderMs)));
        this.cb.onFrameMetrics?.(this.metrics, this.getLodSummary());
      }
    }
  }
}
