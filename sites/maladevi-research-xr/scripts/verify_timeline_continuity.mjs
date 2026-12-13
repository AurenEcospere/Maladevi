#!/usr/bin/env node
/**
 * Deterministic Timeline Continuity & Regression Verification Suite
 *
 * Verifies all 10 audited abrupt-transition root causes across:
 *  - sites/maladevi-research-xr/public/js/timeline_engine.js
 *  - sites/maladevi-research-xr/public/js/cinematic_director.js
 *  - sites/maladevi-research-xr/public/js/environment_shaders.js
 *  - sites/maladevi-research-xr/public/js/scene3d.js
 *  - sites/maladevi-research-xr/public/js/app.js
 *  - sites/maladevi-research-xr/public/assets/timeline-v2/environment/manifest.json
 *  - sites/maladevi-research-xr/public/assets/timeline-v2/architecture/manifest.json
 */
import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { registerHooks } from "node:module";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PUBLIC_DIR = path.resolve(__dirname, "..", "public");

// Register a minimal pure-JS hook for "three" so cinematic_director.js can be imported directly in Node
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier === "three") {
      return {
        shortCircuit: true,
        url: "data:text/javascript," + encodeURIComponent(`
          export class Vector3 {
            constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; }
            set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
            copy(v) { this.x = v.x; this.y = v.y; this.z = v.z; return this; }
            lerp(v, a) {
              this.x += (v.x - this.x) * a;
              this.y += (v.y - this.y) * a;
              this.z += (v.z - this.z) * a;
              return this;
            }
          }
        `),
      };
    }
    return nextResolve(specifier, context);
  },
});

const { ContinuousTimelineEngine } = await import(
  pathToFileURL(path.join(PUBLIC_DIR, "js", "timeline_engine.js")).href
);
const { DOCUMENTARY_CHAPTERS, evaluateGlobalCinematicPose, CinematicDirector } = await import(
  pathToFileURL(path.join(PUBLIC_DIR, "js", "cinematic_director.js")).href
);

const archManifestPath = path.join(PUBLIC_DIR, "assets", "timeline-v2", "architecture", "manifest.json");
const envManifestPath = path.join(PUBLIC_DIR, "assets", "timeline-v2", "environment", "manifest.json");
const archManifest = JSON.parse(fs.readFileSync(archManifestPath, "utf8"));
const envManifest = JSON.parse(fs.readFileSync(envManifestPath, "utf8"));

const scene3dSrc = fs.readFileSync(path.join(PUBLIC_DIR, "js", "scene3d.js"), "utf8");
const shadersSrc = fs.readFileSync(path.join(PUBLIC_DIR, "js", "environment_shaders.js"), "utf8");
const appSrc = fs.readFileSync(path.join(PUBLIC_DIR, "js", "app.js"), "utf8");

const results = [];
function runCheck(name, fn) {
  try {
    const detail = fn();
    results.push({ name, ok: true, detail: detail || "OK" });
    console.log(`[PASS] ${name}${detail ? ` — ${detail}` : ""}`);
  } catch (err) {
    results.push({ name, ok: false, error: err.message });
    console.error(`[FAIL] ${name} — ${err.message}`);
    process.exitCode = 1;
  }
}

function assertFiniteDeep(obj, label) {
  if (typeof obj === "number") {
    assert.ok(Number.isFinite(obj), `Non-finite number (${obj}) at ${label}`);
    return;
  }
  if (Array.isArray(obj)) {
    for (let i = 0; i < obj.length; i++) assertFiniteDeep(obj[i], `${label}[${i}]`);
    return;
  }
  if (obj && typeof obj === "object") {
    for (const [k, v] of Object.entries(obj)) {
      if (typeof v === "number" || Array.isArray(v) || (v && typeof v === "object")) {
        assertFiniteDeep(v, `${label}.${k}`);
      }
    }
  }
}

const QUALITY_HIGH = { key: "high", vegDensity: 0.92 };
const allEnvItems = [
  ...(envManifest.terrain || []),
  ...(envManifest.geology || []),
  ...(envManifest.vegetation || []),
];
const allArchComps = archManifest.components || [];

