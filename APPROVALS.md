# Stage Approval Gate Ledger — Maladevi Temple Reconstruction & Historical Evolution

> **STRICT GOVERNANCE RULE (NON-NEGOTIABLE):**  
> No stage or external release action may begin until the immediately preceding stage is explicitly approved by the **USER** and recorded below with an approval timestamp.  
> **Silence, passage of time, completion of deliverables, or automated QA (`@verifier`) PASS NEVER counts as user approval.**

---

## Master Stage Gate Summary

| Stage | Scope | Stage Status | Approval Status | Approval Timestamp | Next Permitted Action |
|---|---|---|---|---|---|
| **Stage 0** | Inspection, Verified Backup, Hardware/GPU Benchmark & Implementation Plan | **`APPROVED`** | **`APPROVED`** | `2026-11-25T18:50:59Z` (`2026-11-26T00:20:59+05:30`) | Completed; proceeded to `Stage 1+3 Direct` per explicit user directive |
| **Stage 1+3 Direct** | Canonical Blender Master Structural/4 GB VRAM Upgrade, Photo-Accurate Dual Staircases, 3 Persistent Historical States & Direct `1920×1080` All-Sides Validation Renders (`Complete`, `Destroyed/Jungle`, `Current 2026`) | **`APPROVED`** | **`APPROVED`** | `2026-11-25T21:08:49Z` (`2026-11-26T02:38:49+05:30`) | Completed & approved; proceeded directly to `Stage 4` video production per explicit user directive |
| **Stage 1 (Video)** | `640×360` `12 FPS` `150 s` (`1,800`-Frame) Preview Video | `DEFERRED_BY_USER` | `SKIPPED_BY_USER` | `N/A` | Skipped per explicit user direction (`2026-11-25T18:50:59Z` & `2026-11-25T21:08:49Z`) |
| **Stage 2 (Preview Video)** | `854×480` `24 FPS` `150 s` Preview Video *(Note: all 10 local Interactive Web Timeline continuity fixes were completed & QA-verified alongside Stage 4)* | `DEFERRED_BY_USER` | `SKIPPED_BY_USER` | `N/A` | Preview video skipped; local web timeline fixes bundled into Stage 4 approval gate below |
| **Stage 4 — Final 1080p Video & Local Web Timeline Fixes** *(Current Gate)* | Final `1920×1080` `24 FPS` `150.00 s` (`3,600`-Frame) Continuous Historical Evolution Video (`Maladevi_Temple_Historical_Evolution_1080p_24fps.mp4`), `3,600`-frame PNG sequence, all `10` local Interactive Web Timeline smoothness fixes & verified Stage 4 backup snapshot | **`AWAITING_APPROVAL`** | **`PENDING`** | `N/A` | **Await explicit user approval of final Stage 4 video and local web timeline fixes** *(no publishing, Hostinger deployment, 4K production, frame pruning, or distribution until explicitly approved)* |

---

## Stage 0 — Detailed Approval Block

- **Stage:** `Stage 0 — Inspection, Verified Backup, Hardware/GPU Benchmark & Implementation Plan`
- **Stage Status:** `APPROVED`
- **Completion Timestamp (UTC):** `2026-11-25T17:55:00Z`
- **Independent QA Verdict (`@verifier` `#16`):** `PASS` — 0 existing project files modified, moved, or deleted; 0 loose duplicate `.blend` files; pre-upgrade `v57` SHA-256 verified (`3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083`); all `3` ZIPs (`2,088/2,088` members), `738`-file media manifest, `3` JSON logs, and `20/20` PNGs verified.
- **Stage 0 Output File Paths:** `reports/STAGE_0_ASSESSMENT.md`, `scripts/stage0_inspect_and_benchmark.py`, `logs/{hardware_verification,blender_inspection,stage_0_benchmark}.json`, `backups/stage_0_pre_upgrade_2026-11-25/` (intact), `renders/stage_0_benchmark/` (`20` PNGs).
- **User Decisions Confirmed (`2026-11-25T18:50:59Z` — All 4 Recommended Settings Approved):** (1) Single canonical working `.blend` (`save_version = 0`) + verified ZIP snapshots in `backups/`; (2) Photo-accurate East/NE dual staircases separated by era; (3) 4 GB VRAM hotspot optimization preserving 100% unique carvings; (4) `C:` batch-pruning / `> 20 GB` headroom discipline.
- **Approval Status:** `APPROVED`
- **Approval Timestamp:** `2026-11-25T18:50:59Z` (`2026-11-26T00:20:59+05:30`)
- **Next Permitted Stage:** `Stage 1+3 Direct`

