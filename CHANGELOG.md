# Changelog — Maladevi Temple High-Precision Reconstruction & Historical Evolution

All notable project milestones, audits, backups, and stage-gated changes are documented in this file.

---

## [Stage 4 Local WebXR VR Fixes — 2026-12-05] Meta Quest 2 & Quest 3 WebXR Fixes (`?v=v16`)

**Status:** `AWAITING_APPROVAL` *(Strictly local inside `sites/maladevi-research-xr/`; `hostinger-dist/` untouched; zero remote deployment; on-device physical Meta Quest 2 & Quest 3 headset validation remains pending user headset testing)*

### Fixed Locally (`sites/maladevi-research-xr/`, `?v=v16`)
- **Added `public/js/webxr_quest_controller.js` & `scripts/verify_webxr_quest.mjs`** and updated `public/js/{scene3d,audio_xr,app,static_api_adapter}.js` & `public/index.html` (cache-busted cleanly to `?v=v16`, preserving `mesh_worker.js?v=v11e`):
  1. **Head-Pose & `cameraRig` Decoupling:** Parented `camera` + `getController(0/1)` + `getControllerGrip(0/1)` under a dedicated `cameraRig` (`THREE.Group`), disabling `OrbitControls`/transitions/resize/2D-DOM-projection/gaze/telemetry on `sessionstart`, keeping `cameraRig` strictly at identity outside XR (`!active`), reading world-space pose from `this.camera` (child of `cameraRig`) rather than detached `cameraXR`, and cleanly restoring desktop pose & pre-VR DPR on `sessionend`.
  2. **Above-Ground VR Spawn & Reference Space:** Configured `setReferenceSpaceType("local-floor")` before `setSession` (`local` fallback adds `+1.60 m` rig Y), replaced underground `(0,0,0)` / `(17.2, -0.40, 2.2)` spawn with verified unobstructed East Forecourt `(14.2, 0.0525, 0.0)` facing `-X`, preserved walkable Hall/Porch spawns when entering VR from Walk mode, and added **Reset VR Position** (`#btn-vr-reset-pos` / `B`/`X`) & **Cycle VR Viewpoint** (`#btn-vr-cycle-view` / `A`) across `5` verified viewpoints.
  3. **Quest 2/3 Performance & OOM Crash Protection:** Added `detectQuestDevice` (`workerCount=1`, `antialias: false`, low default quality), `setFoveation(1.0)`, `setFramebufferScaleFactor(0.72 Q2 / 0.82 Q3)`, `!isPresenting`-guarded `setPixelRatio(1)`, hard-disabling & explicit GPU disposal of desktop `detail-v11e` hero packs / `lod0/instanced` / duplicate hidden `lod2Group` / `pointclouds` (`disposeDesktopDetailForXr()` + `workerPool.recycle(1)`), static `512/1024` shadows, zero per-frame allocations in XR loop, and `webglcontextlost` handling.
  4. **Dual-Controller VR Walk, Snap Turn & Arc Teleport:** Implemented Oculus Touch `axes[2,3]` (`[0,1]` fallback, `0.18` deadzone) left-stick head-yaw-aligned horizontal walk with stair climbing (`0.0525 → 1.28 m`), wall/pillar/1934-ASI-pier collision & SE chamfer cliff boundary guard, right-stick head-centered `±30°` latched snap turn, and 28-segment parabolic arc teleportation with HMD XZ offset compensation.

### Verification Passed (`#92`, `#93`, `#94`)
- `node --check`: **`18/18` PASS**; `verify_timeline_continuity.mjs`: **`8/8` PASS**; `verify_webxr_quest.mjs`: **`5/5` PASS** (50 HMD frames `0.0000 m` rig drift w/ detached `ArrayCamera` mock, `local-floor` vs `local`, Q2/Q3 budget & disposal, walk/stairs/collision/snap-turn/arc-teleport, Walk→VR preservation, desktop `!active` rig identity, `?v=v16` guards).
- Live desktop browser regression QA on `http://localhost:8788/?v=v16`: **PASSED** (`0` console errors, `0` HTTP 4xx/5xx, `120 FPS`, all desktop & Stage 4 `?v=v15` features intact).
- **Pending On-Device Validation:** Physical Meta Quest 2 & Quest 3 headset testing (stereo framerate, VRAM stability, and Touch controller feel) remains pending real-headset user verification.

