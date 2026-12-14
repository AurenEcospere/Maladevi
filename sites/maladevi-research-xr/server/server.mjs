/**
 * Maladevi v57 Research WebXR + Explainable AI (XAI) Backend & CDN Streaming Server
 * Built on Node.js v24 native modules (node:http, node:sqlite, node:crypto, node:fs).
 *
 * Strictly read-only against output/blender-reconstruction and output/quest3-xr;
 * stores all user profile, consent, telemetry KPI, and XAI feedback records in
 * sites/maladevi-research-xr/data/maladevi_research.sqlite.
 */
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFile } from "node:child_process";
import { fileURLToPath } from "node:url";
import { DatabaseSync } from "node:sqlite";

import {
  FEATURE_DEFINITIONS,
  HISTORICAL_EPOCHS,
  POIS,
  KG_NODES,
  KG_EDGES,
  BASELINE_TOURS,
} from "./knowledge_graph.mjs";
import {
  computeExactShap,
  computeLime,
  computeKgProximity,
  extractUserFeatures,
  generateExplanationNLG,
  generateRecommendations,
  generateRealtimeCuratorScript,
} from "./xai_and_nlg.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, "..");
const PUBLIC_DIR = path.join(APP_ROOT, "public");
const DATA_DIR = path.join(APP_ROOT, "data");
const REPO_ROOT = path.resolve(APP_ROOT, "../..");

const QUEST_ASSETS_DIR = path.join(REPO_ROOT, "output/quest3-xr/project/assets");
const LOCAL_THREE_NODE_MODULES = path.join(APP_ROOT, "node_modules/three");
const LEGACY_THREE_NODE_MODULES = path.join(REPO_ROOT, "sites/maladevi-explore/node_modules/three");
const THREE_NODE_MODULES = fs.existsSync(LOCAL_THREE_NODE_MODULES)
  ? LOCAL_THREE_NODE_MODULES
  : LEGACY_THREE_NODE_MODULES;
const OUTPUT_DIR = path.join(REPO_ROOT, "output");
const FULL_RES_DIR = path.join(OUTPUT_DIR, "full-resolution-images");
const THUMB_DIR = path.join(OUTPUT_DIR, "thumbnails");
const RENDERS_DIR = path.join(OUTPUT_DIR, "blender-reconstruction/renders");

fs.mkdirSync(DATA_DIR, { recursive: true });

// Index all 200 attributed site photographs & archival CSVs once on startup
const fullResMap = new Map();
if (fs.existsSync(FULL_RES_DIR)) {
  for (const fname of fs.readdirSync(FULL_RES_DIR)) {
    const match = fname.match(/^(IMG-\d+)/i);
    if (match) fullResMap.set(match[1].toUpperCase(), path.join(FULL_RES_DIR, fname));
  }
}

let imageCatalogue = [];
try {
  imageCatalogue = JSON.parse(fs.readFileSync(path.join(OUTPUT_DIR, "images.json"), "utf8"));
} catch {
  imageCatalogue = [];
}
const imageMetaById = new Map(imageCatalogue.map((img) => [String(img.id).toUpperCase(), img]));

let evidenceRecords = [];
try {
  const csvText = fs.readFileSync(
    path.join(OUTPUT_DIR, "blender-reconstruction/research/reconstruction-evidence.csv"),
    "utf8"
  );
  const lines = csvText.trim().split(/\r?\n/);
  const headers = lines[0].split(",");
  evidenceRecords = lines.slice(1).map((line) => {
    const cols = line.split(",");
    const obj = {};
    headers.forEach((h, idx) => {
      obj[h] = cols[idx] || "";
    });
    return obj;
  });
} catch {
  evidenceRecords = [];
}