---

## Stage 1+3 Direct — Detailed Approval Block

- **Stage:** `Stage 1+3 Direct: Blender Master Upgrade & 3-Period 1080p All-Sides Validation`
- **Stage Status:** **`APPROVED`**
- **Completion Timestamp (UTC):** `2026-11-25T20:13:00Z` (`2026-11-26T01:43:00+05:30`)
- **Independent QA Verdict (`@verifier` `#45`):** **`PASS`** — Strictly `1` `.blend` (`0` `.blend1`, SHA-256 `702550749aa3a15877d585ac70ee14404f1e932a33fd1b379bfaf4cffd8ee13b`), Stage 0 backup untouched, Stage 1+3 backup PASS (`backups/stage_1_3_upgraded_2026-11-26/`), all `16/16` `1920×1080` PNGs (`renders/stage_1_3_all_sides_1080p/`) visually verified.
- **User Feedback / Approval Directive:** `"proceed with sytage 4 render now video"` / `"do iy now"`
- **Approval Status:** **`APPROVED`**
- **Approval Timestamp:** **`2026-11-25T21:08:49Z`** (`2026-11-26T02:38:49+05:30`)
- **Next Permitted Stage:** **`Stage 4 — Final 1080p 24 FPS 150s Historical Evolution Video Production`**

---

## Stage 4 — Final 1080p Video & Local Web Timeline Fixes (Current Gate)

- **Stage:** `Stage 4 — Final 1080p 24 FPS 150s Historical Evolution Video Production & Local Interactive Web Timeline Fixes`
- **Stage Status:** **`AWAITING_APPROVAL`**
- **Started Timestamp (UTC):** `2026-11-25T21:11:47Z` (`2026-11-26T02:41:47+05:30`)
- **Completion Timestamp (UTC):** `2026-11-26T05:17:18Z` (`2026-11-26T10:47:18+05:30`)
- **Independent QA Verdicts:**
  - Interactive Web Timeline Fixes (`@verifier` `#57`): **`PASS`** (`7/7` continuity checks, `13/13` GLSL shader compiles, `0` random-jump mismatches across `16` non-monotonic jumps, `max C1 fd-delta = 0.0000`, strictly local — `hostinger-dist/` untouched, zero remote deploy).
  - Stage 4 10-Keyframe Pre-Flight QA (`@verifier` `#61`): **`PASS`** (`10/10` keyframes visually & technically verified, `f1921` rest invariant `3,704/3,704`, `0` staging leaks).
  - Stage 4 Final Video & 3,600-Frame QA (`@verifier` `#68`): **`PASS`** (`ffprobe` + `ffmpeg -xerror` + `blackdetect` = `0` errors / `0` black frames, `9/9` phase captions verified, `3,600/3,600` valid PNGs, `0` adjacent size jumps `>8%`, `14` final visuals inspected).