// 1. Manifest Integrity & Fix #2 / #7 checks
runCheck("1. Environment manifest alignment & replacesRock33 parity", () => {
  const preTerrain = (envManifest.terrain || []).find((i) => i.id === "gyaraspur-terrain-preconstruction-overlay");
  const preCliff = (envManifest.geology || []).find((i) => i.id === "cliff-strata-preconstruction");
  const northCliff = (envManifest.geology || []).find((i) => i.id === "cliff-strata-north");
  const westRock33 = (envManifest.geology || []).find((i) => i.id === "cliff-strata-west-rock33");

  assert.ok(preTerrain && preCliff && northCliff && westRock33, "Missing core environment items");
  assert.ok(preTerrain.activeRange[1] >= preTerrain.retireRange[1], "preTerrain activeRange clips retireRange");
  assert.ok(preCliff.activeRange[1] >= preCliff.retireRange[1], "preCliff activeRange clips retireRange");
  assert.deepEqual(preTerrain.activeRange, [0.0, 0.125]);
  assert.deepEqual(preCliff.activeRange, [0.0, 0.125]);

  assert.ok(Array.isArray(northCliff.buildRange) && northCliff.buildRange[1] > northCliff.buildRange[0], "cliff-strata-north missing buildRange");
  assert.ok(Array.isArray(westRock33.buildRange) && westRock33.buildRange[1] > westRock33.buildRange[0], "cliff-strata-west-rock33 missing buildRange");
  assert.strictEqual(westRock33.replacesRock33, true, "cliff-strata-west-rock33 must set replacesRock33: true");

  for (const it of allEnvItems) {
    if (Array.isArray(it.activeRange) && Array.isArray(it.retireRange)) {
      assert.ok(it.activeRange[1] >= it.retireRange[1], `${it.id}: activeRange[1] < retireRange[1]`);
    }
  }
  return `${allEnvItems.length} env items verified; replacesRock33=true; zero activeRange/retireRange clipping`;
});

// 2. Forward & Backward Scrubbing Determinism + Zero NaN (0.00 -> 1.00 -> 0.00 in 0.005 steps)
const STEP = 0.005;
const N_STEPS = Math.round(1.0 / STEP); // 200 -> 201 sample points
const tSamples = Array.from({ length: N_STEPS + 1 }, (_, i) => Number((i * STEP).toFixed(4)));

runCheck("2. Forward/backward scrub determinism & zero-NaN across 201 steps", () => {
  const engine = new ContinuousTimelineEngine();
  const fwdStates = new Map();

  for (const t of tSamples) {
    const snap = engine.setT(t);
    assertFiniteDeep(snap.tracks, `fwd.tracks@${t}`);
    const compStates = allArchComps.map((c) => {
      const s = engine.evaluateComponentState(c, snap);
      assertFiniteDeep(s, `fwd.comp(${c.id})@${t}`);
      return [c.id, s];
    });
    const envStates = allEnvItems.map((it) => {
      const s = engine.evaluateEnvironmentItem(it, snap, QUALITY_HIGH);
      assertFiniteDeep(s, `fwd.env(${it.id})@${t}`);
      return [it.id, s];
    });
    fwdStates.set(t, JSON.stringify({ t: snap.t, tracks: snap.tracks, compStates, envStates }));
  }

  for (let i = tSamples.length - 1; i >= 0; i--) {
    const t = tSamples[i];
    const snap = engine.setT(t);
    const compStates = allArchComps.map((c) => [c.id, engine.evaluateComponentState(c, snap)]);
    const envStates = allEnvItems.map((it) => [it.id, engine.evaluateEnvironmentItem(it, snap, QUALITY_HIGH)]);
    const backJson = JSON.stringify({ t: snap.t, tracks: snap.tracks, compStates, envStates });
    assert.strictEqual(backJson, fwdStates.get(t), `Forward/backward mismatch at t=${t}`);
  }
  return `${tSamples.length} fwd + ${tSamples.length} bwd samples x (${allArchComps.length} arch + ${allEnvItems.length} env) bit-identical & finite`;
});