// Extract Maladevi-specific pages (114–120, 318–339) from Encyclopaedia OCR for fast local research search
let encyclopaediaPages = [];
try {
  const encRaw = JSON.parse(
    fs.readFileSync(path.join(OUTPUT_DIR, "blender-reconstruction/research/encyclopaedia-data.json"), "utf8")
  );
  const fullText = encRaw?.props?.pageProps?.fullText || "";
  const chunks = fullText.split(/<a href="https:\/\/jainqq\.org\/explore\/006774\/(\d+)">Page #\d+<\/a>/);
  for (let i = 1; i < chunks.length; i += 2) {
    const pageNo = Number(chunks[i]);
    const body = (chunks[i + 1] || "").replace(/[-_]{4,}/g, " ").replace(/\s+/g, " ").trim();
    if (
      (pageNo >= 114 && pageNo <= 120 && pageNo !== 121) ||
      (pageNo >= 318 && pageNo <= 340) ||
      /gyaraspur|maladevi|mālādevī/i.test(body)
    ) {
      if (pageNo === 121) continue; // Strictly exclude viewer p.121 (Khajuraho Parsvanatha) per AGENTS.md!
      encyclopaediaPages.push({
        page: pageNo,
        url: `https://jainqq.org/explore/006774/${pageNo}`,
        text: body.slice(0, 1400),
      });
    }
  }
} catch {
  encyclopaediaPages = [];
}

const VIDEO_MAP = {
  "stage4-evolution": {
    file: path.join(PUBLIC_DIR, "assets/videos/maladevi-stage4-evolution-1080p.mp4"),
    title_en: "Stage 4 Historical Evolution Film (2m 30s · 1080p 24fps Blender Eevee)",
    title_hi: "चरण 4 ऐतिहासिक विकास फ़िल्म (2 मि. 30 से. · 1080p 24fps ब्लेंडर ईवी)",
    disclaimer: "150-second 1080p 24fps Blender Eevee reconstruction evolution film built from the canonical v57 graphic-scale model; combines documented monument states with inferred construction/weathering and illustrative carving.",
  },
  "steady-daylight": {
    file: path.join(OUTPUT_DIR, "blender-reconstruction/video-textured-120/Textured-Steady-Daylight-2min.mp4"),
    title_en: "Textured Daylight Architectural Walkthrough (2m 00s · Model Render)",
    title_hi: "दिवा-प्रकाश स्थापत्य भ्रमण (2 मि. · मॉडल रेंडर)",
    disclaimer: "Blender model tour render (first 25s native 24fps, later slow shots 8fps->24fps interpolated); not headset capture or surveyed reality.",
  },
  "sun-cycle": {
    file: path.join(OUTPUT_DIR, "blender-reconstruction/video-textured-120/Textured-Sun-Cycle-2min.mp4"),
    title_en: "Solar Diurnal Lighting & Shadow Study (2m 00s · Model Render)",
    title_hi: "सूर्य-चक्र प्रकाश एवं छाया अध्ययन (2 मि. · मॉडल रेंडर)",
    disclaimer: "Illustrative sun-cycle study on the reconstruction model.",
  },
  "assembly-30s": {
    file: path.join(OUTPUT_DIR, "blender-reconstruction/video-final/Maladevi-30s-First-Assembly.mp4"),
    title_en: "Staged Structural Construction Visualization (0m 30s · Blender Build Stages)",
    title_hi: "चरणबद्ध संरचनात्मक निर्माण दृश्यीकरण (30 सेकंड · ब्लेंडर चरण)",
    disclaimer: "Programmed construction stage animation from the Blender model, NOT a live screen recording of the modelling session.",
  },
  "detail-tour": {
    file: path.join(OUTPUT_DIR, "blender-reconstruction/video-showcase-120/Maladevi-2min-Smooth-Detail-Tour.mp4"),
    title_en: "Close-Up Sculptural & Elevation Detail Showcase (2m 00s)",
    title_hi: "सूक्ष्म उत्कीर्णन एवं उन्नयन विवरण प्रदर्शन (2 मि.)",
    disclaimer: "Model close-up inspection showcase highlighting traced and provisional assemblies.",
  },
  "xr-preview": {
    file: path.join(OUTPUT_DIR, "quest3-xr/delivery/Maladevi-XR-Preview.mp4"),
    title_en: "Desktop XR Navigation Preview Capture (1m 06s)",
    title_hi: "डेस्कटॉप एक्सआर भ्रमण पूर्वावलोकन (1 मि. 06 से.)",
    disclaimer: "Desktop OpenXR-viewer preview capture on reduced Quest derivative, not physical headset footage.",
  },
};

// Initialize SQLite User Profile, Privacy Consent, Telemetry & XAI Feedback Database
const db = new DatabaseSync(process.env.MALADEVI_TEST_DB === "memory" ? ":memory:" : path.join(DATA_DIR, "maladevi_research.sqlite"));
db.exec(`
  PRAGMA journal_mode = WAL;
  CREATE TABLE IF NOT EXISTS consent_records (
    user_id TEXT PRIMARY KEY,
    consented INTEGER NOT NULL,
    policy_version TEXT NOT NULL,
    retention_days INTEGER NOT NULL DEFAULT 90,
    updated_at TEXT NOT NULL
  );
  CREATE TABLE IF NOT EXISTS user_profiles (
    user_id TEXT PRIMARY KEY,
    display_name TEXT,
    language TEXT NOT NULL DEFAULT 'en',
    xai_method TEXT NOT NULL DEFAULT 'SHAP',
    persona_override TEXT,
    feedback_modifiers_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL
  );
  CREATE TABLE IF NOT EXISTS telemetry_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    poi_id TEXT,
    v57_object TEXT,
    numeric_value REAL DEFAULT 0,
    meta_json TEXT,
    created_at TEXT NOT NULL
  );
  CREATE INDEX IF NOT EXISTS idx_telemetry_user ON telemetry_events(user_id);
  CREATE TABLE IF NOT EXISTS xai_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    poi_id TEXT NOT NULL,
    method TEXT NOT NULL,
    helpful INTEGER NOT NULL,
    top_features_json TEXT,
    note TEXT,
    created_at TEXT NOT NULL
  );
  CREATE TABLE IF NOT EXISTS uploaded_scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    scan_type TEXT NOT NULL,
    point_or_tri_count INTEGER DEFAULT 0,
    resolution_mm REAL,
    notes TEXT,
    created_at TEXT NOT NULL
  );
`);

export const PRIVACY_POLICY = {
  version: "2026.12-Research-Consent-v2",
  institution_scope: "Maladevi Digital Heritage & Explainable AI (XAI) Research Project",
  collected_signals: [
    {
      id: "gaze_ray",
      label_en: "View/Gaze Raycast Target (which architectural element or carving lies at center-of-view)",
      label_hi: "दृष्टि-केंद्र लक्ष्य (आप किस स्थापत्य भाग या उत्कीर्णन को देख रहे हैं)",
    },
    {
      id: "movement_path",
      label_en: "3D Spatial Path & Deviation from Baseline Guided Tour Routes",
      label_hi: "त्रिविम भ्रमण पथ एवं मानक मार्ग से विचलन",
    },
    {
      id: "dwell_depth",
      label_en: "Object Dwell Duration & Information Depth Tier Opened (Overview -> Metrology / LOD0)",
      label_hi: "ठहराव समय एवं खोले गए सूचना विस्तार स्तर (सामान्य परिचय से सूक्ष्म माप-विज्ञान तक)",
    },
    {
      id: "xai_feedback",
      label_en: "'Why This?' Explanation Triggers & Helpful/Not-Helpful Ratings",
      label_hi: "'यह सुझाव क्यों?' क्लिक एवं उपयोगी/अनुपयोगी प्रतिक्रिया",
    },
  ],
  not_collected: "No camera video frames, microphone audio, biometric iris images, IP geolocation, or personal identity documents leave your device.",
  retention_period: "Stored locally in maladevi_research.sqlite for up to 90 days (or purged immediately anytime via 'Opt-Out & Erase Data').",
  access_control: "Accessible strictly to the local research workstation running this experiment; never shared with third-party ad networks.",
  opt_out_behavior: "Selecting 'Opt-Out (Baseline Mode)' disables all behavioral logging and serves the curated linear and non-linear Baseline Guided Tours with full v57 3D detail.",
};

// Enforce the published retention window at startup, periodically, and before use.
db.exec(`CREATE TABLE IF NOT EXISTS derived_scores(
  user_id TEXT PRIMARY KEY, depth_score REAL, features_json TEXT, updated_at TEXT
)`);
function purgeResearch(id) {
  for (const table of ["telemetry_events", "xai_feedback", "derived_scores", "user_profiles"])
    db.prepare("DELETE FROM " + table + " WHERE user_id=?").run(id);
}
function expireResearch() {
  const cutoff = new Date(Date.now()-90*86400000).toISOString();
  for (const row of db.prepare("SELECT user_id FROM consent_records WHERE consented=1 AND updated_at<=?").all(cutoff)) {
    purgeResearch(row.user_id);
    db.prepare("DELETE FROM consent_records WHERE user_id=?").run(row.user_id);
  }
  for (const table of ["telemetry_events","xai_feedback"])
    db.prepare("DELETE FROM "+table+" WHERE created_at<=?").run(cutoff);
}
expireResearch();
setInterval(expireResearch, 3600000).unref();
function getConsent(userId) {
  const row = db.prepare("SELECT * FROM consent_records WHERE user_id = ?").get(userId);
  if (row?.consented && Date.now()-Date.parse(row.updated_at)>=90*86400000) {
    expireResearch();
    return { decided:false, consented:false };
  }
  if (row && row.policy_version !== PRIVACY_POLICY.version) return { decided:false, consented:false };
  return row ? { decided: true, consented: Boolean(row.consented), updated_at: row.updated_at, version: row.policy_version } : { decided: false, consented: false };
}

function getOrCreateProfile(userId) {
  if (!getConsent(userId).consented) return { language:"en", xai_method:"SHAP", feedback_modifiers:{} };
  let row = db.prepare("SELECT * FROM user_profiles WHERE user_id = ?").get(userId);
  if (!row) {
    const now = new Date().toISOString();
    db.prepare(
      "INSERT INTO user_profiles (user_id, display_name, language, xai_method, persona_override, feedback_modifiers_json, updated_at) VALUES (?, ?, 'en', 'SHAP', NULL, '{}', ?)"
    ).run(userId, `Researcher-${String(userId).slice(-4)}`, now);
    row = db.prepare("SELECT * FROM user_profiles WHERE user_id = ?").get(userId);
  }
  return {
    ...row,
    feedback_modifiers: JSON.parse(row.feedback_modifiers_json || "{}"),
  };
}

function summarizeUserTelemetry(userId) {
  const rows = db.prepare("SELECT event_type, poi_id, v57_object, numeric_value, meta_json FROM telemetry_events WHERE user_id = ? ORDER BY id ASC").all(userId);
  const poiDwellSec = {};
  const visitedSet = new Set();
  let totalDwellSec = 0;
  let maxDepthAccessed = 1;
  let depth3PlusCount = 0;
  let xrayCount = 0;
  let lod0InspectCount = 0;
  let whatIfCount = 0;
  let pathDeviationCount = 0;
  let gazeCarvingHits = 0;
  let gazeDecayHits = 0;
  let gazeIconographyHits = 0;
  let gazeStructureHits = 0;

  for (const r of rows) {
    if (r.poi_id && ["visit","dwell","lod_depth_access","micro_inspect"].includes(r.event_type)) visitedSet.add(r.poi_id);
    if (r.event_type === "dwell") {
      const sec = Math.max(0, Number(r.numeric_value || 0));
      totalDwellSec += sec;
      if (r.poi_id) poiDwellSec[r.poi_id] = (poiDwellSec[r.poi_id] || 0) + sec;
    } else if (r.event_type === "lod_depth_access") {
      const d = Math.round(Number(r.numeric_value || 1));
      if (d > maxDepthAccessed) maxDepthAccessed = d;
      if (d >= 3) depth3PlusCount++;
    } else if (r.event_type === "xray_toggle") {
      xrayCount++;
    } else if (r.event_type === "lod0_stream" || r.event_type === "micro_inspect") {
      lod0InspectCount++;
    } else if (r.event_type === "whatif_view") {
      whatIfCount++;
    } else if (r.event_type === "path_deviation") {
      pathDeviationCount++;
    } else if (r.event_type === "gaze") {
      let meta = {};
      try { meta = JSON.parse(r.meta_json || "{}"); } catch {}
      const layer = String(meta.layer || "");
      if (layer === "carved_ornament") gazeCarvingHits++;
      if (layer === "bedrock" || meta.provenance === "provisional_reconstruction") gazeDecayHits++;
      if (r.poi_id === "garbhagriha-sanctum" || r.poi_id === "south-balcony-crest") gazeIconographyHits++;
      if (layer === "load_bearing" || layer === "masonry_core") gazeStructureHits++;
    }
  }

  return {
    eventCount: rows.length,
    gazeSamples: rows.filter(r=>r.event_type==="gaze").length,
    pathSamples: rows.filter(r=>r.event_type==="movement_path").length,
    whyRequests: rows.filter(r=>r.event_type==="why_this").length,
    totalDwellSec: Number(totalDwellSec.toFixed(1)),
    poiDwellSec,
    visitedPois: Array.from(visitedSet),
    maxDepthAccessed,
    depth3PlusCount,
    xrayCount,
    lod0InspectCount,
    whatIfCount,
    pathDeviationCount,
    gazeCarvingHits,
    gazeDecayHits,
    gazeIconographyHits,
    gazeStructureHits,
  };
}

// CDN Edge Telemetry Stats & NVIDIA RTX 3050 GPU Job Mutex
let activeGpuJob = null;
const BLENDER_EXE = "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe";
const OPTIX_SCRIPT = path.join(APP_ROOT, "scripts/optix_gpu_renderer.py");
const GPU_RENDERS_DIR = path.join(PUBLIC_DIR, "assets/gpu-renders");

function queryNvidiaRtx3050() {
  return new Promise((resolve) => {
    execFile(
      "nvidia-smi",
      [
        "--query-gpu=name,driver_version,temperature.gpu,utilization.gpu,utilization.memory,memory.used,memory.total,power.draw",
        "--format=csv,noheader,nounits",
      ],
      { timeout: 3000 },
      (err, stdout) => {
        if (err || !stdout) {
          resolve({ available: false, error: err?.message || "nvidia-smi unavailable" });
          return;
        }
        const parts = stdout.trim().split(",").map((s) => s.trim());
        const existingPlates = fs.existsSync(GPU_RENDERS_DIR)
          ? fs.readdirSync(GPU_RENDERS_DIR).filter((f) => f.endsWith(".png")).map((f) => `/assets/gpu-renders/${f}`)
          : [];
        resolve({
          available: true,
          name: parts[0] || "NVIDIA GeForce RTX 3050",
          driver: parts[1] || "",
          tempC: Number(parts[2] || 0),
          gpuUtilPct: Number(parts[3] || 0),
          memUtilPct: Number(parts[4] || 0),
          vramUsedMiB: Number(parts[5] || 0),
          vramTotalMiB: Number(parts[6] || 4096),
          powerW: Number(parts[7] || 0),
          optixBackendReady: fs.existsSync(BLENDER_EXE),
          activeJob: activeGpuJob,
          renderedPlates: existingPlates,
        });
      }
    );
  });
}

const cdnStats = {
  requests: 0,
  cacheRevalidations304: 0,
  bytesStreamed: 0,
  lod2BatchesServed: 0,
  lod0PacksServed: 0,
  pointCloudsServed: 0,
  startedAt: new Date().toISOString(),
};

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".glb": "model/gltf-binary",
  ".usdz": "model/vnd.usdz+zip",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".csv": "text/csv; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".gif": "image/gif",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".mp4": "video/mp4",
  ".bin": "application/octet-stream",
  ".gz": "application/octet-stream",
};