- **Stage 4 & Local Web Timeline Output File Paths:**
  - **Final Production Video (MP4):**
    - `renders/stage_4_1080p/Maladevi_Temple_Historical_Evolution_1080p_24fps.mp4` (`191,445,306 B` / `182.58 MiB`, `1920×1080`, `24 FPS`, `150.00 s`, `3,600` frames, `H.264 High L4.1`, `10.21 Mbps` VBR under `25M/30M` cap, `+faststart`, `-an`, SHA-256 `31d61e915f5521cef5e51fd9b756a64cfef6796b685a587c78c12fe298eff421`)
  - **Rendered 3,600-Frame PNG Sequence & 10 Pre-Flight Keyframes:**
    - `renders/stage_4_1080p/frames/frame_0001.png` .. `frame_3600.png` (`3,600/3,600` valid `1920×1080` RGB PNGs, `10,645,777,715 B` / `10.646 GB` / `9.915 GiB`)
    - `renders/stage_4_1080p/keyframes_check/keyframe_f{0001,0360,0640,1080,1620,2040,2420,2900,3250,3600}.png` (`10` PNGs)
  - **Animated Canonical `.blend` Master (Sole `.blend*` in Working Tree; `0` `.blend1`):**
    - `output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend` (`1,024,193,584 B` / `976.75 MiB`, `save_version = 0`, SHA-256 `3cd0b2cf82ed84fb9e369f147aa922264e549ce17f330a2009ecf14191610f08`)
  - **Stage 4 Scripts, Simulations & Logs:**
    - `scripts/stage4/mod_03_construction_and_carving.py`
    - `scripts/stage4/mod_04_ageing_rain_physics.py`
    - `scripts/stage4/run_stage4_build_and_render.py`
    - `simulations/construction/construction_schedule.json`
    - `simulations/ageing/weathering_curves.json`
    - `simulations/stone_deterioration/collapse_trajectories.json`
    - `logs/stage_4_build_report.json`, `logs/stage_4_preflight_report.json`, `logs/stage_4_render_progress.json`, `logs/stage_4_render.log`, `logs/stage_4_encode_report.json`
  - **Local Interactive Web Timeline Fixes (Strictly Local — Zero Remote Deployment):**
    - `sites/maladevi-research-xr/public/js/environment_shaders.js`
    - `sites/maladevi-research-xr/public/js/timeline_engine.js`
    - `sites/maladevi-research-xr/public/js/scene3d.js`
    - `sites/maladevi-research-xr/public/js/cinematic_director.js`
    - `sites/maladevi-research-xr/public/js/app.js`
    - `sites/maladevi-research-xr/public/assets/timeline-v2/environment/manifest.json`
    - `sites/maladevi-research-xr/scripts/verify_timeline_continuity.mjs`
  - **Verified Stage 4 Backup Snapshot (`backups/stage_4_final_2026-11-26/`, `1.025 GB`, `OVERALL STATUS: PASS`, `C:` `21.735 GB` free):**
    - `backups/stage_4_final_2026-11-26/blender_stage4_animated_backup.zip` (`1,024,193,856 B`, `ZIP_STORED`, `1/1` PASS, Zip SHA-256 `22d58df31ea5654f8610034f1858418407d92a1c94642b0b5b9c7bcefc360fec`)
    - `backups/stage_4_final_2026-11-26/stage4_scripts_sims_web_backup.zip` (`301,936 B`, `ZIP_DEFLATED(6)`, `23/23` PASS, Zip SHA-256 `66b33f04230bebc94fc9c94900da72c31d6e1f7b139fc3af2a6d3f29f1d615d0`)
    - `backups/stage_4_final_2026-11-26/BACKUP_MANIFEST.json` (`19,968 B`, SHA-256 `ca0849e7ef730198234be6b9f92bdfb164895d660a7ae2cce95e4d14b6ed84b3`)
  - **Validation & Governance Reports:**
    - `reports/STAGE_4_VALIDATION_REPORT.md`, `APPROVALS.md`, `CHANGELOG.md`, `PROJECT_STATUS.md`
- **User Feedback / Required Corrections:** `PENDING (awaiting user playback & review of final Stage 4 video and local web timeline fixes)`
- **Approval Status:** **`PENDING`**
- **Approval Timestamp:** `N/A`
- **Next Permitted Action:** **`Await explicit user approval of final Stage 4 video and local web timeline fixes`** *(Strictly no publishing, Hostinger deployment, 4K production, frame pruning, or distribution until explicitly approved by user)*