// 3. Smooth Linear solarHour & Continuous Tracks (Weathering, Wetness, Moss)
runCheck("3. Smooth solarHour interpolation & continuous weathering/wetness/moss tracks", () => {
  const engine = new ContinuousTimelineEngine();
  let prev = null;
  let maxSolarJump = 0;
  let maxWeatherJump = 0;
  let maxWetnessJump = 0;
  let maxMossJump = 0;

  // Verify exact milestone anchor match + piecewise linear continuity between milestones
  for (let mi = 0; mi < engine.milestones.length; mi++) {
    const m = engine.milestones[mi];
    const snap = engine.evaluate(m.t);
    assert.ok(Math.abs(snap.tracks.solarHour - m.solarHour) < 1e-6, `solarHour anchor mismatch at ${m.id}`);
    if (mi < engine.milestones.length - 1) {
      const mNext = engine.milestones[mi + 1];
      const midT = (m.t + mNext.t) * 0.5;
      const expectedMid = (m.solarHour + mNext.solarHour) * 0.5;
      const midSnap = engine.evaluate(midT);
      assert.ok(
        Math.abs(midSnap.tracks.solarHour - expectedMid) < 1e-6,
        `solarHour not linearly interpolated between ${m.id} and ${mNext.id}: got ${midSnap.tracks.solarHour}, expected ${expectedMid}`
      );
    }
  }

  for (const t of tSamples) {
    const tr = engine.evaluate(t).tracks;
    assert.ok(tr.weathering >= 0 && tr.weathering <= 1, `weathering out of range at t=${t}`);
    assert.ok(tr.wetness >= 0 && tr.wetness <= 1, `wetness out of range at t=${t}`);
    assert.ok(tr.moss >= 0 && tr.moss <= 1, `moss out of range at t=${t}`);
    if (prev) {
      maxSolarJump = Math.max(maxSolarJump, Math.abs(tr.solarHour - prev.solarHour));
      maxWeatherJump = Math.max(maxWeatherJump, Math.abs(tr.weathering - prev.weathering));
      maxWetnessJump = Math.max(maxWetnessJump, Math.abs(tr.wetness - prev.wetness));
      maxMossJump = Math.max(maxMossJump, Math.abs(tr.moss - prev.moss));
    }
    prev = tr;
  }

  // Max slope across milestones is 15.2 -> 11.2 over 0.057 -> 4.0/0.057 * 0.005 = 0.351h per 0.005 step (vs 4.0h step jump before!)
  assert.ok(maxSolarJump < 0.36, `Abrupt solarHour step detected: ${maxSolarJump}`);
  assert.ok(maxWeatherJump < 0.04, `Abrupt weathering jump: ${maxWeatherJump}`);
  assert.ok(maxWetnessJump < 0.04, `Abrupt wetness jump: ${maxWetnessJump}`);
  assert.ok(maxMossJump < 0.04, `Abrupt moss jump: ${maxMossJump}`);
  return `max Δsolar=${maxSolarJump.toFixed(3)}h, Δweather=${maxWeatherJump.toFixed(4)}, Δwet=${maxWetnessJump.toFixed(4)}, Δmoss=${maxMossJump.toFixed(4)}`;
});