function sendJson(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  });
  res.end(body);
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let total = 0;
    req.on("data", (c) => {
      total += c.length;
      if (total > 8 * 1024 * 1024) {
        reject(new Error("Payload too large"));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on("end", () => {
      try {
        const raw = Buffer.concat(chunks).toString("utf8");
        resolve(raw ? JSON.parse(raw) : {});
      } catch (e) {
        reject(e);
      }
    });
    req.on("error", reject);
  });
}

function serveFileWithCdnAndRange(req, res, absPath, { immutable = false, category = "static" } = {}) {
  if (!fs.existsSync(absPath) || !fs.statSync(absPath).isFile()) {
    sendJson(res, 404, { error: "Asset not found" });
    return;
  }
  const stat = fs.statSync(absPath);
  const etag = `W/"${stat.size.toString(16)}-${Math.trunc(stat.mtimeMs).toString(16)}"`;
  cdnStats.requests++;

  if (req.headers["if-none-match"] === etag) {
    cdnStats.cacheRevalidations304++;
    res.writeHead(304, {
      ETag: etag,
      "X-CDN-Pop": "maladevi-local-edge-01",
      "X-CDN-Cache": "HIT-304",
    });
    res.end();
    return;
  }

  const ext = path.extname(absPath).toLowerCase();
  const contentType = MIME_TYPES[ext] || "application/octet-stream";
  const headers = {
    "Content-Type": contentType,
    ETag: etag,
    "Accept-Ranges": "bytes",
    "Access-Control-Allow-Origin": "*",
    "X-CDN-Pop": "maladevi-local-edge-01",
    "X-CDN-Cache": immutable ? "IMMUTABLE-EDGE" : "MISS-STREAM",
    "Cache-Control": immutable ? "public, max-age=31536000, immutable" : "public, max-age=300",
  };

  if (category === "lod2") cdnStats.lod2BatchesServed++;
  if (category === "lod0") cdnStats.lod0PacksServed++;
  if (category === "pointcloud") cdnStats.pointCloudsServed++;

  const isHead = req.method === "HEAD";
  const range = req.headers.range;
  if (range && (ext === ".mp4" || ext === ".bin")) {
    const m = /^bytes=(\d*)-(\d*)$/.exec(String(range).trim());
    if (m && (m[1] !== "" || m[2] !== "")) {
      let start;
      let end;
      if (m[1] === "") {
        const suffix = parseInt(m[2], 10);
        start = Math.max(0, stat.size - suffix);
        end = stat.size - 1;
      } else {
        start = parseInt(m[1], 10);
        end = m[2] !== ""
          ? Math.min(stat.size - 1, parseInt(m[2], 10))
          : ext === ".mp4"
          ? Math.min(stat.size - 1, start + 4 * 1024 * 1024 - 1)
          : stat.size - 1;
      }
      if (Number.isFinite(start) && Number.isFinite(end) && start >= 0 && start <= end && start < stat.size) {
        const chunkLen = end - start + 1;
        if (!isHead) cdnStats.bytesStreamed += chunkLen;
        res.writeHead(206, {
          ...headers,
          "Content-Range": `bytes ${start}-${end}/${stat.size}`,
          "Content-Length": chunkLen,
        });
        if (isHead) {
          res.end();
        } else {
          fs.createReadStream(absPath, { start, end }).pipe(res);
        }
        return;
      }
      res.writeHead(416, {
        ...headers,
        "Content-Range": `bytes */${stat.size}`,
      });
      res.end();
      return;
    }
  }

  if (!isHead) cdnStats.bytesStreamed += stat.size;
  res.writeHead(200, {
    ...headers,
    "Content-Length": stat.size,
  });
  if (isHead) {
    res.end();
  } else {
    fs.createReadStream(absPath).pipe(res);
  }
}