---

## [Stage 4 Local Web Integration — 2026-11-27] Website Stage 4 Timeline & 150s HD Video Integration (`?v=v15`)

**Status:** `AWAITING_APPROVAL` *(Strictly local inside `sites/maladevi-research-xr/`; `hostinger-dist/` untouched; zero remote deployment; Stage 4 final approval remains `PENDING` explicit user sign-off)*

### Added & Integrated Locally (`sites/maladevi-research-xr/`, `?v=v15`)
- **Stage 4 1080p HD Video & 9-Phase Metadata:**
  - `public/assets/videos/maladevi-stage4-evolution-1080p.mp4` (`191,445,306 B` / `182.58 MiB`, byte-exact copy of Stage 4 master MP4, SHA-256 `31d61e915f5521cef5e51fd9b756a64cfef6796b685a587c78c12fe298eff421`).
  - `public/assets/timeline-v2/stage4-evolution-data.json` (`18,845 B`, compact 9-phase `00:00–02:30` metadata built from `simulations/`).
- **Local Server & HTTP Byte-Range Support (`server/server.mjs`, `public/js/static_api_adapter.js`):**
  - Added `"stage4-evolution"` to `VIDEO_MAP` and static bootstrap while preserving all `5` existing videos, `9` POIs, and `21` epochs.
  - Upgraded `serveFileWithCdnAndRange` for full HTTP `206 Partial Content` (bounded, open-ended, suffix ranges + `416` + `HEAD`) across both MP4 routes and all `7/7` `detail-v11e-00..06.bin` bundles.
- **3D Phase 7 Monsoon Rain & Interactive `150s HD Film` UI (`public/index.html`, `public/styles.css`, `public/js/{timeline_engine,scene3d,app}.js`):**
  - Added C1-smooth deterministic `monsoonRain` track across Phase 7 (`720`-line lightweight `THREE.LineSegments` rain streaks + wet sandstone sheen + overcast sky modulation in default daylight `sun`/`clear`).
  - Added `150s HD Film` (`#modal-stage4-film`) modal with `9` clickable historical phase chapters (`00:00–02:25`), bidirectional `Sync 3D View to Video` (`#chk-stage4-sync-3d`), `0.5×–2×` playback speed, `Match 3D Era` / `Explore in 3D`, bilingual EN/HI provenance badges, atomic `#btn-stage4-restart` / `#btn-stage4-play` lifecycle sync (`#82`), and consistent `?v=v15` cache-busting (preserving `mesh_worker.js?v=v11e`).

### Verification Passed (`#80`, `#82`, `#83`)
- **Static, Server & Continuity QA (`@verifier` `#80`):** `node --check` `14/14` PASS; `verify_timeline_continuity.mjs` **`8/8` PASS**; live `server/server.mjs` HTTP `200`/`HEAD`/`206`/`416` probe PASS across both Stage 4 MP4 routes, all `7/7` `detail-v11e-00..06.bin` bundles, orbiting loader assets, and CDN models; `hostinger-dist/`, `.blend`, and all backups untouched.
- **Live End-to-End Desktop Browser QA (`http://localhost:8788/?v=v15`, `#83`):** **PASSED** — clean startup & orbiting loader dismissal, `0` console errors, `0` HTTP 4xx/5xx errors, all existing views/`detail-v11e` packs/modals/modes intact, Stage 4 9-phase 3D timeline + Phase 7 monsoon rain/jungle + forward/backward scrubbing verified, and `150s HD Film` modal + 3D sync + `#btn-stage4-restart` fix verified.

---

## [Stage 4 — 2026-11-26] Final 1080p 24 FPS 150s Historical Evolution Video, Local Interactive Web Timeline Fixes & Verified Backup Complete

**Status:** `AWAITING_APPROVAL` *(Independent QA PASS `#57`, `#61`, `#68`; strictly awaiting explicit user approval before any publishing, Hostinger deployment, 4K production, or distribution)*  
**Stage 1+3 Direct Approval Timestamp (UTC):** `2026-11-25T21:08:49Z` (`2026-11-26T02:38:49+05:30`)  
**Stage 4 Completion Timestamp (UTC):** `2026-11-26T05:17:18Z` (`2026-11-26T10:47:18+05:30`)