// 4. Environment Emergence & Retirement Continuity (no 17% cut-off, no 0->100% cliff pop)
runCheck("4. Environment emergence & retirement fade continuity", () => {
  const engine = new ContinuousTimelineEngine();
  const checkSmoothFade = (id) => {
    const spec = allEnvItems.find((i) => i.id === id);
    assert.ok(spec, `Missing env item ${id}`);
    let maxFadeJump = 0;
    let prevFade = null;
    for (const t of tSamples) {
      const st = engine.evaluateEnvironmentItem(spec, engine.evaluate(t), QUALITY_HIGH);
      const fade = st.visible ? st.fadeAlpha : 0.0;
      if (prevFade !== null) maxFadeJump = Math.max(maxFadeJump, Math.abs(fade - prevFade));
      prevFade = fade;
    }
    assert.ok(maxFadeJump < 0.16, `${id} has abrupt fade jump of ${maxFadeJump.toFixed(3)}`);
    return maxFadeJump;
  };

  const j1 = checkSmoothFade("gyaraspur-terrain-preconstruction-overlay");
  const j2 = checkSmoothFade("cliff-strata-preconstruction");
  const j3 = checkSmoothFade("cliff-strata-north");
  const j4 = checkSmoothFade("cliff-strata-west-rock33");

  // Confirm preconstruction overlay is still smoothly fading past old 0.115 snap boundary
  const preSpec = allEnvItems.find((i) => i.id === "gyaraspur-terrain-preconstruction-overlay");
  const stAt118 = engine.evaluateEnvironmentItem(preSpec, engine.evaluate(0.118), QUALITY_HIGH);
  assert.ok(stAt118.visible && stAt118.fadeAlpha > 0.005 && stAt118.fadeAlpha < 0.25, `Expected smooth tail at t=0.118, got ${JSON.stringify(stAt118)}`);
  const stAt126 = engine.evaluateEnvironmentItem(preSpec, engine.evaluate(0.126), QUALITY_HIGH);
  assert.strictEqual(stAt126.visible, false, "Preconstruction overlay must be retired after 0.125");

  return `max fade Δ/step: preTerrain=${j1.toFixed(3)}, preCliff=${j2.toFixed(3)}, northCliff=${j3.toFixed(3)}, rock33=${j4.toFixed(3)}`;
});

// 5. Physical drop_course Collapse & Non-Stone Component Smooth Transitions
runCheck("5. Physical drop_course collapse dynamics & non-stone fade continuity", () => {
  const engine = new ContinuousTimelineEngine();
  const dropComps = allArchComps.filter((c) => c.detachMode === "drop_course");
  assert.ok(dropComps.length >= 5, `Expected >=5 drop_course components, found ${dropComps.length}`);

  for (const c of dropComps) {
    const [d0, d1] = c.detachRange;
    const mid = engine.evaluateComponentState(c, engine.evaluate(d0 + (d1 - d0) * 0.72));
    const end = engine.evaluateComponentState(c, engine.evaluate(d0 + (d1 - d0) * 0.96));
    assert.ok(mid.offsetY < -0.6, `${c.id} drop_course offsetY too small (${mid.offsetY})`);
    assert.ok(Math.abs(mid.rotX) > 0.005 || Math.abs(mid.rotZ) > 0.005, `${c.id} missing physical slump tilt`);
    assert.ok(end.fadeAlpha < 0.15, `${c.id} did not fade smoothly before end (${end.fadeAlpha})`);
  }

  // Verify all 11 non-stone components have smooth entry/exit fadeAlpha
  const nonStoneKeys = new Set(["earth_ramp", "rope", "dark_cavity", "bark", "jungle_shrub", "iron_steel", "gi_railing"]);
  const nonStoneComps = allArchComps.filter((c) => nonStoneKeys.has(String(c.materialKey || "").toLowerCase()));
  assert.strictEqual(nonStoneComps.length, 11, `Expected 11 non-stone components, got ${nonStoneComps.length}`);
  for (const c of nonStoneComps) {
    const [b0, b1] = c.buildRange;
    const early = engine.evaluateComponentState(c, engine.evaluate(b0 + (b1 - b0) * 0.04));
    const full = engine.evaluateComponentState(c, engine.evaluate(b1 + 0.001));
    assert.ok(early.fadeAlpha > 0 && early.fadeAlpha < 0.6, `${c.id} should smoothly ramp fadeAlpha at entry, got ${early.fadeAlpha}`);
    assert.ok(full.fadeAlpha > 0.99, `${c.id} should reach full fadeAlpha after buildRange, got ${full.fadeAlpha}`);
  }
  return `${dropComps.length} drop_course collapses + all ${nonStoneComps.length} non-stone components smooth`;
});