async function performConnectedSearch(query) {
  const q = String(query || "").trim();
  if (!q) return { query: "", local_corpus: [], photo_matches: [], external_web: [] };
  const terms = q.toLowerCase().split(/\s+/).filter((t) => t.length >= 2);

  // 1. Search local Maladevi Encyclopaedia OCR, Reconstruction Evidence CSV & KG POIs
  const localCorpus = [];
  for (const p of POIS) {
    const hay = `${p.title_en} ${p.title_hi} ${p.depth.d1_en} ${p.depth.d2_en} ${p.depth.d3_en} ${p.depth.d4_en}`.toLowerCase();
    const hits = terms.filter((t) => hay.includes(t)).length;
    if (hits > 0) {
      localCorpus.push({
        source_type: "v57_POI_Dossier",
        title: p.title_en,
        snippet: p.depth.d3_en,
        citation: `v57 Collections: ${p.v57_collections.join(", ")}`,
        poi_id: p.id,
        score: hits * 3,
      });
    }
  }
  for (const ev of evidenceRecords) {
    const hay = `${ev.component} ${ev.reference} ${ev.model_status} ${ev.unresolved}`.toLowerCase();
    const hits = terms.filter((t) => hay.includes(t)).length;
    if (hits > 0) {
      localCorpus.push({
        source_type: "Reconstruction_Evidence_Audit",
        title: `${ev.component} (Viewer p. ${ev.viewer_page})`,
        snippet: `Status: ${ev.model_status} · Remaining Uncertainty: ${ev.unresolved}`,
        citation: `Encyclopaedia of Jaina Studies Vol. 1 · Ref: ${ev.reference}`,
        url: `https://jainqq.org/explore/006774/${ev.viewer_page.replace(/\D+.*/, "") || "117"}`,
        score: hits * 2.5,
      });
    }
  }
  for (const pg of encyclopaediaPages) {
    const low = pg.text.toLowerCase();
    const hits = terms.filter((t) => low.includes(t)).length;
    if (hits > 0) {
      const firstTerm = terms.find((t) => low.includes(t)) || terms[0];
      const pos = Math.max(0, low.indexOf(firstTerm) - 110);
      localCorpus.push({
        source_type: "Encyclopaedia_Vol1_Primary",
        title: `Encyclopaedia of Jaina Studies Vol. 1 — Viewer Page #${pg.page}`,
        snippet: "…" + pg.text.slice(pos, pos + 320) + "…",
        citation: "Prof. Harihar Singh & Prof. M.N.P. Tiwari (Parshwanath Vidyapeeth, 2010)",
        url: pg.url,
        score: hits * 2,
      });
    }
  }
  localCorpus.sort((a, b) => b.score - a.score);

  // 2. Search 200 attributed CC BY-SA 4.0 site photos
  const photoMatches = [];
  for (const img of imageCatalogue) {
    const hay = `${img.id} ${img.title} ${img.creator} ${img.description}`.toLowerCase();
    if (terms.some((t) => hay.includes(t))) {
      photoMatches.push({
        id: img.id,
        title: img.title,
        creator: img.creator,
        license: img.license,
        url: `/media/photo/${img.id}`,
        thumb: `/media/photo/${img.id}?thumb=1`,
        source_page: img.source_page,
      });
      if (photoMatches.length >= 8) break;
    }
  }

  // 3. Keyless Live Connected Web & Scholarly Search (Wikipedia + Crossref with 3.2s timeout)
  const externalWeb = [];
  try {
    const wikiUrl = `https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=${encodeURIComponent(
      q
    )}&utf8=1&format=json&srlimit=4`;
    const crossrefUrl = `https://api.crossref.org/works?query=${encodeURIComponent(
      q
    )}&rows=3&select=DOI,title,author,published-print,URL`;

    const [wikiRes, crRes] = await Promise.allSettled([
      fetch(wikiUrl, { signal: AbortSignal.timeout(3200), headers: { "User-Agent": "MaladeviResearchXR/1.0" } }).then((r) => r.json()),
      fetch(crossrefUrl, { signal: AbortSignal.timeout(3200), headers: { "User-Agent": "MaladeviResearchXR/1.0" } }).then((r) => r.json()),
    ]);

    if (wikiRes.status === "fulfilled" && wikiRes.value?.query?.search) {
      for (const item of wikiRes.value.query.search) {
        externalWeb.push({
          provider: "Wikipedia Live",
          title: item.title,
          snippet: String(item.snippet || "").replace(/<[^>]+>/g, ""),
          url: `https://en.wikipedia.org/wiki/${encodeURIComponent(item.title.replace(/ /g, "_"))}`,
        });
      }
    }
    if (crRes.status === "fulfilled" && crRes.value?.message?.items) {
      for (const work of crRes.value.message.items) {
        const title = Array.isArray(work.title) ? work.title[0] : work.title;
        if (!title) continue;
        const authors = (work.author || []).slice(0, 2).map((a) => `${a.given || ""} ${a.family || ""}`.trim()).join(", ");
        const year = work["published-print"]?.["date-parts"]?.[0]?.[0] || "";
        externalWeb.push({
          provider: "Crossref Scholarly Index",
          title,
          snippet: [authors, year ? `(${year})` : "", work.DOI ? `DOI: ${work.DOI}` : ""].filter(Boolean).join(" · "),
          url: work.URL || (work.DOI ? `https://doi.org/${work.DOI}` : ""),
        });
      }
    }
  } catch {
    // Graceful offline resilience: local corpus still returns complete results
  }

  return {
    query: q,
    local_corpus: localCorpus.slice(0, 10),
    photo_matches: photoMatches,
    external_web: externalWeb,
  };
}