### Final Full-HD Production Video & 3,600-Frame Render Sequence (`#67`, `#68`)
- **Final MP4 (`renders/stage_4_1080p/Maladevi_Temple_Historical_Evolution_1080p_24fps.mp4`):**
  - `191,445,306 B` (`182.58 MiB`), SHA-256 `31d61e915f5521cef5e51fd9b756a64cfef6796b685a587c78c12fe298eff421`.
  - Verified `1920×1080` (`16:9` progressive), exact `24/1 FPS`, exact `150.000000 s` (`3,600` frames), `H.264 High L4.1` (`libx264`, `yuv420p`, `bt709`), `10.21 Mbps` actual VBR under `-b:v 25M -maxrate 30M -bufsize 50M` cap, `+faststart` (`moov` before `mdat`), `0` audio streams (`-an`), `47.58 s` encode, `0` decode errors (`ffmpeg -xerror`), `0` black frames, and `9/9` minimal bottom-left architectural phase captions verified.
- **3,600-Frame PNG Sequence (`renders/stage_4_1080p/frames/frame_0001..3600.png`):**
  - `3,600/3,600` valid `1920×1080` 8-bit RGB PNGs totaling `10,645,777,715 B` (`10.646 GB` / `9.915 GiB`; `0` missing/corrupt, `0` adjacent size jumps `>8%` across all `3,599` pairs).
  - Rendered across `20/20` persistent-session Eevee GPU batches (`180f/batch`, `attempt=1`, `returncode=0`, `0` retries, `0` OOMs) in **`419.34 min` (`6.99 hr`)** — **`6.989 s/frame`** overall avg (Peak VRAM `3,872 MB`, Peak GPU Temp `87.0°C` w/ auto-cooldown, Peak Blender WS `11,502.4 MB`).

### Continuous 9-Phase Timeline Built in Canonical `.blend` (`scripts/stage4/`, `simulations/`)
- Rebuilt cleanly from `backups/stage_1_3_upgraded_2026-11-26/blender_upgraded_backup.zip` (`save_version = 0`, strictly `1` `.blend*` file in working tree, `0` `.blend1`): `1,024,193,584 B` (`976.75 MiB`), SHA-256 `3cd0b2cf82ed84fb9e369f147aa922264e549ce17f330a2009ecf14191610f08`, `4,384` Blender 5.2 slotted actions, fresh-reopen verified in `4.617 s`.
- **`scripts/stage4/mod_03_construction_and_carving.py` (Phases 1–5, Frames `1–2,160`):** Fixed master camera `CAM_Stage4_Architectural_Master` `(37.5, -40.5, 24.8) → (1.2, -0.8, 2.2)` `31.5 mm`, excavating hillside overburden (`2,914` tris), `24` bastion-overlapping site shrubs cleared, flat-capped horizontal Z-band bastion/terrace/plinth rise, `7` shape-keyed foreground carved workpieces (`Basis→Squared→Carved`) with bamboo scaffolding/hoists/haulage ramp, bottom-to-top assembly of `3,702` temple objects, verified `f1921` rest invariant (`3,704/3,704`, `0` staging leaks), and `simulations/construction/construction_schedule.json`.
- **`scripts/stage4/mod_04_ageing_rain_physics.py` (Phases 6–9, Frames `2,161–3,600`):** Asynchronous per-stone weathering (`±0.16` phase offset), `3` GPU monsoon rain layers (`7,200` tris) + `6` wet puddles + overcast sun modulation, `504` staggered botanicals/roots/vines, `3` pre-baked deterministic gravity/bounce collapse waves (`64` falling blocks, `g=9.81 m/s²`, revealing solid dry-laid core slabs), smooth jungle clearance & `20` chronological 1934–2026 conservation fixtures, plus `simulations/ageing/weathering_curves.json` & `simulations/stone_deterioration/collapse_trajectories.json`.
- **`scripts/stage4/run_stage4_build_and_render.py`:** Orchestrator, `10`-keyframe pre-flight suite (`renders/stage_4_1080p/keyframes_check/`, QA PASS `#61`), resumable batch renderer, `ffmpeg` encoder, and logs (`logs/stage_4_{build,preflight,render_progress,encode}_report.json` + `logs/stage_4_render.log`).