// 6. Cinematic C1 Spline Continuity & 9-Chapter Synchronization
runCheck("6. Cinematic C1 continuity across all 8 chapter boundaries & 9-chapter sync", () => {
  assert.strictEqual(DOCUMENTARY_CHAPTERS.length, 9, `Expected 9 chapters, got ${DOCUMENTARY_CHAPTERS.length}`);

  // Extract chapter IDs & tStart/tEnd from app.js FALLBACK_CINEMATIC_CHAPTERS
  const fallbackMatch = appSrc.match(/const FALLBACK_CINEMATIC_CHAPTERS\s*=\s*\[([\s\S]*?)\];/);
  assert.ok(fallbackMatch, "Could not locate FALLBACK_CINEMATIC_CHAPTERS in app.js");
  const idMatches = [...fallbackMatch[1].matchAll(/id:\s*"([^"]+)"/g)].map((m) => m[1]);
  assert.deepEqual(
    idMatches,
    DOCUMENTARY_CHAPTERS.map((c) => c.id),
    "app.js FALLBACK_CINEMATIC_CHAPTERS IDs do not match cinematic_director.js 9 chapters"
  );

  // Check exact C0 & C1 continuity across all 8 interior chapter boundaries
  // Uses 2nd-order one-sided finite differences O(eps^2) so high-curvature pans don't cause false O(eps*p'') drift
  const eps = 1e-6;
  let maxC0Err = 0;
  let maxC1Err = 0;
  const boundaries = DOCUMENTARY_CHAPTERS.slice(0, -1).map((c) => c.tRange[1]);
  for (const tb of boundaries) {
    const pL2 = evaluateGlobalCinematicPose(tb - 2 * eps);
    const pL1 = evaluateGlobalCinematicPose(tb - eps);
    const pC = evaluateGlobalCinematicPose(tb);
    const pR1 = evaluateGlobalCinematicPose(tb + eps);
    const pR2 = evaluateGlobalCinematicPose(tb + 2 * eps);
    assertFiniteDeep(pL1, `cinL@${tb}`);
    assertFiniteDeep(pC, `cinC@${tb}`);
    assertFiniteDeep(pR1, `cinR@${tb}`);

    const vL2 = [...pL2.pos, ...pL2.tgt, pL2.fov];
    const vL1 = [...pL1.pos, ...pL1.tgt, pL1.fov];
    const vC = [...pC.pos, ...pC.tgt, pC.fov];
    const vR1 = [...pR1.pos, ...pR1.tgt, pR1.fov];
    const vR2 = [...pR2.pos, ...pR2.tgt, pR2.fov];

    for (let d = 0; d < 7; d++) {
      const c0 = Math.abs(vR1[d] - vL1[d]);
      const dLeft = (3 * vC[d] - 4 * vL1[d] + vL2[d]) / (2 * eps);
      const dRight = (-3 * vC[d] + 4 * vR1[d] - vR2[d]) / (2 * eps);
      const c1 = Math.abs(dRight - dLeft);
      maxC0Err = Math.max(maxC0Err, c0);
      maxC1Err = Math.max(maxC1Err, c1);
      assert.ok(c1 < 1e-2, `C1 velocity kink at boundary t=${tb} dim=${d}: dLeft=${dLeft.toFixed(4)}, dRight=${dRight.toFixed(4)}`);
    }
  }

  // Forward/backward determinism on director.evaluatePoseAt(t)
  const dir = new CinematicDirector(new ContinuousTimelineEngine());
  for (const t of [0.0, 0.075, 0.33, 0.585, 0.855, 1.0]) {
    assert.deepEqual(dir.evaluatePoseAt(t), dir.evaluatePoseAt(t));
  }
  return `9/9 chapters synced; max C0=${maxC0Err.toFixed(6)}, max C1 fd-delta=${maxC1Err.toFixed(4)} across 8 boundaries`;
});