function safeJoin(base, targetRel) {
  const resolved = path.resolve(base, "." + path.posix.normalize("/" + targetRel));
  if (!resolved.startsWith(path.resolve(base))) return null;
  return resolved;
}

const server = http.createServer(async (req, res) => {
  try {
    if (req.headers.origin && new URL(req.headers.origin).host !== req.headers.host && req.url.startsWith("/api/"))
      return sendJson(res,403,{ok:false});
    if (req.method === "OPTIONS") {
      res.writeHead(204, {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
      });
      res.end();
      return;
    }

    const urlObj = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);
    const pathname = decodeURIComponent(urlObj.pathname);

    const secret=process.env.MALADEVI_ADMIN_KEY;
    const admin=Boolean(secret && secret.length>=16 && crypto.timingSafeEqual(
      crypto.createHash("sha256").update(String(req.headers.authorization||"")).digest(),
      crypto.createHash("sha256").update("Bearer "+secret).digest()));
    if(pathname==="/api/admin" || pathname.startsWith("/api/gpu/") || pathname==="/api/cdn-stats"){
      if(!admin)return sendJson(res,403,{ok:false});
      if(pathname==="/api/admin")return sendJson(res,200,{ok:true});
    }
    // --- API ROUTES ---
    if (pathname === "/api/bootstrap" && req.method === "GET") {
      const userId = urlObj.searchParams.get("userId") || "local-researcher";
      const consent = getConsent(userId);
      const profile = getOrCreateProfile(userId);
      const videos = Object.fromEntries(
        Object.entries(VIDEO_MAP).map(([id, v]) => [
          id,
          { id, url: `/media/video/${id}.mp4`, title_en: v.title_en, title_hi: v.title_hi, disclaimer: v.disclaimer },
        ])
      );
      const photos = {};
      for (const p of POIS) {
        for (const imgId of p.photos) {
          const meta = imageMetaById.get(imgId) || { id: imgId, creator: "Wikimedia Contributor", license: "CC BY-SA 4.0" };
          photos[imgId] = {
            id: imgId,
            title: meta.title || imgId,
            creator: meta.creator || "Contributor",
            license: meta.license || "CC BY-SA 4.0",
            capture_date: meta.capture_date || "",
            source_page: meta.source_page || "",
            url: `/media/photo/${imgId}`,
            thumb: `/media/photo/${imgId}?thumb=1`,
          };
        }
      }
      sendJson(res, 200, {
        admin_enabled:Boolean(secret && secret.length>=16),
        privacy_policy: PRIVACY_POLICY,
        consent,
        profile,
        features_schema: FEATURE_DEFINITIONS,
        historical_epochs: HISTORICAL_EPOCHS,
        pois: POIS,
        knowledge_graph: { nodes: KG_NODES, edges: KG_EDGES },
        baseline_tours: BASELINE_TOURS,
        videos,
        photos,
        evidence_table: evidenceRecords,
        peers_online: wsPeers.size,
      });
      return;
    }

    if (pathname === "/api/consent" && req.method === "POST") {
      const body = await readJsonBody(req);
      const userId = String(body.userId || "local-researcher");
      const consented = body.consented === true ? 1 : 0;
      if (consented && body.policyVersion !== PRIVACY_POLICY.version)
        return sendJson(res,409,{ok:false,reason:"policy_changed"});
      const previous = getConsent(userId);
      if (consented && previous.consented) return sendJson(res,200,{ok:true,consent:previous});
      const now = new Date().toISOString();
      db.prepare(
        `INSERT INTO consent_records (user_id, consented, policy_version, retention_days, updated_at)
         VALUES (?, ?, ?, 90, ?)
         ON CONFLICT(user_id) DO UPDATE SET consented = excluded.consented, policy_version = excluded.policy_version, updated_at = excluded.updated_at`
      ).run(userId, consented, PRIVACY_POLICY.version, now);

      if (!consented) purgeResearch(userId);
      sendJson(res, 200, { ok: true, consent: getConsent(userId) });
      return;
    }

    if (pathname.startsWith("/api/profile/") && req.method === "DELETE") {
      const userId = pathname.slice("/api/profile/".length);
      purgeResearch(userId);
      db.prepare("DELETE FROM consent_records WHERE user_id=?").run(userId);
      sendJson(res, 200, { ok: true, purged: true });
      return;
    }

    if (pathname === "/api/profile" && req.method === "POST") {
      const body = await readJsonBody(req);
      const userId = String(body.userId || "local-researcher");
      if (!getConsent(userId).consented) return sendJson(res,200,{ok:true,recorded:false});
      const current = getOrCreateProfile(userId);
      const lang = body.language === "hi" ? "hi" : body.language === "en" ? "en" : current.language;
      const method = body.xai_method === "LIME" ? "LIME" : body.xai_method === "SHAP" ? "SHAP" : current.xai_method;
      const personaOverride = body.persona_override !== undefined ? body.persona_override : current.persona_override;
      const displayName = body.display_name ? String(body.display_name).slice(0, 32) : current.display_name;
      db.prepare(
        "UPDATE user_profiles SET display_name = ?, language = ?, xai_method = ?, persona_override = ?, updated_at = ? WHERE user_id = ?"
      ).run(displayName, lang, method, personaOverride, new Date().toISOString(), userId);
      sendJson(res, 200, { ok: true, profile: getOrCreateProfile(userId) });
      return;
    }

    if (pathname === "/api/telemetry" && req.method === "POST") {
      const body = await readJsonBody(req);
      const userId = String(body.userId || "local-researcher");
      const consent = getConsent(userId);
      if (!consent.consented) {
        // Strictly honor Opt-Out: drop behavioral telemetry when unconsented!
        sendJson(res, 200, { ok: true, recorded: false, reason: "opt_out_active" });
        return;
      }
      const events = Array.isArray(body.events) ? body.events : [body];
      const stmt = db.prepare(
        "INSERT INTO telemetry_events (user_id, session_id, event_type, poi_id, v57_object, numeric_value, meta_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
      );
      const now = new Date().toISOString();
      for (const ev of events.slice(0, 40)) {
        stmt.run(
          userId,
          String(ev.sessionId || "s1"),
          String(ev.eventType || "interaction"),
          ev.poiId ? String(ev.poiId) : null,
          ev.v57Object ? String(ev.v57Object) : null,
          Number(ev.value || 0),
          ev.meta ? JSON.stringify(ev.meta) : null,
          now
        );
      }
      sendJson(res, 200, { ok: true, recorded: events.length });
      return;
    }

    if (pathname.startsWith("/api/kpis/") && req.method === "GET") {
      const userId = pathname.slice("/api/kpis/".length);
      const consent = getConsent(userId);
      const profile = getOrCreateProfile(userId);
      const summary = consent.consented ? summarizeUserTelemetry(userId) : {
        eventCount: 0,
        totalDwellSec: 0,
        poiDwellSec: {},
        visitedPois: [],
        maxDepthAccessed: 1,
        depth3PlusCount: 0,
        xrayCount: 0,
        lod0InspectCount: 0,
        whatIfCount: 0,
        pathDeviationCount: 0,
      };
      const feedbackCount = db.prepare("SELECT COUNT(*) AS cnt FROM xai_feedback WHERE user_id = ?").get(userId)?.cnt || 0;
      sendJson(res, 200, {
        consent,
        profile,
        kpis: summary,
        feedback_count: feedbackCount,
        cdn: cdnStats,
      });
      return;
    }

    if (pathname === "/api/recommend" && req.method === "POST") {
      const body = await readJsonBody(req);
      const userId = String(body.userId || "local-researcher");
      const consent = getConsent(userId);
      const profile = getOrCreateProfile(userId);
      const lang = body.lang || profile.language || "en";
      const method = body.method || profile.xai_method || "SHAP";
      const currentPoiId = body.currentPoiId || null;

      if (!consent.consented) {
        // Opt-Out Baseline Mode: return non-personalized Baseline Guided Tour order
        sendJson(res, 200, {
          personalized: false,
          opt_out_mode: true,
          baseline_tours: BASELINE_TOURS,
          narrative_depth: {
            narrative_depth_score: 0.5,
            persona_id: profile.persona_override || "casual_visitor",
            label_en: "Baseline Guided Mode (Tracking Opted Out)",
            label_hi: "मानक मार्गदर्शित मोड (ट्रैकिंग बंद)",
            recommended_tier: 2,
          },
          recommendations: BASELINE_TOURS[0].stops.map((pid, idx) => {
            const p = POIS.find((x) => x.id === pid);
            return {
              poi_id: pid,
              title_en: p.title_en,
              title_hi: p.title_hi,
              score: Number((1 - idx * 0.08).toFixed(2)),
              visited: false,
              is_current: pid === currentPoiId,
              hero_pack_id: p.hero_pack_id || null,
              has_what_if: Boolean(p.what_if),
              xai: {
                method: "BASELINE_TOUR",
                active_explanation:
                  lang === "hi"
                    ? "व्यवहार ट्रैकिंग बंद होने के कारण यह मानक रैखिक स्थापत्य क्रम दिखाया जा रहा है।"
                    : "Behavioral tracking is opted out; showing the curated Baseline Sacred-Axis Tour sequence.",
                features: [],
                what_if_suggestion: null,
              },
            };
          }),
          what_if_scenarios: [],
        });
        return;
      }

      const summary = summarizeUserTelemetry(userId);
      const bundle = generateRecommendations({
        telemetrySummary: summary,
        feedbackModifiers: profile.feedback_modifiers,
        method,
        lang,
        currentPoiId,
      });
      db.prepare("INSERT OR REPLACE INTO derived_scores VALUES(?,?,?,?)").run(userId,bundle.narrative_depth.narrative_depth_score,JSON.stringify(bundle.user_features),new Date().toISOString());
      sendJson(res, 200, { ...bundle, kpis: summary });
      return;
    }

    if (pathname === "/api/xai/explain" && req.method === "GET") {
      const userId = urlObj.searchParams.get("userId") || "local-researcher";
      if (!getConsent(userId).consented) return sendJson(res,403,{ok:false,reason:"private"});
      const poiId = urlObj.searchParams.get("poiId") || POIS[0].id;
      const lang = urlObj.searchParams.get("lang") || "en";
      const poi = POIS.find((p) => p.id === poiId) || POIS[0];
      const profile = getOrCreateProfile(userId);
      const summary = summarizeUserTelemetry(userId);
      const xVec = extractUserFeatures(summary, profile.feedback_modifiers);
      xVec[7] = computeKgProximity(summary.visitedPois, poi.id);

      // Compute BOTH SHAP and LIME side-by-side for full research transparency!
      const shapRes = computeExactShap(xVec, poi);
      const limeRes = computeLime(xVec, poi);
      const shapNlg = generateExplanationNLG({ poi, xaiResult: shapRes, userFeatures: xVec, telemetrySummary: summary, lang });
      const limeNlg = generateExplanationNLG({ poi, xaiResult: limeRes, userFeatures: xVec, telemetrySummary: summary, lang });

      sendJson(res, 200, {
        poi_id: poi.id,
        title_en: poi.title_en,
        title_hi: poi.title_hi,
        preferred_method: profile.xai_method,
        shap: shapNlg,
        lime: limeNlg,
      });
      return;
    }

    if (pathname === "/api/xai/feedback" && req.method === "POST") {
      const body = await readJsonBody(req);
      const userId = String(body.userId || "local-researcher");
      if (!getConsent(userId).consented) return sendJson(res,200,{ok:false,recorded:false,reason:"private"});
      const poiId = String(body.poiId || POIS[0].id);
      const method = body.method === "LIME" ? "LIME" : "SHAP";
      const helpful = body.helpful ? 1 : 0;
      const topFeatures = Array.isArray(body.topFeatures) ? body.topFeatures.filter(k=>FEATURE_DEFINITIONS.some(f=>f.key===k)).slice(0,2) : [];

      db.prepare(
        "INSERT INTO xai_feedback (user_id, poi_id, method, helpful, top_features_json, note, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)"
      ).run(userId, poiId, method, helpful, JSON.stringify(topFeatures), body.note ? String(body.note) : null, new Date().toISOString());

      // Online model refinement: nudge feature modifiers gently (+0.035 if helpful, -0.045 if not helpful)
      const profile = getOrCreateProfile(userId);
      const mods = { ...profile.feedback_modifiers };
      const delta = helpful ? 0.035 : -0.045;
      for (const fKey of topFeatures.slice(0, 2)) {
        mods[fKey] = Math.max(-0.25, Math.min(0.25, Number(mods[fKey] || 0) + delta));
      }
      db.prepare("UPDATE user_profiles SET feedback_modifiers_json = ?, updated_at = ? WHERE user_id = ?").run(
        JSON.stringify(mods),
        new Date().toISOString(),
        userId
      );

      sendJson(res, 200, {
        ok: true,
        helpful: Boolean(helpful),
        updated_modifiers: mods,
        message_en: helpful
          ? "Thank you! Explanation rated Helpful — top contributing KG features reinforced."
          : "Feedback recorded — down-weighting noisy feature attributions and recalibrating recommendations.",
        message_hi: helpful
          ? "धन्यवाद! व्याख्या उपयोगी चिह्नित हुई — संबंधित नॉलेज-ग्राफ विशेषताओं को सुदृढ़ किया गया।"
          : "प्रतिक्रिया दर्ज — अनुपयुक्त विशेषता भार को घटाकर सुझावों को पुनः संतुलित किया गया।",
      });
      return;
    }

    if (pathname === "/api/nlg/curator" && req.method === "POST") {
      const body = await readJsonBody(req);
      const userId = String(body.userId || "local-researcher");
      const profile = getOrCreateProfile(userId);
      const consent = getConsent(userId);
      const summary = consent.consented ? summarizeUserTelemetry(userId) : {};
      const result = generateRealtimeCuratorScript({
        poiId: body.poiId,
        personaOverride: body.personaOverride || profile.persona_override || null,
        telemetrySummary: summary,
        feedbackModifiers: profile.feedback_modifiers,
        lang: body.lang || profile.language || "en",
      });
      sendJson(res, 200, result);
      return;
    }

    if (pathname === "/api/search" && req.method === "GET") {
      const q = urlObj.searchParams.get("q") || "";
      const results = await performConnectedSearch(q);
      sendJson(res, 200, results);
      return;
    }

    if (pathname === "/api/scans" && req.method === "GET") {
      const rows = db.prepare("SELECT * FROM uploaded_scans ORDER BY id DESC LIMIT 25").all();
      sendJson(res, 200, { scans: rows });
      return;
    }

    if (pathname === "/api/scans/register" && req.method === "POST") {
      const body = await readJsonBody(req);
      const now = new Date().toISOString();
      db.prepare(
        "INSERT INTO uploaded_scans (filename, scan_type, point_or_tri_count, resolution_mm, notes, created_at) VALUES (?, ?, ?, ?, ?, ?)"
      ).run(
        String(body.filename || "scan.ply"),
        String(body.scanType || "Laser Point Cloud"),
        Number(body.count || 0),
        body.resolutionMm ? Number(body.resolutionMm) : null,
        String(body.notes || "Local browser-aligned research scan"),
        now
      );
      const rows = db.prepare("SELECT * FROM uploaded_scans ORDER BY id DESC LIMIT 25").all();
      sendJson(res, 200, { ok: true, scans: rows });
      return;
    }

    if (pathname === "/api/cdn-stats" && req.method === "GET") {
      sendJson(res, 200, { ...cdnStats, peers_online: wsPeers.size });
      return;
    }

    if (pathname === "/api/gpu/status" && req.method === "GET") {
      const gpu = await queryNvidiaRtx3050();
      sendJson(res, 200, gpu);
      return;
    }

    if (pathname === "/api/gpu/optix-render" && req.method === "POST") {
      const body = await readJsonBody(req);
      const preset = String(body.preset || "east-entrance-south-v57").replace(/[^a-z0-9-]/gi, "");
      const isRemoteVisitor = Boolean(req.headers["cf-connecting-ip"] || req.headers["x-forwarded-for"]);
      if (isRemoteVisitor && process.env.ALLOW_REMOTE_GPU !== "1") {
        // Serve cached RTX 3050 OptiX plate instantly to public internet visitors to protect host GPU from spam
        const poiMatch = POIS.find((p) => p.id === preset);
        const fallbackImg = poiMatch?.diagram || `/assets/gpu-renders/rtx-target1-east-front.png`;
        sendJson(res, 200, { ok: true, preset, imageUrl: fallbackImg, meta: { render_seconds: "cached (OptiX)" } });
        return;
      }
      const samples = Math.max(12, Math.min(64, Number(body.samples || 24)));
      if (activeGpuJob) {
        sendJson(res, 409, { error: "Another RTX 3050 OptiX render job is currently running", activeJob: activeGpuJob });
        return;
      }
      activeGpuJob = { preset, samples, startedAt: new Date().toISOString() };
      execFile(
        BLENDER_EXE,
        ["--background", "--factory-startup", "--python-exit-code", "1", "--python", OPTIX_SCRIPT, "--", preset, String(samples)],
        { timeout: 180000 },
        async (err, stdout, stderr) => {
          activeGpuJob = null;
          if (err) {
            sendJson(res, 500, { ok: false, error: err.message, stderr: String(stderr || "").slice(-400) });
            return;
          }
          const gpu = await queryNvidiaRtx3050();
          let meta = {};
          try {
            meta = JSON.parse(fs.readFileSync(path.join(GPU_RENDERS_DIR, `${preset}.json`), "utf8"));
          } catch {}
          sendJson(res, 200, { ok: true, preset, imageUrl: `/assets/gpu-renders/${preset}.png?t=${Date.now()}`, meta, gpu });
        }
      );
      return;
    }

    // --- CDN & READ-ONLY WORKSPACE MEDIA ROUTES ---
    if (pathname.startsWith("/cdn/quest/")) {
      const rel = pathname.slice("/cdn/quest/".length);
      const target = safeJoin(QUEST_ASSETS_DIR, rel);
      if (!target) return sendJson(res, 403, { error: "Forbidden" });
      return serveFileWithCdnAndRange(req, res, target, {
        immutable: rel.startsWith("batches/") || rel.startsWith("textures/"),
        category: rel.startsWith("batches/") ? "lod2" : "static",
      });
    }

    if (pathname.startsWith("/vendor/three/")) {
      const rel = pathname.slice("/vendor/three/".length);
      const target = safeJoin(THREE_NODE_MODULES, rel);
      if (!target) return sendJson(res, 403, { error: "Forbidden" });
      return serveFileWithCdnAndRange(req, res, target, { immutable: true });
    }

    if (pathname.startsWith("/media/photo/")) {
      const imgId = pathname.slice("/media/photo/".length).toUpperCase();
      const wantThumb = urlObj.searchParams.get("thumb") === "1";
      const thumbFile = path.join(THUMB_DIR, `${imgId}.jpg`);
      const fullFile = fullResMap.get(imgId);
      const chosen = wantThumb && fs.existsSync(thumbFile) ? thumbFile : fullFile || thumbFile;
      if (!chosen) return sendJson(res, 404, { error: "Photo not found" });
      return serveFileWithCdnAndRange(req, res, chosen, { immutable: true });
    }

    if (pathname.startsWith("/media/render/")) {
      const rel = pathname.slice("/media/render/".length);
      const target = safeJoin(RENDERS_DIR, rel);
      if (!target) return sendJson(res, 403, { error: "Forbidden" });
      return serveFileWithCdnAndRange(req, res, target, { immutable: true });
    }

    if (pathname.startsWith("/media/video/")) {
      const key = pathname.slice("/media/video/".length).replace(/\.mp4$/i, "");
      const v = VIDEO_MAP[key];
      if (!v) return sendJson(res, 404, { error: "Video not found" });
      return serveFileWithCdnAndRange(req, res, v.file, { immutable: true });
    }

    // Static public directory (including /assets/lod0/* and /assets/pointclouds/*)
    const cleanRel = pathname === "/" ? "index.html" : pathname.slice(1);
    const pubFile = safeJoin(PUBLIC_DIR, cleanRel);
    if (pubFile && fs.existsSync(pubFile) && fs.statSync(pubFile).isFile()) {
      const isLod0 = cleanRel.startsWith("assets/lod0/") ||
        /^assets\/detail-transport\/detail-v11e-\d{2}\.bin$/.test(cleanRel);
      const isPc = cleanRel.startsWith("assets/pointclouds/");
      const isVideo = cleanRel.startsWith("assets/videos/");
      return serveFileWithCdnAndRange(req, res, pubFile, {
        immutable: isLod0 || isPc || isVideo,
        category: isLod0 ? "lod0" : isPc ? "pointcloud" : "static",
      });
    }

    sendJson(res, 404, { error: `Not found: ${pathname}` });
  } catch (err) {
    console.error("Server error:", err);
    sendJson(res, 500, { error: err.message || "Internal server error" });
  }
});