### Interactive Web Timeline Continuity Upgrade — All 10 Root Causes Fixed Locally (`#56`, `#57`)
- Updated `sites/maladevi-research-xr/public/js/{environment_shaders,timeline_engine,scene3d,cinematic_director,app}.js` and `public/assets/timeline-v2/environment/manifest.json`, and added regression test `sites/maladevi-research-xr/scripts/verify_timeline_continuity.mjs` (strictly local; `hostinger-dist/` untouched; zero remote deploy).
- Independent `@verifier` QA PASS (`#57`): `7/7` continuity checks, `13/13` real `ShaderLib.standard` GLSL shader compiles (`0` errors), `0` mismatches across `16` non-monotonic random jumps, `max C1 fd-delta = 0.0000` across all `8` cinematic chapter boundaries.

### Added (Final Validation Report & Verified Stage 4 Backup Snapshot)
- `reports/STAGE_4_VALIDATION_REPORT.md` (complete final Stage 4 & web timeline validation report).
- **Verified Stage 4 Backup (`backups/stage_4_final_2026-11-26/`, `1.025 GB`, `OVERALL STATUS: PASS`, `C:` `21.735 GB` free; Stage 0 & Stage 1+3 backups verified intact):**
  - `blender_stage4_animated_backup.zip` (`1,024,193,856 B`, `ZIP_STORED`, `1/1` PASS, Zip SHA-256 `22d58df31ea5654f8610034f1858418407d92a1c94642b0b5b9c7bcefc360fec`).
  - `stage4_scripts_sims_web_backup.zip` (`301,936 B`, `ZIP_DEFLATED(6)`, `23/23` PASS, Zip SHA-256 `66b33f04230bebc94fc9c94900da72c31d6e1f7b139fc3af2a6d3f29f1d615d0`).
  - `BACKUP_MANIFEST.json` (`19,968 B`, SHA-256 `ca0849e7ef730198234be6b9f92bdfb164895d660a7ae2cce95e4d14b6ed84b3`).

---

## [Stage 1+3 Direct — 2026-11-25/26] Canonical Blender Master Structural/VRAM Upgrade, 3-Period 1080p All-Sides Validation & Verified Post-Upgrade Backup

**Status:** `APPROVED` (`2026-11-25T21:08:49Z`, independent QA PASS `#45`)  
- Upgraded canonical `.blend` from `2,303,379,630 B` (`211.18M` visible + `194.08M` hidden tris) → `1,017,985,632 B` (`63.79M`/`59.45M`/`59.29M` visible tris, `94,084` hidden tris, `1,785.4 MB` RGBA8 textures; SHA-256 `702550749aa3a15877d585ac70ee14404f1e932a33fd1b379bfaf4cffd8ee13b`), lifting 1080p Eevee speed **6.6×** (`50.65 → 7.63 s/frame`).
- Fixed rear floating plinth gap, built two-tiered battered dry-stone bastion (`15.85 m` drop) on reconciled 4 km Gyaraspur DEM, flushed West/SW bedrock, rebuilt era-accurate East & NE staircases, built 3 persistent historical periods (`Complete`, `Destroyed & Jungle`, `Current 2026`), indexed `359` real 2026 photos (`reports/real_2026_reference_index.csv`), rendered `16` verified `1920×1080` all-sides PNGs (`renders/stage_1_3_all_sides_1080p/`), and archived verified backup under `backups/stage_1_3_upgraded_2026-11-26/`.

---

## [Stage 0 — 2026-11-25] Inspection, Verified Pre-Upgrade Backup, GPU Benchmark & Governance Setup

**Status:** `APPROVED` (`2026-11-25T18:50:59Z`, independent QA PASS `#16`)  
- Zero existing files modified; verified pre-upgrade backup (`backups/stage_0_pre_upgrade_2026-11-25/`, `2.558 GB`, `2,088/2,088` archive members + `738`-file `18.186 GB` media manifest, original `v57` SHA-256 `3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083`), verified workstation (`RTX 3050 4 GB VRAM`, `Blender 5.2.1 LTS`), executed 20-frame Eevee GPU benchmark (`renders/stage_0_benchmark/`), and authored `reports/STAGE_0_ASSESSMENT.md`, `APPROVALS.md`, `CHANGELOG.md`, and `PROJECT_STATUS.md`.
