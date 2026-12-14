#!/usr/bin/env node
/**
 * Automated Meta Quest 2 & Quest 3 WebXR Verification Suite
 *
 * Tests all 4 real-hardware VR bug fixes cleanly in Node using real Three.js math/scene classes:
 *  1. cameraRig head-pose independence (50 mock HMD motion frames -> 0.0000 rig drift + clean sessionend restore)
 *  2. Verified above-ground East Forecourt initial spawn + local-floor vs local (+1.60m) fallback + 5 viewpoints
 *  3. Meta Quest 2 & Quest 3 detection, memory/OOM gating (detail-v11e & lod0 disposal), foveation & scale factor
 *  4. Dual-controller Oculus Touch axes[2,3] smooth VR walk (courtyard -> stairs -> hall), wall/cliff/SE-chamfer
 *     collision guards, ±30° head-centered snap turn latch, and 28-segment parabolic arc teleportation
 *  5. Static source & cache-bust (?v=v30d, mesh_worker.js?v=v11e) regression guards
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { registerHooks } from "node:module";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PUBLIC_DIR = path.resolve(__dirname, "..", "public");
const REPO_ROOT = path.resolve(__dirname, "..", "..", "..");
const THREE_URL = pathToFileURL(
  path.join(REPO_ROOT, "sites", "maladevi-explore", "node_modules", "three", "build", "three.module.js")
).href;

// Resolve "three" directly to the workspace's real Three.js r180 module!
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier === "three") {
      return { shortCircuit: true, url: THREE_URL };
    }
    return nextResolve(specifier, context);
  },
});

const THREE = await import("three");
const {
  QUEST_VR_VIEWPOINTS,
  DEFAULT_VR_SPAWN,
  FALLBACK_LOCAL_EYE_HEIGHT,
  detectQuestDevice,
  isInsideTerraceBoundary,
  readThumbstickAxes,
  sampleTeleportArc,
  disposeObject3DSubtree,
  WebXrQuestController,
} = await import(pathToFileURL(path.join(PUBLIC_DIR, "js", "webxr_quest_controller.js")).href);

const { SpatialAudioAndTtsEngine } = await import(
  pathToFileURL(path.join(PUBLIC_DIR, "js", "audio_xr.js")).href
);

// Load real Quest navigation grid from output/quest3-xr/project/assets/model.json for authentic floor validation
const questModel = JSON.parse(
  fs.readFileSync(path.join(REPO_ROOT, "output", "quest3-xr", "project", "assets", "model.json"), "utf8")
);
const navGrid = questModel.navigation;

// Mirror scene3d.js exact solid collision & floor height model
function makeTempleFloorModel() {
  const isBlocked = (x, z) => {
    const pillars = [
      [8.58, 1.31, 0.46], [8.58, -1.47, 0.46], [10.57, 1.31, 0.46], [10.57, -1.47, 0.46],
      [6.77, 1.60, 0.54], [6.77, -1.72, 0.54], [5.22, 1.60, 0.54], [5.22, -1.67, 0.54],
      [1.83, 1.67, 0.54], [1.83, -1.67, 0.54], [0.56, 1.67, 0.54], [0.56, -1.67, 0.54],
      [-6.03, 1.13, 0.42], [-4.18, 1.13, 0.42], [-4.18, -0.93, 0.42],
    ];
    for (const [px, pz, pr] of pillars) {
      if ((x - px) ** 2 + (z - pz) ** 2 < pr * pr) return true;
    }
    if (x >= 0.14 && x <= 1.18 && z >= -1.04 && z <= -0.20) return true;
    if (x >= -10.4 && x <= 7.42 && Math.abs(z) > 3.55 && Math.abs(z) < 6.45) return true;
    if (x > 7.42 && x < 8.05 && Math.abs(z) > 0.80 && Math.abs(z) < 4.55) return true;
    if (x > -1.22 && x < -0.52) {
      const az = Math.abs(z);
      if (!(az <= 0.82) && !(az >= 2.25 && az <= 3.65) && az < 4.8) return true;
    }
    if (x < -5.45 && Math.abs(z) < 1.15) return true;
    if (x < -2.6 && z < -3.85) return true;
    if (x > -11.0 && x < 18.0 && z < -4.65) return true;
    return false;
  };

  return function floorHeightAt(x, z) {
    if (!isInsideTerraceBoundary(x, z)) return null;
    if (isBlocked(x, z)) return null;
    if (x >= 7.35 && x <= 9.65 && Math.abs(z) <= 0.80) {
      if (x >= 9.30) return 0.0525;
      if (x >= 8.90) return 0.365;
      if (x >= 8.52) return 0.6775;
      if (x >= 8.14) return 0.99;
      return 1.28;
    }
    if (x >= 9.55 && x <= 21.2 && z >= -4.2 && z <= 9.2) return 0.0525;
    if (x >= -10.2 && x <= 18.0 && z >= 6.45 && z <= 9.2) return 0.0525;
    if (x >= -5.4 && x <= 7.42 && Math.abs(z) <= 3.55) return 1.28;
    const i = Math.round((x - navGrid.origin[0]) / navGrid.step);
    const j = Math.round((z - navGrid.origin[1]) / navGrid.step);
    if (i < 0 || j < 0 || i >= navGrid.width || j >= navGrid.height) return null;
    const nh = navGrid.heights[j * navGrid.width + i];
    if (nh === null || nh === undefined || nh < -0.05) return null;
    return nh;
  };
}

function createMockHarness(ua) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 16 / 9, 0.04, 4800);
  camera.position.set(25.2, 3.65, 0.35);
  camera.lookAt(1.5, 6.25, -0.25);

  const listeners = new Map();
  const xrCalls = {
    referenceSpaceType: null,
    framebufferScaleFactor: null,
    foveation: null,
    pixelRatio: 1.5,
    setPixelRatioWhilePresentingCalls: 0,
  };
  // Mirror real Three.js r180 WebXRManager: `getCamera()` returns a DETACHED ArrayCamera (`parent === null`)
  // whose matrixWorld does NOT update when rotating `cameraRig` mid-frame!
  const detachedCameraXR = new THREE.ArrayCamera();
  const controllers = [new THREE.Group(), new THREE.Group()];
  const grips = [new THREE.Group(), new THREE.Group()];
  for (const c of controllers) {
    c._evs = {};
    c.addEventListener = (k, fn) => ((c._evs[k] ||= []).push(fn));
    c.dispatch = (k, ev) => (c._evs[k] || []).forEach((fn) => fn(ev));
  }

  let activeSession = null;
  const renderer = {
    shadowMap: { enabled: true, autoUpdate: false, needsUpdate: false },
    getPixelRatio: () => xrCalls.pixelRatio,
    setPixelRatio: (v) => {
      if (renderer.xr.isPresenting) xrCalls.setPixelRatioWhilePresentingCalls++;
      xrCalls.pixelRatio = v;
    },
    xr: {
      isPresenting: false,
      getCamera: () => detachedCameraXR,
      getSession: () => activeSession,
      getReferenceSpaceType: () => xrCalls.referenceSpaceType || "local-floor",
      setReferenceSpaceType: (t) => {
        xrCalls.referenceSpaceType = t;
      },
      setFramebufferScaleFactor: (s) => {
        xrCalls.framebufferScaleFactor = s;
      },
      setFoveation: (f) => {
        xrCalls.foveation = f;
      },
      getController: (i) => controllers[i],
      getControllerGrip: (i) => grips[i],
      addEventListener: (ev, fn) => {
        const arr = listeners.get(ev) || [];
        arr.push(fn);
        listeners.set(ev, arr);
      },
      _emit: (ev) => (listeners.get(ev) || []).forEach((fn) => fn()),
      _setSession: (sess) => {
        activeSession = sess;
        if (sess) {
          // Real Three.js r180 L13305-13336 calls setPixelRatio(1) BEFORE isPresenting=true & sessionstart
          xrCalls.pixelRatio = 1;
          renderer.xr.isPresenting = true;
          renderer.xr._emit("sessionstart");
        } else {
          renderer.xr.isPresenting = false;
          renderer.xr._emit("sessionend");
        }
      },
    },
  };

  const budgetCalls = { entered: 0, exited: 0, lastProfile: null, timelineToggles: 0 };
  const engine = {
    interactionMode: "orbit",
    experienceMode: "interactive",
    qualityPreset: { key: "high" },
    playerPos: new THREE.Vector3(DEFAULT_VR_SPAWN.x, DEFAULT_VR_SPAWN.y, DEFAULT_VR_SPAWN.z),
    yaw: DEFAULT_VR_SPAWN.yaw,
    pitch: 0,
    camTransition: { active: true },
    _comparison: { enabled: true },
    orbit: {
      enabled: true,
      target: new THREE.Vector3(1.5, 6.25, -0.25),
      update() {},
    },
    sunLight: { shadow: { mapSize: new THREE.Vector2(2048, 2048) } },
    cb: {},
    _floorHeightAt: makeTempleFloorModel(),
    markDirty() {},
    toggleTimelinePlay() {
      budgetCalls.timelineToggles++;
    },
    _enterXrPerformanceBudget(p) {
      budgetCalls.entered++;
      budgetCalls.lastProfile = p;
    },
    _exitXrPerformanceBudget() {
      budgetCalls.exited++;
    },
  };

  const profile = detectQuestDevice(ua);
  const ctrl = new WebXrQuestController(engine, profile);
  ctrl.attach(scene, camera, renderer);
  return { scene, camera, renderer, engine, ctrl, xrCalls, budgetCalls, controllers };
}

const results = [];
function runCheck(name, fn) {
  try {
    const detail = fn();
    results.push({ name, ok: true, detail });
    console.log(`[PASS] ${name}${detail ? ` — ${detail}` : ""}`);
  } catch (err) {
    results.push({ name, ok: false, error: err.message });
    console.error(`[FAIL] ${name} — ${err.message}`);
    process.exitCode = 1;
  }
}

// 1. Bug #1: cameraRig head-pose independence (50 frames of HMD motion -> zero rig drift + clean sessionend restore)
runCheck("1. cameraRig head-pose independence (50 HMD motion frames, zero drift) & sessionend restore", () => {
  const h = createMockHarness("Mozilla/5.0 (X11; Linux x86_64; Quest 3) AppleWebKit/537.36 OculusBrowser/34.0");
  const savedPos = h.camera.position.clone();
  const savedQuat = h.camera.quaternion.clone();
  const savedTarget = h.engine.orbit.target.clone();

  h.ctrl.configureBeforeSession(h.renderer.xr, { referenceSpaceType: "local-floor" });
  const mockSession = { inputSources: [] };
  h.renderer.xr._setSession(mockSession);

  assert.strictEqual(h.ctrl.active, true, "Controller must be active on sessionstart");
  assert.strictEqual(h.engine.orbit.enabled, false, "OrbitControls must be disabled in XR");
  assert.strictEqual(h.engine.camTransition, null, "Desktop camTransition must be cancelled in XR");
  assert.strictEqual(h.engine._comparison.enabled, false, "Split comparison must be disabled in XR");
  assert.strictEqual(h.camera.parent, h.ctrl.cameraRig, "camera must be parented inside cameraRig");

  const startRigPos = h.ctrl.cameraRig.position.clone();
  const startRigYaw = h.ctrl.cameraRig.rotation.y;

  // Simulate 50 frames of continuous HMD translation + head pitch/yaw/roll with neutral sticks
  for (let f = 0; f < 50; f++) {
    const a = f * 0.25;
    h.camera.position.set(Math.sin(a) * 0.65, 1.58 + Math.cos(a * 0.7) * 0.22, Math.cos(a) * 0.65);
    h.camera.rotation.set(Math.sin(a * 0.5) * 0.6, Math.cos(a * 0.4) * 1.4, Math.sin(a * 0.3) * 0.2, "YXZ");
    h.ctrl.cameraRig.updateMatrixWorld(true);
    h.ctrl.updateXrFrame(0.016, mockSession);
  }

  const rigDrift = h.ctrl.cameraRig.position.distanceTo(startRigPos);
  const yawDrift = Math.abs(h.ctrl.cameraRig.rotation.y - startRigYaw);
  assert.strictEqual(rigDrift, 0, `cameraRig drifted by ${rigDrift}m during HMD head motion!`);
  assert.strictEqual(yawDrift, 0, `cameraRig yaw drifted by ${yawDrift}rad during HMD head motion!`);

  // Verify Audio Listener uses world position (not rig-local HMD offset!)
  const audio = new SpatialAudioAndTtsEngine();
  audio.ctx = {
    listener: {
      positionX: { value: 0 }, positionY: { value: 0 }, positionZ: { value: 0 },
      forwardX: { value: 0 }, forwardY: { value: 0 }, forwardZ: { value: 0 },
      upX: { value: 0 }, upY: { value: 0 }, upZ: { value: 0 },
    },
  };
  h.camera.position.set(0.1, 1.62, -0.2);
  h.ctrl.cameraRig.updateMatrixWorld(true);
  audio.updateListenerFromCamera(h.camera);
  const expectedWorld = h.camera.getWorldPosition(new THREE.Vector3());
  assert.ok(Math.abs(audio.ctx.listener.positionX.value - expectedWorld.x) < 1e-5, "Audio listener X not in world space");
  assert.ok(Math.abs(audio.ctx.listener.positionY.value - expectedWorld.y) < 1e-5, "Audio listener Y not in world space");

  // End session & verify desktop restoration (including true pre-VR DPR=1.5 & zero setPixelRatio-while-presenting warnings!)
  assert.strictEqual(h.xrCalls.setPixelRatioWhilePresentingCalls, 0, "Must NEVER call setPixelRatio while XR is presenting");
  const savedSnap = h.ctrl.desktopSnapshot;
  assert.strictEqual(savedSnap.pixelRatio, 1.5, `Expected saved pre-VR desktop DPR 1.5, got ${savedSnap.pixelRatio}`);
  h.renderer.xr._setSession(null);
  assert.strictEqual(h.ctrl.active, false);
  assert.strictEqual(h.engine.orbit.enabled, true, "OrbitControls must be re-enabled on sessionend");
  assert.strictEqual(h.ctrl.cameraRig.position.length(), 0, "cameraRig must reset to (0,0,0) on sessionend");
  assert.ok(h.camera.position.distanceTo(savedPos) < 1e-6, "Desktop camera position not restored");
  assert.ok(h.camera.quaternion.angleTo(savedQuat) < 1e-6, "Desktop camera rotation not restored");
  assert.ok(h.engine.orbit.target.distanceTo(savedTarget) < 1e-6, "Orbit target not restored");

  // Verify desktop (!active) resetVrPosition & cycleVrViewpoint NEVER mutate cameraRig out of identity!
  h.engine.interactionMode = "orbit";
  h.ctrl.resetVrPosition();
  assert.strictEqual(h.ctrl.cameraRig.position.length(), 0, "Desktop Orbit resetVrPosition corrupted cameraRig.position");
  assert.strictEqual(h.ctrl.cameraRig.rotation.y, 0, "Desktop Orbit resetVrPosition corrupted cameraRig.rotation");
  h.engine.interactionMode = "walk";
  h.ctrl.cycleVrViewpoint(2); // Hall Interior (3.6, 1.28, 0.0)
  assert.strictEqual(h.ctrl.cameraRig.position.length(), 0, "Desktop Walk cycleVrViewpoint corrupted cameraRig.position");
  assert.strictEqual(h.ctrl.cameraRig.rotation.y, 0, "Desktop Walk cycleVrViewpoint corrupted cameraRig.rotation");
  const deskWalkWorld = h.camera.getWorldPosition(new THREE.Vector3());
  assert.ok(Math.abs(deskWalkWorld.x - 3.6) < 1e-5 && Math.abs(deskWalkWorld.y - 2.88) < 1e-5, "Desktop Walk camera double-transformed");

  // Verify Walk -> VR preserves Hall Interior (3.6, 1.28, 0.0) instead of overwriting with East Forecourt!
  h.ctrl.configureBeforeSession(h.renderer.xr, {
    referenceSpaceType: "local-floor",
    prevMode: "walk",
    preferWalkPos: h.engine.playerPos,
    preferYaw: h.engine.yaw,
  });
  h.engine.interactionMode = "vr";
  h.renderer.xr._setSession(mockSession);
  assert.ok(Math.abs(h.ctrl.cameraRig.position.x - 3.6) < 1e-5 && Math.abs(h.ctrl.cameraRig.position.y - 1.28) < 1e-5, "Walk->VR lost Hall spawn position");
  h.renderer.xr._setSession(null);

  return `50 HMD frames: rigDrift=0.0000m, yawDrift=0.0000rad, DPR=1.5 preserved, desktop !active rig=identity, Walk->VR Hall preserved`;
});

// 2. Bug #2: Above-ground initial VR spawn, local-floor vs local (+1.60m), & all 5 viewpoints
runCheck("2. Above-ground initial VR spawn, local-floor vs local fallback & 5 safe VR viewpoints", () => {
  const h1 = createMockHarness("OculusBrowser Quest 3");
  h1.ctrl.configureBeforeSession(h1.renderer.xr, { referenceSpaceType: "local-floor" });
  h1.renderer.xr._setSession({ inputSources: [] });

  const rigPos = h1.ctrl.cameraRig.position;
  const floorAtSpawn = h1.engine._floorHeightAt(rigPos.x, rigPos.z);
  assert.ok(floorAtSpawn !== null && floorAtSpawn >= 0.05, `Spawn floor invalid: ${floorAtSpawn}`);
  assert.ok(Math.abs(rigPos.x - 14.2) < 1e-4 && Math.abs(rigPos.z - 0.0) < 1e-4, `Expected East Forecourt (14.2, 0), got (${rigPos.x}, ${rigPos.z})`);
  assert.ok(Math.abs(rigPos.y - floorAtSpawn) < 1e-5, `local-floor rig.y (${rigPos.y}) must equal floorY (${floorAtSpawn})`);
  // Confirm initial facing is -X (West toward temple entrance)
  h1.camera.position.set(0, 1.62, 0);
  h1.camera.rotation.set(0, 0, 0);
  h1.ctrl.cameraRig.updateMatrixWorld(true);
  const lookDir = h1.camera.getWorldDirection(new THREE.Vector3());
  assert.ok(lookDir.x < -0.99, `Expected initial VR look direction -X (West), got (${lookDir.x.toFixed(2)}, ${lookDir.y.toFixed(2)}, ${lookDir.z.toFixed(2)})`);

  // Verify fallback `local` space adds +1.60m eye height so eyes are NEVER underground!
  const h2 = createMockHarness("OculusBrowser Quest 2");
  h2.ctrl.configureBeforeSession(h2.renderer.xr, { referenceSpaceType: "local" });
  h2.renderer.xr._setSession({ inputSources: [] });
  assert.ok(
    Math.abs(h2.ctrl.cameraRig.position.y - (floorAtSpawn + FALLBACK_LOCAL_EYE_HEIGHT)) < 1e-5,
    `local fallback rig.y (${h2.ctrl.cameraRig.position.y}) must equal floorY + ${FALLBACK_LOCAL_EYE_HEIGHT}`
  );

  // Verify all 5 viewpoints are unobstructed, inside terrace bounds, and strictly above ground
  for (let i = 0; i < QUEST_VR_VIEWPOINTS.length; i++) {
    const vp = h1.ctrl.cycleVrViewpoint(i);
    const fh = h1.engine._floorHeightAt(vp.x, vp.z);
    assert.ok(fh !== null && fh >= 0.05, `Viewpoint ${vp.id} (${vp.x},${vp.z}) is blocked or underground (fh=${fh})`);
    assert.ok(isInsideTerraceBoundary(vp.x, vp.z), `Viewpoint ${vp.id} outside terrace boundary`);
  }
  const resetVp = h1.ctrl.resetVrPosition();
  assert.strictEqual(resetVp.id, "east_forecourt");
  assert.ok(Math.abs(h1.ctrl.cameraRig.position.x - 14.2) < 1e-5);

  return `East Forecourt (14.2, 0.0525, 0) facing -X; local-floor=+0.0m, local=+1.60m; 5/5 viewpoints verified above ground`;
});

// 3. Bug #3: Meta Quest 2 & Quest 3 UA detection, foveation, framebuffer scaling & GPU disposal
runCheck("3. Meta Quest 2/3 profiles, foveation, framebuffer scale factor & GPU resource disposal", () => {
  const q2 = detectQuestDevice("Mozilla/5.0 (Linux; Android 10; Quest 2) AppleWebKit/537.36 OculusBrowser/33.0 Mobile VR Safari/537.36");
  const q3 = detectQuestDevice("Mozilla/5.0 (Linux; Android 12; Quest 3) AppleWebKit/537.36 OculusBrowser/35.0 Mobile VR Safari/537.36");
  const desk = detectQuestDevice("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36");

  assert.strictEqual(q2.isQuest2, true);
  assert.strictEqual(q2.isQuestOrMobileXr, true);
  assert.strictEqual(q2.framebufferScale, 0.60);
  assert.strictEqual(q2.foveation, 1.0);
  assert.strictEqual(q2.workerCount, 1);

  assert.strictEqual(q3.isQuest3, true);
  assert.strictEqual(q3.isQuestOrMobileXr, true);
  assert.strictEqual(q3.framebufferScale, 0.82);
  assert.strictEqual(q3.foveation, 1.0);
  assert.strictEqual(q3.workerCount, 1);

  assert.strictEqual(desk.isQuestOrMobileXr, false);
  for(const ua of ["Android 13 Mobile Chrome","iPhone Safari"]){
    const phone=detectQuestDevice(ua);
    assert.ok(phone.handheld && !phone.isQuestOrMobileXr);
    assert.equal(phone.workerCount,1);
    assert.equal(phone.defaultQuality,"low");
  }
  assert.strictEqual(desk.workerCount, 2);
  assert.strictEqual(desk.defaultQuality, "high");

  // Verify configureBeforeSession & sessionstart apply foveation=1.0, framebufferScale, pixelRatio=1 & budget hook
  const hQ2 = createMockHarness("Mozilla/5.0 (Linux; Android 10; Quest 2) OculusBrowser/33.0");
  hQ2.ctrl.configureBeforeSession(hQ2.renderer.xr, { referenceSpaceType: "local-floor" });
  assert.strictEqual(hQ2.xrCalls.framebufferScaleFactor, 0.60);
  assert.strictEqual(hQ2.xrCalls.foveation, 1.0);
  hQ2.renderer.xr._setSession({ inputSources: [] });
  assert.strictEqual(hQ2.xrCalls.pixelRatio, 1);
  assert.strictEqual(hQ2.budgetCalls.entered, 1);

  // Verify disposeObject3DSubtree explicitly disposes BufferGeometries & unshared Materials while keeping shared ones
  let disposedGeos = 0;
  let disposedMats = 0;
  const sharedMat = new THREE.MeshBasicMaterial();
  sharedMat.dispose = () => {
    throw new Error("Shared material must NOT be disposed!");
  };
  const grp = new THREE.Group();
  for (let i = 0; i < 4; i++) {
    const geo = new THREE.BoxGeometry(1, 1, 1);
    const origGeoDispose = geo.dispose.bind(geo);
    geo.dispose = () => {
      disposedGeos++;
      origGeoDispose();
    };
    const mat = i % 2 === 0 ? sharedMat : new THREE.MeshBasicMaterial();
    if (mat !== sharedMat) {
      const origMatDispose = mat.dispose.bind(mat);
      mat.dispose = () => {
        disposedMats++;
        origMatDispose();
      };
    }
    grp.add(new THREE.Mesh(geo, mat));
  }
  const stat = disposeObject3DSubtree(grp, new Set([sharedMat]));
  assert.strictEqual(disposedGeos, 4);
  assert.strictEqual(disposedMats, 2);
  assert.strictEqual(stat.geometries, 4);
  assert.strictEqual(stat.materials, 2);

  return `Q2(scale=0.60,fov=1.0,w=1), Q3(scale=0.82,fov=1.0,w=1), Desktop(w=2,high); dispose freed 4 geos & 2 unshared mats`;
});

// 4. Bug #4: Oculus Touch axes[2,3] VR Walk (courtyard -> stairs -> hall), Collision, Snap Turn & Arc Teleport
runCheck("4. Oculus Touch axes[2,3] walk (courtyard->stairs->hall), wall/cliff collision, ±30° snap turn & arc teleport", () => {
  // Deadzone + axes[2,3] vs [0,1] fallback check
  assert.strictEqual(readThumbstickAxes({ axes: [0, 0, 0.1, -0.1] }).active, false, "Deadzone must filter <=0.18");
  const touchStick = readThumbstickAxes({ axes: [0, 0, 0.0, -1.0] });
  assert.strictEqual(touchStick.active, true);
  assert.ok(touchStick.y < -0.99, "Must read Oculus Touch axes[2,3]");
  const fallbackStick = readThumbstickAxes({ axes: [0.85, 0.0] });
  assert.strictEqual(fallbackStick.active, true);
  assert.ok(fallbackStick.x > 0.75, "Must support 2-axis fallback");

  const h = createMockHarness("OculusBrowser Quest 3");
  h.ctrl.configureBeforeSession(h.renderer.xr, { referenceSpaceType: "local-floor" });
  const mockSession = { inputSources: [] };
  h.renderer.xr._setSession(mockSession);

  // Set HMD pitched UP +40° while walking forward (must stay horizontal — ZERO vertical flying!)
  h.camera.position.set(0, 1.62, 0);
  h.camera.rotation.set(0.7, 0, 0, "YXZ"); // Looking +40° upward at shikhara!
  h.ctrl.cameraRig.updateMatrixWorld(true);

  const leftWalkForward = [
    { handedness: "left", gamepad: { axes: [0, 0, 0, -1.0], buttons: [] } },
    { handedness: "right", gamepad: { axes: [0, 0, 0, 0], buttons: [] } },
  ];
  mockSession.inputSources = leftWalkForward;

  // Walk ~11.0 m straight West (-X) from East Forecourt (14.2, 0.0525, 0) -> Porch -> Stairs -> Mandapa Hall (~3.2, 1.28, 0)!
  let minY = Infinity;
  let maxY = -Infinity;
  let sawStairStep = false;
  for (let step = 0; step < 190; step++) {
    h.ctrl.updateXrFrame(0.03, mockSession);
    const ry = h.ctrl.cameraRig.position.y;
    if (ry < minY) minY = ry;
    if (ry > maxY) maxY = ry;
    if (ry > 0.25 && ry < 1.15) sawStairStep = true;
  }
  assert.ok(minY >= 0.052, `Walk dipped underground: minY=${minY}`);
  assert.ok(maxY <= 1.29, `Walk flew vertically while looking up: maxY=${maxY}`);
  assert.strictEqual(sawStairStep, true, "Walk did not traverse East Entrance stairs smoothly");
  assert.ok(h.ctrl.cameraRig.position.x < 6.5, `Walk did not reach Mandapa Hall interior (x=${h.ctrl.cameraRig.position.x})`);
  assert.ok(Math.abs(h.ctrl.cameraRig.position.y - 1.28) < 1e-4, `Expected Hall floor y=1.28, got ${h.ctrl.cameraRig.position.y}`);

  // Test collision: SE chamfer cliff & east cliff edge & solid Mandapa wall MUST be blocked!
  assert.strictEqual(h.engine._floorHeightAt(21.5, 0.0), null, "East retaining cliff drop (x=21.5) must be blocked");
  assert.strictEqual(h.engine._floorHeightAt(16.5, 6.2), null, "SE chamfer cliff drop (16.5, 6.2) must be blocked");
  assert.strictEqual(h.engine._floorHeightAt(3.0, 4.6), null, "Solid Mandapa South exterior wall must be blocked");
  assert.strictEqual(h.engine._floorHeightAt(10.57, 1.31), null, "Porch Pillar P3 must be blocked");
  assert.strictEqual(h.engine._floorHeightAt(0.6, -0.6), null, "1934 ASI conservation pier must be blocked");

  // Test ±30° Snap Turn single-trigger latch + head-centered rotation!
  h.ctrl.resetVrPosition();
  h.camera.position.set(0.45, 1.62, -0.35); // User stepped off rig origin in room-scale!
  h.ctrl.cameraRig.updateMatrixWorld(true);
  const headBeforeTurn = h.camera.getWorldPosition(new THREE.Vector3());
  const yawBeforeTurn = h.ctrl.cameraRig.rotation.y;

  // Hold right stick right (+0.9) for 10 frames -> must snap turn ONCE by -30°!
  mockSession.inputSources = [
    { handedness: "right", gamepad: { axes: [0, 0, 0.9, 0], buttons: [] } },
  ];
  for (let i = 0; i < 10; i++) h.ctrl.updateXrFrame(0.016, mockSession);
  const delta1 = h.ctrl.cameraRig.rotation.y - yawBeforeTurn;
  assert.ok(Math.abs(delta1 + Math.PI / 6) < 1e-5, `Expected single -30° snap turn, got ${(delta1 * 180 / Math.PI).toFixed(2)}°`);
  const headAfterTurn = h.camera.getWorldPosition(new THREE.Vector3());
  assert.ok(
    Math.hypot(headAfterTurn.x - headBeforeTurn.x, headAfterTurn.z - headBeforeTurn.z) < 1e-5,
    "Snap turn swung displaced head instead of pivoting around HMD XZ!"
  );

  // Release stick -> clears latch -> second push turns another -30°
  mockSession.inputSources = [{ handedness: "right", gamepad: { axes: [0, 0, 0.0, 0], buttons: [] } }];
  h.ctrl.updateXrFrame(0.016, mockSession);
  mockSession.inputSources = [{ handedness: "right", gamepad: { axes: [0, 0, 0.9, 0], buttons: [] } }];
  h.ctrl.updateXrFrame(0.016, mockSession);
  assert.ok(Math.abs(h.ctrl.cameraRig.rotation.y - (yawBeforeTurn - Math.PI / 3)) < 1e-5, "Second snap turn failed after neutral release");

  // Test Parabolic Arc Teleportation (valid courtyard hit vs blocked off-cliff aim)
  const arcPts = new Float32Array(28 * 3);
  const goodHit = sampleTeleportArc(
    new THREE.Vector3(14.2, 1.15, 0.0),
    new THREE.Vector3(-0.92, 0.22, 0.0).normalize(),
    h.engine._floorHeightAt,
    arcPts
  );
  assert.ok(goodHit && Math.abs(goodHit.y - 0.0525) < 0.01, `Expected valid courtyard arc landing, got ${JSON.stringify(goodHit)}`);

  const cliffHit = sampleTeleportArc(
    new THREE.Vector3(17.5, 1.15, 0.0),
    new THREE.Vector3(0.95, 0.25, 0.0).normalize(), // Aiming East over the 12m cliff!
    h.engine._floorHeightAt,
    arcPts
  );
  assert.strictEqual(cliffHit, null, `Off-cliff teleport must be rejected, got ${JSON.stringify(cliffHit)}`);

  // Execute teleport compensating HMD offset so world head lands exactly on target (11.5, 0.0)
  const tpOk = h.ctrl.teleportTo(11.5, 0.0);
  assert.strictEqual(tpOk, true);
  h.ctrl.cameraRig.updateMatrixWorld(true);
  const headAfterTp = h.camera.getWorldPosition(new THREE.Vector3());
  assert.ok(Math.hypot(headAfterTp.x - 11.5, headAfterTp.z - 0.0) < 1e-5, "Teleport did not compensate HMD room-scale XZ offset");
  assert.ok(Math.abs(h.ctrl.cameraRig.position.y - 0.0525) < 1e-5);

  // Controller A/B/Y buttons (edge-triggered)
  mockSession.inputSources = [
    { handedness: "right", gamepad: { axes: [0, 0, 0, 0], buttons: [{}, {}, {}, {}, { pressed: true }, { pressed: false }] } },
    { handedness: "left", gamepad: { axes: [0, 0, 0, 0], buttons: [{}, {}, {}, {}, { pressed: false }, { pressed: true }] } },
  ];
  h.ctrl.updateXrFrame(0.016, mockSession);
  h.ctrl.updateXrFrame(0.016, mockSession); // Held -> must NOT double-fire
  assert.strictEqual(h.ctrl.currentViewpointIdx, 1, "A button should advance viewpoint once");
  assert.strictEqual(h.budgetCalls.timelineToggles, 1, "Y button should toggle timeline once");

  return `Walked Forecourt->Stairs->Hall (y: 0.0525->1.28), blocked cliff/walls/pillars, head-centered ±30° turn & arc teleport verified`;
});

// 5. Source & Cache-Bust Consistency Regression Guards
runCheck("Tracked origin stays anchored across head translation and five restarts",()=>{
 const h=createMockHarness("OculusBrowser Quest 2");
 for(let i=0;i<5;i++){
  h.ctrl.configureBeforeSession(h.renderer.xr,{referenceSpaceType:"local-floor"});
  h.renderer.xr._setSession({inputSources:[]});
  const space={};h.renderer.xr.getReferenceSpace=()=>space;
  const pos=new THREE.Vector3(.55,i%2?0:1.68,-.82);
  const frame={getViewerPose:()=>({transform:{position:pos,orientation:new THREE.Quaternion()}})};
  h.ctrl.alignTrackedOrigin(frame);
  const rig=h.ctrl.cameraRig;
  rig.updateMatrixWorld(true);
  const head=rig.localToWorld(pos.clone());
  assert.ok(Math.abs(head.x-h.engine.playerPos.x)<.001 && Math.abs(head.z-h.engine.playerPos.z)<.001);
  assert.ok(head.y-h.engine.playerPos.y>1.5);
  const origin=rig.position.clone();pos.x+=.4;h.ctrl.alignTrackedOrigin(frame);
  assert.ok(origin.equals(rig.position));
  h.renderer.xr._setSession(null);
 }
 return "5 cycles";
});
runCheck("5. Source-level XR guards & ?v=v30d cache-bust consistency (mesh_worker v11e preserved)", () => {
  const scene3d = fs.readFileSync(path.join(PUBLIC_DIR, "js", "scene3d.js"), "utf8");
  const appJs = fs.readFileSync(path.join(PUBLIC_DIR, "js", "app.js"), "utf8");
  const audioJs = fs.readFileSync(path.join(PUBLIC_DIR, "js", "audio_xr.js"), "utf8");
  const staticAdapter = fs.readFileSync(path.join(PUBLIC_DIR, "js", "static_api_adapter.js"), "utf8");
  const indexHtml = fs.readFileSync(path.join(PUBLIC_DIR, "index.html"), "utf8");

  for (const [name, src] of [
    ["index.html", indexHtml],
    ["app.js", appJs],
    ["scene3d.js", scene3d],
    ["static_api_adapter.js", staticAdapter],
  ]) {
    assert.strictEqual((src.match(/\?v=v15/g) || []).length, 0, `${name} still has stale ?v=v15 tag`);
    assert.strictEqual((src.match(/\?v=v14/g) || []).length, 0, `${name} still has stale ?v=v14 tag`);
  }
  assert.ok(scene3d.includes('/js/mesh_worker.js?v=v11e'), "mesh_worker.js?v=v11e must be preserved");
  assert.ok(scene3d.includes("this.jaliSunSpot.castShadow = !this.questProfile.leanStereo;"), "Quest 2 must reuse the pre-XR light configuration");
  assert.ok(indexHtml.includes("app.js?v=v30d") && appJs.includes("scene3d.js?v=v30d"));
  assert.ok(scene3d.includes('const ASSET_VER = "v17"'), "ASSET_VER must be v17");
  assert.ok(scene3d.includes("disposeDesktopDetailForXr"), "Missing XR disposal hook");
  assert.ok(scene3d.includes("webglcontextlost"), "Missing webglcontextlost handler");
  assert.ok(scene3d.includes("if (this.renderer?.xr?.isPresenting) return;"), "Missing resize/keydown XR guard");
  assert.ok(audioJs.includes("camera.getWorldPosition"), "audio_xr.js must use world-space camera position");
  assert.ok(indexHtml.includes('id="btn-vr-reset-pos"') && indexHtml.includes('id="btn-vr-cycle-view"'), "Missing VR reset/cycle buttons in Modal 5");
  assert.ok(appJs.includes("onXrSessionChange") && appJs.includes("resetVrPosition"), "Missing app.js XR hooks");

  return "All ?v=v30d tags consistent, mesh_worker.js?v=v11e preserved, all XR safety guards present";
});

const {renderOrbit}=await import(pathToFileURL(path.join(PUBLIC_DIR,'js','orbit_lod.js')).href);
runCheck("Quest 2 stereo load and restoration on failed submission",()=>{
  const high=new THREE.BoxGeometry(),low=new THREE.PlaneGeometry();
  high.computeBoundingSphere();
  const source=new THREE.MeshStandardMaterial();
  const make=()=>{const m=new THREE.Mesh(high,source);m.userData.orbitLod={high,low};return m;};
  const temple=make(),hill=make(),cover=make();
  cover.userData.cover=true;cover.count=100;
  const engine={questProfile:detectQuestDevice("OculusBrowser Quest 2"),playerPos:new THREE.Vector3(),_xrCostly:true,
    renderer:{xr:{isPresenting:true},shadowMap:{enabled:true},render(){
      assert.equal(temple.geometry,low);assert.equal(hill.geometry,low);assert.equal(cover.count,0);
      assert.ok(temple.material.isMeshLambertMaterial);assert.equal(this.shadowMap.enabled,false);
      throw Error("intentional loss");
    }},_v2ArchComponents:new Map([["wall",{mesh:temple}]]),
    _v2EnvItems:new Map([["hill-a",{meshes:[hill],instancedGroups:[{imesh:cover}]}]])};
  assert.throws(()=>renderOrbit(engine),/intentional loss/);
  assert.equal(temple.geometry,high);assert.equal(hill.geometry,high);assert.equal(temple.material,source);
  assert.equal(cover.count,100);assert.equal(engine.renderer.shadowMap.enabled,true);
  assert.ok(detectQuestDevice("OculusBrowser").leanStereo);
  assert.equal(detectQuestDevice("Quest 3").leanStereo,false);
  engine._xrCostly=false;
  engine.renderer.render=()=>assert.equal(temple.geometry,high);
  renderOrbit(engine);
  engine.renderer.xr.isPresenting=false;
  engine.camera={position:new THREE.Vector3()};
  engine._inMotion=true;
  engine.renderer.render=()=>assert.equal(temple.geometry,low);
  renderOrbit(engine);
  engine._inMotion=false;
  engine.renderer.render=()=>assert.ok(temple.material.isMeshLambertMaterial);
  renderOrbit(engine);
  return "reduced hills, cover, lighting and near geometry; restored after throw";
});
const failed = results.filter((r) => !r.ok);
console.log(`\nQuest WebXR QA Summary: ${results.length - failed.length}/${results.length} checks passed.`);
if (failed.length > 0) process.exit(1);