// --- NATIVE RFC-6455 MULTI-USER SYNC WEBSOCKET SERVER (/ws) ---
const wsPeers = new Map(); // peerId -> { socket, id, name, room, mode, position, rotation, poiId, color }
const sharedAnnotations = [];

function encodeWsTextFrame(text) {
  const payload = Buffer.from(text, "utf8");
  const len = payload.length;
  let header;
  if (len < 126) {
    header = Buffer.from([0x81, len]);
  } else if (len < 65536) {
    header = Buffer.alloc(4);
    header[0] = 0x81;
    header[1] = 126;
    header.writeUInt16BE(len, 2);
  } else {
    header = Buffer.alloc(10);
    header[0] = 0x81;
    header[1] = 127;
    header.writeBigUInt64BE(BigInt(len), 2);
  }
  return Buffer.concat([header, payload]);
}

function broadcastRoom(room, obj, excludeId = null) {
  const frame = encodeWsTextFrame(JSON.stringify(obj));
  for (const [pid, peer] of wsPeers.entries()) {
    if (pid === excludeId || peer.room !== room) continue;
    try {
      peer.socket.write(frame);
    } catch {}
  }
}

function getRoomRoster(room) {
  return Array.from(wsPeers.values())
    .filter((p) => p.room === room)
    .map(({ id, name, mode, position, rotation, poiId, color }) => ({
      id,
      name,
      mode,
      position,
      rotation,
      poiId,
      color,
    }));
}