// 7. Source-Level Architectural Regression Guards (Fixes #1, #3, #4, #5, #6, #7, #8, #9)
runCheck("7. Source-level guards for shaders, vegetation, startup, tweening & split shadows", () => {
  // Fix 1: Zero null courseUniforms in _createCourseClippedMaterial
  const createMatFn = scene3dSrc.match(/_createCourseClippedMaterial\(materialKey\)\s*\{[\s\S]*?\n  \}/);
  assert.ok(createMatFn, "Could not locate _createCourseClippedMaterial");
  assert.ok(!createMatFn[0].includes("courseUniforms: base.userData?.courseUniforms || null"), "Legacy null courseUniforms path still present");
  assert.ok(createMatFn[0].includes("createCourseClippedStandardMaterial"), "Missing createCourseClippedStandardMaterial usage");

  // Fix 3: No integer InstancedMesh.count vegetation popping
  assert.ok(!scene3dSrc.includes("Math.round(ig.totalCount * ev.density)"), "Legacy integer InstancedMesh.count popping still present");
  assert.ok(scene3dSrc.includes("_buildDeterministicInstanceRanks"), "Missing deterministic per-instance vegetation rank builder");

  // Fix 4: No hard binary blockSeated step in GLSL
  assert.ok(!shadersSrc.includes("subFrac > sweepOrder ? 1.0 : 0.0"), "Binary blockSeated step still present in shader");
  assert.ok(shadersSrc.includes("bayer4Threshold"), "Missing Bayer 4x4 smooth dither helper in shader");

  // Fix 5: Smooth default jumpToMilestone & era/variant tweening
  assert.ok(scene3dSrc.includes("jumpToMilestone(indexOrId, { animate = true"), "jumpToMilestone must default to animate = true");
  assert.ok(appSrc.includes("setTimelineT(jt, { animate: true })"), "Era phase buttons must animate smoothly");
  assert.ok(appSrc.includes('setTimelineT(t, { animate: false, source: "scrub" })'), "Direct timeline scrubber must remain immediate");

  // Fix 6: Per-component v2 material weathering + continuous solarHour applied to updateClockAndSky
  assert.ok(scene3dSrc.includes("entry.isStoneFamily && entry.mat"), "Missing per-component v2 stone material update");
  assert.ok(scene3dSrc.includes("this.updateClockAndSky({ markShadow: false })"), "Missing continuous solarHour -> updateClockAndSky");

  // Fix 8: Startup awaits _v2ReadyPromise cleanly
  assert.ok(scene3dSrc.includes("await this._v2ReadyPromise"), "Startup init() must await _v2ReadyPromise before first v2 render");

  // Fix 9: No 0.014 shadow quantization + split-screen per-side shadow rebakes
  assert.ok(!scene3dSrc.includes("Math.abs(snap.t - this._lastShadowBakedT) > 0.014"), "Legacy 0.014 shadow quantization still present");
  const splitBlock = scene3dSrc.match(/Left scissor pass[\s\S]*?Restore primary timeline t/);
  assert.ok(splitBlock, "Could not locate split-screen comparison block");
  const shadowNeedsUpdates = (splitBlock[0].match(/shadowMap\.needsUpdate\s*=\s*true/g) || []).length;
  assert.strictEqual(shadowNeedsUpdates, 2, `Expected 2 shadowMap.needsUpdate=true in split comparison (Pass A + Pass B), found ${shadowNeedsUpdates}`);

  return "All 7 source-level regression guards passed";
});

