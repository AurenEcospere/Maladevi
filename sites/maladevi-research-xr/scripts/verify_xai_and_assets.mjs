import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

import { POIS, KG_NODES, KG_EDGES, BASELINE_TOURS, HISTORICAL_EPOCHS } from "../server/knowledge_graph.mjs";
import {
  computeExactShap,
  computeLime,
  generateRecommendations,
  generateRealtimeCuratorScript,
} from "../server/xai_and_nlg.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, "..");
const REPO_ROOT = path.resolve(APP_ROOT, "../..");
const V57_BLEND = path.join(
  REPO_ROOT,
  "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
);
const EXPECTED_SHA256 = "3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083";

// 1. Verify canonical v57 .blend file is byte-identical
const hash = crypto.createHash("sha256");
const fd = fs.openSync(V57_BLEND, "r");
const buf = Buffer.alloc(8 * 1024 * 1024);
let bytesRead = 0;
while ((bytesRead = fs.readSync(fd, buf, 0, buf.length, null)) > 0) {
  hash.update(buf.subarray(0, bytesRead));
}
fs.closeSync(fd);
const actualSha = hash.digest("hex");
assert.equal(actualSha, EXPECTED_SHA256, "v57 canonical Blender file SHA256 MUST remain untouched!");

// 2. Verify exported v57 scene graph & binary LOD0 packs
const graph = JSON.parse(fs.readFileSync(path.join(APP_ROOT, "public/assets/v57-scene-graph.json"), "utf8"));
assert.equal(graph.visible_objects_count, 3814, "All 3,814 visible v57 objects must be indexed");
assert.equal(graph.lod0_instanced.length, 3, "Expected 3 lossless instanced packs");
assert.equal(graph.lod0_heroes.length, 8, "Expected 8 lossless hero packs");
assert.equal(graph.pointclouds.length, 3, "Expected 3 COLMAP point-cloud packs");

for (const h of graph.lod0_heroes) {
  const raw = zlib.gunzipSync(fs.readFileSync(path.join(APP_ROOT, "public/assets", h.file)));
  assert.equal(raw.subarray(0, 4).toString("ascii"), "MXRW");
  const nv = raw.readUInt32LE(4);
  const ni = raw.readUInt32LE(8);
  assert.equal(nv, h.vertices);
  assert.equal(ni / 3, h.triangles);
}

// 3. Verify Exact SHAP additivity & LIME local R^2 across all POIs
const testX = [0.78, 0.62, 0.84, 0.71, 0.90, 0.66, 0.55, 0.80];
for (const poi of POIS) {
  const shap = computeExactShap(testX, poi);
  assert.ok(shap.additivity_error < 1e-5, `SHAP additivity violated on ${poi.id}: ${shap.additivity_error}`);
  const lime = computeLime(testX, poi);
  assert.ok(lime.local_fidelity_r2 > 0.85, `LIME local fidelity too low on ${poi.id}: ${lime.local_fidelity_r2}`);
}

// 4. Verify Recommendations, Bilingual NLG (EN + HI), What-If & Adaptive Curator Narration
const recEn = generateRecommendations({
  telemetrySummary: {
    totalDwellSec: 145,
    poiDwellSec: { "porch-pillar-p4": 95, "south-balcony-crest": 50 },
    visitedPois: ["porch-pillar-p4"],
    maxDepthAccessed: 4,
    depth3PlusCount: 3,
    xrayCount: 2,
    lod0InspectCount: 2,
    whatIfCount: 1,
    pathDeviationCount: 2,
  },
  method: "SHAP",
  lang: "en",
});
assert.equal(recEn.recommendations.length, POIS.length);
assert.ok(recEn.what_if_scenarios.length >= 2, "Expected XAI What-If scenarios to trigger");

const recHi = generateRecommendations({
  telemetrySummary: { totalDwellSec: 80, poiDwellSec: { "porch-pillar-p4": 80 }, visitedPois: ["porch-pillar-p4"] },
  method: "LIME",
  lang: "hi",
});
assert.ok(recHi.recommendations[0].xai.active_explanation.includes("सुझाव"), "Expected Hindi NLG explanation");

const casual = generateRealtimeCuratorScript({ poiId: "porch-pillar-p4", personaOverride: "casual_visitor", lang: "en" });
const scholar = generateRealtimeCuratorScript({ poiId: "porch-pillar-p4", personaOverride: "architectural_scholar", lang: "en" });
assert.notEqual(casual.active_script, scholar.active_script, "Casual vs Scholar scripts must differ dynamically");

console.log(
  JSON.stringify(
    {
      v57_sha256_verified: actualSha,
      visible_v57_objects: graph.visible_objects_count,
      lod0_instanced_tris: graph.lod0_instanced.reduce((s, p) => s + p.total_represented_v57_triangles, 0),
      lod0_hero_tris: graph.lod0_heroes.reduce((s, p) => s + p.triangles, 0),
      colmap_points: graph.pointclouds.reduce((s, p) => s + p.points, 0),
      kg_nodes: KG_NODES.length,
      kg_edges: KG_EDGES.length,
      tours: BASELINE_TOURS.length,
      epochs: HISTORICAL_EPOCHS.length,
      shap_and_lime_verified: true,
      bilingual_en_hi_verified: true,
    },
    null,
    2
  )
);