server.on("upgrade", (req, socket) => {
  const urlObj = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);
  if (urlObj.pathname !== "/ws") {
    socket.destroy();
    return;
  }
  const key = req.headers["sec-websocket-key"];
  if (!key) {
    socket.destroy();
    return;
  }
  const accept = crypto
    .createHash("sha1")
    .update(key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11")
    .digest("base64");

  socket.write(
    [
      "HTTP/1.1 101 Switching Protocols",
      "Upgrade: websocket",
      "Connection: Upgrade",
      `Sec-WebSocket-Accept: ${accept}`,
      "\r\n",
    ].join("\r\n")
  );

  const peerId = "peer-" + crypto.randomBytes(4).toString("hex");
  const palette = ["#f59e0b", "#38bdf8", "#34d399", "#f472b6", "#a78bfa", "#fb7185"];
  const peer = {
    socket,
    id: peerId,
    name: urlObj.searchParams.get("name") || `Scholar-${peerId.slice(-3)}`,
    room: urlObj.searchParams.get("room") || "maladevi-main",
    mode: "desktop",
    position: [17.2, 1.78, 2.2],
    rotation: [0, -1.57, 0],
    poiId: "east-entrance-south-v57",
    color: palette[wsPeers.size % palette.length],
  };
  wsPeers.set(peerId, peer);

  // Send welcome + current roster & shared annotations
  socket.write(
    encodeWsTextFrame(
      JSON.stringify({
        type: "welcome",
        selfId: peerId,
        color: peer.color,
        room: peer.room,
        roster: getRoomRoster(peer.room),
        annotations: sharedAnnotations.filter(n=>n.room===peer.room).slice(-30),
      })
    )
  );
  broadcastRoom(peer.room, { type: "roster", roster: getRoomRoster(peer.room) }, peerId);

  let rxBuf = Buffer.alloc(0);
  socket.on("data", (chunk) => {
    rxBuf = Buffer.concat([rxBuf, chunk]);
    while (rxBuf.length >= 2) {
      const first = rxBuf[0];
      const opcode = first & 0x0f;
      const second = rxBuf[1];
      const masked = (second & 0x80) !== 0;
      let payloadLen = second & 0x7f;
      let offset = 2;

      if (payloadLen === 126) {
        if (rxBuf.length < 4) return;
        payloadLen = rxBuf.readUInt16BE(2);
        offset = 4;
      } else if (payloadLen === 127) {
        if (rxBuf.length < 10) return;
        payloadLen = Number(rxBuf.readBigUInt64BE(2));
        offset = 10;
      }
      const maskLen = masked ? 4 : 0;
      if (rxBuf.length < offset + maskLen + payloadLen) return;

      const payload = Buffer.from(rxBuf.subarray(offset + maskLen, offset + maskLen + payloadLen));
      if (masked) {
        const mask = rxBuf.subarray(offset, offset + 4);
        for (let i = 0; i < payload.length; i++) payload[i] ^= mask[i & 3];
      }
      rxBuf = rxBuf.subarray(offset + maskLen + payloadLen);

      if (opcode === 0x8) {
        socket.end();
        return;
      }
      if (opcode === 0x9) {
        // Ping -> Pong
        socket.write(Buffer.from([0x8a, 0x00]));
        continue;
      }
      if (opcode === 0x1) {
        try {
          const msg = JSON.parse(payload.toString("utf8"));
          if (msg.type === "pose") {
            if (Array.isArray(msg.position)) peer.position = msg.position.slice(0, 3);
            if (Array.isArray(msg.rotation)) peer.rotation = msg.rotation.slice(0, 3);
            if (msg.mode) peer.mode = String(msg.mode);
            if (msg.poiId) peer.poiId = String(msg.poiId);
            if (msg.name) peer.name = String(msg.name).slice(0, 28);
            broadcastRoom(
              peer.room,
              {
                type: "peer_pose",
                id: peer.id,
                name: peer.name,
                color: peer.color,
                mode: peer.mode,
                position: peer.position,
                rotation: peer.rotation,
                poiId: peer.poiId,
              },
              peer.id
            );
          } else if (msg.type === "sync_world") {
            broadcastRoom(
              peer.room,
              {
                type: "world_synced",
                from: peer.name,
                poiId: msg.poiId || null,
                t: Number.isFinite(msg.t) ? Math.max(0, Math.min(1,msg.t)) : null,
                epochId: msg.epochId || null,
                weather: msg.weather || null,
                solarHour: msg.solarHour ?? null,
              },
              peer.id
            );
          } else if (msg.type === "annotation" && Array.isArray(msg.position) && msg.text) {
            const note = {
              room: peer.room, id: "note-" + Date.now(),
              author: peer.name,
              color: peer.color,
              position: msg.position.slice(0, 3),
              text: String(msg.text).slice(0, 180),
              createdAt: new Date().toISOString(),
            };
            sharedAnnotations.push(note);
            if (sharedAnnotations.length>300) sharedAnnotations.shift();
            broadcastRoom(peer.room, { type: "annotation_added", annotation: note });
          }
        } catch {}
      }
    }
  });

  const cleanup = () => {
    if (wsPeers.delete(peerId)) {
      if (!getRoomRoster(peer.room).length) {
        for(let i=sharedAnnotations.length-1;i>=0;i--) if(sharedAnnotations[i].room===peer.room) sharedAnnotations.splice(i,1);
      }
      broadcastRoom(peer.room, { type: "roster", roster: getRoomRoster(peer.room) });
    }
  };
  socket.on("close", cleanup);
  socket.on("error", cleanup);
});

const PORT = Number(process.env.PORT || 8788);
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  server.listen(PORT, "127.0.0.1", () => {
    console.log(`MALADEVI_RESEARCH_XR_READY http://localhost:${PORT}`);
  });
}

export { server };