// 8. Stage 4 150s HD Evolution Film, Metadata JSON, Monsoon Rain Track & UI/Server Integration
runCheck("8. Stage 4 150s video SHA-256, 9-phase metadata, monsoonRain continuity & UI hooks", () => {
  const EXPECTED_SHA = "31d61e915f5521cef5e51fd9b756a64cfef6796b685a587c78c12fe298eff421";
  const videoPath = path.join(PUBLIC_DIR, "assets", "videos", "maladevi-stage4-evolution-1080p.mp4");
  const metaPath = path.join(PUBLIC_DIR, "assets", "timeline-v2", "stage4-evolution-data.json");
  const indexHtml = fs.readFileSync(path.join(PUBLIC_DIR, "index.html"), "utf8");
  const serverSrc = fs.readFileSync(path.resolve(__dirname, "..", "server", "server.mjs"), "utf8");

  assert.ok(fs.existsSync(videoPath), "Missing copied Stage 4 MP4 in public/assets/videos/");
  const stat = fs.statSync(videoPath);
  assert.strictEqual(stat.size, 191445306, `Unexpected MP4 size: ${stat.size}`);
  const h = crypto.createHash("sha256");
  const fd = fs.openSync(videoPath, "r");
  const buf = Buffer.alloc(4 * 1024 * 1024);
  let nRead = 0;
  while ((nRead = fs.readSync(fd, buf, 0, buf.length, null)) > 0) h.update(buf.subarray(0, nRead));
  fs.closeSync(fd);
  const actualSha = h.digest("hex");
  assert.strictEqual(actualSha, EXPECTED_SHA, `Stage 4 MP4 SHA-256 mismatch: ${actualSha}`);

  assert.ok(fs.existsSync(metaPath), "Missing stage4-evolution-data.json");
  const meta = JSON.parse(fs.readFileSync(metaPath, "utf8"));
  assert.strictEqual(meta.video?.sha256, EXPECTED_SHA, "Metadata video SHA-256 mismatch");
  assert.strictEqual(meta.video?.duration_seconds, 150.0, "Expected 150.0s duration");
  assert.strictEqual(meta.phases?.length, 9, `Expected 9 Stage 4 phases, got ${meta.phases?.length}`);
  const expectedTimecodes = ["00:00", "00:15", "00:35", "00:55", "01:20", "01:30", "01:50", "02:10", "02:25"];
  assert.deepEqual(meta.phases.map((p) => p.timecode), expectedTimecodes, "Stage 4 phase timecodes mismatch");
  assert.ok(meta.simulations_summary?.construction?.total_scheduled_objects > 3000, "Missing construction summary");
  assert.strictEqual(meta.simulations_summary?.weathering?.monsoon_showers?.length, 3, "Missing 3 monsoon showers");
  assert.strictEqual(meta.simulations_summary?.collapse?.falling_blocks_count, 64, "Missing 64 collapse blocks");

  // Verify Phase 7 monsoonRain track is C1-smooth, bounded, peaks in Phase 7, and 0 at Original/Present
  const engine = new ContinuousTimelineEngine();
  let peakRain = 0;
  let maxRainDelta = 0;
  let prevRain = null;
  for (const t of tSamples) {
    const r = engine.evaluate(t).tracks.monsoonRain;
    assert.ok(Number.isFinite(r) && r >= 0 && r <= 1, `Invalid monsoonRain=${r} at t=${t}`);
    peakRain = Math.max(peakRain, r);
    if (prevRain !== null) maxRainDelta = Math.max(maxRainDelta, Math.abs(r - prevRain));
    prevRain = r;
  }
  assert.ok(peakRain > 0.75, `Expected monsoonRain peak > 0.75 in Phase 7, got ${peakRain}`);
  assert.ok(maxRainDelta < 0.16, `Abrupt monsoonRain step detected: ${maxRainDelta}`);
  assert.strictEqual(engine.evaluate(0.475).tracks.monsoonRain, 0, "Original Completed (t=0.475) must have monsoonRain=0");
  assert.strictEqual(engine.evaluate(1.0).tracks.monsoonRain, 0, "Present-Day (t=1.0) must have monsoonRain=0");

  // Verify lightweight rain streaks & Stage 4 UI/server hooks
  assert.ok(scene3dSrc.includes("_rainStreaks"), "Missing lightweight GPU rain streaks in scene3d.js");
  assert.ok(indexHtml.includes('id="btn-stage4-film"') && indexHtml.includes('id="modal-stage4-film"'), "Missing Stage 4 film button/modal in index.html");
  assert.ok(indexHtml.includes('id="chk-stage4-sync-3d"'), "Missing Sync 3D View to Video checkbox");
  assert.ok(appSrc.includes("openStage4Film") && appSrc.includes("stage4VideoSecToTimelineT"), "Missing Stage 4 film sync logic in app.js");
  assert.ok(serverSrc.includes('"stage4-evolution"') && serverSrc.includes('ext === ".mp4" || ext === ".bin"'), "Missing Stage 4 VIDEO_MAP or .mp4/.bin HTTP 206 handler in server.mjs");

  return `MP4 SHA-256 verified (191.4MB); 9/9 phases; monsoonRain peak=${peakRain.toFixed(2)} (max Δ=${maxRainDelta.toFixed(3)})`;
});

const failed = results.filter((r) => !r.ok);
console.log(`\nSummary: ${results.length - failed.length}/${results.length} checks passed.`);
if (failed.length > 0) {
  process.exit(1);
}
