# Stage 0 Assessment Report — Maladevi Temple High-Precision Reconstruction & Historical Evolution

**Project Workspace:** `c:\Users\sriva\Documents\ChatGPT\Maladevi`  
**Assessment Date (UTC):** `2026-11-25`  
**Stage 0 Gate Status:** `AWAITING_APPROVAL` *(Read-only inspection, verified backup, and GPU benchmark complete; Stage 1 is strictly locked pending explicit user approval)*  
**Non-Invasive Integrity Guarantee:** **0** existing project files modified, moved, or deleted; **0** loose duplicate `.blend` files created; canonical `v57` `.blend` SHA-256 verified identical before and after every audit, backup, and benchmark run (`3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083`).

---

## 1. Executive Summary

Stage 0 established a complete, cryptographically verified baseline of the Maladevi Temple reconstruction repository, reference archive, Blender master scene, interactive web timeline, and local workstation hardware before making any changes to geometry, materials, shaders, animations, or web code.

### Key Findings at a Glance

| Domain | Verified Stage 0 Finding | Impact on Stages 1–4 |
|---|---|---|
| **GPU / VRAM Reality** | **NVIDIA GeForce RTX 3050 Laptop GPU has `4,096 MB` (4.0 GB) dedicated VRAM** (not 8 GB), Driver `576.02`, `15.41 GiB` usable RAM, `Blender 5.2.1 LTS`. | Hard 4 GB VRAM ceiling. Unoptimized `v57` hits `3,759 MB` VRAM at 1080p Eevee (`50.65 s/frame`) and times out Cycles OptiX BVH build at `180 s`. Geometry/texture hygiene is mandatory in Stage 1. |
| **Storage Headroom (`C:`)** | `35.28 GiB` (`37.88 GB`) at hardware verification / `37.02 GB` (`34.48 GiB`) post-benchmark after writing the `2.558 GB` Stage 0 backup (`43.26 GB` pre-Stage-0). | Tight headroom for 3,600 1080p PNGs (`~10.5–12.0 GB`) + dynamic pagefile. Requires hidden-mesh purge and batch-encode/prune or external drive decision. |
| **Canonical `.blend` Master** | Strictly **1** `.blend` in working tree: `Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend` (`2.145 GiB`, `3,814` visible meshes, **`211.18M` visible tris** + **`194.08M` hidden tris**, **`3,108 MB`** duplicate 8K textures, `0` animations). | Purging hidden tris eliminates `39.8–51.6 GB` pagefile thrashing; optimizing the `124.06M`-tri flower master, `13.40M`-tri lozenges, `14.58M`-tri `05_ESTIMATED_VEGETATION` trees, and `3.11 GB` duplicate 8K textures drops 1080p Eevee from `~50.6 s/f` to `~5–12 s/f` without losing unique carving fidelity. |
| **Rear Floating / Foundation Defects** | Quantitatively & visually confirmed in `s3_02_rear_floating_diag_1080p.png`: **`6.8–7.3 cm` continuous vertical plinth gap** across `50/75` cells, shallow `1.56 m` terrace vs real **~8–10 m two-tiered retaining bastion**, NW cliff pillow-block air tunnel & `Rock33` vertical seam, `3` `IoU = 1.0` coincident duplicate mesh pairs, and `7.13 cm` sanctum pillar air gaps. | Primary Stage 1 structural correction grounded directly in newly inventoried DJI Air 2S rear/bastion drone photos (`DJI_0005/0010/0021/0030/0121/0132`). |
| **Dual Staircase Discrepancies** | **Both staircases diverge from field evidence:** (1) East porch doorway has `4` wide `31.25 cm`-riser cubes penetrating `38 cm` into the plinth (`v57`), whereas real photos (`MG__1847–1848`, Pl. 23) show an exposed carved `udumbara` sill + asymmetric north-1/3 stack of `4` plain stone blocks; (2) NE hillside approach (`27` sawtooth slabs in `v57`) collides straight through cliff blocks at steps 10–13, whereas `DJI_0018/0280/0282` + `ASI IAR 1990–93` show a 3-flight / 2-landing stairway with GI pipe rails. | Must separate present-day documented assemblies from medieval/original interpretive assemblies and confirm East step policy with user before Stage 1. |
| **Abrupt Interactive Timeline** | **10 exact root causes** audited across `scene3d.js`, `timeline_engine.js`, `environment_shaders.js`, `cinematic_director.js`, and `app.js` (null `courseUniforms` on 11 non-stone components, `activeRange`/`retireRange` snap, integer `InstancedMesh.count` popping, binary GLSL `discard`, un-tweened milestone jumps, frozen per-component materials, startup `v13→v2` swap, stale split-screen shadows). | Fully addressable in Stage 2 through persistent element IDs, unified shader uniforms, per-instance matrix easing, tweened transitions, and awaited `v2` bootstrap. |
| **Reference Archive Gap** | **359 newly inventoried real field photographs** (`205` Canon EOS R6 + `154` GPS-verified DJI Air 2S stills, plus `24` drone MP4s & `51` SRTs from `2026-08-29`) in `Real/model photo/` are completely unindexed in `reference-index.csv`. | Must be integrated into `reference-index.csv` in Stage 1 as primary ground truth while keeping all AI-generated appearance targets strictly separated. |
| **Verified Pre-Upgrade Backup** | Complete under `backups/stage_0_pre_upgrade_2026-11-25/`: `3` SHA-256-verified ZIP archives (`2,088/2,088` members PASS, `0` mismatches) + `media_integrity_manifest.json` (`738` immutable media/binary files, `18.186 GB` hashed) + `BACKUP_MANIFEST.json`. | Safe rollback baseline verified; ready for Stage 1 upon user sign-off. |

---

## 2. Existing Project Assessment

### 2.1 Repository Layout, Disk Footprint & Git Governance Baseline

Pre-Stage-0 workspace inspection (`backups/stage_0_pre_upgrade_2026-11-25/BACKUP_MANIFEST.json` and read-only git audit):

- **Git State:** Initialized on unborn branch `master` (`0` commits; `git rev-parse HEAD` exits `128`). Pre-Stage-0 working tree contained `25` untracked top-level entries (`5` directories: `Real/`, `__pycache__/`, `output/`, `sites/`, `tmp/`; `20` files: `AGENTS.md` [`167,120 B`, mtime `2026-11-23 11:17:34 IST`] and `19` root download/catalogue/validation scripts). Note `.git/` occupies `60.32 GB` (`40,135` files) from prior untracked/staged object history and was left completely untouched.
- **Pre-Backup Workspace Folder Sizes:**

| Path | Measured Size | File Count | Role |
|---|---:|---:|---|
| `.git/` | `60,321.27 MB` (`60.32 GB`) | `40,135` | Internal git object store (unborn `master`) |
| `output/` | `53,202.43 MB` (`53.20 GB`) | `52,701` | Blender master (`41.54 GB` subdir incl. `18.98 GB` COLMAP photogrammetry & `14.11 GB` rendered video frame sequences), Quest 3 XR (`5.64 GB`), videos (`3.45 GB`), Hostinger releases (`876.93 MB`), full-res photos (`620.98 MB`), timeline evolution (`446.55 MB`), deep historical research (`252.76 MB`), master reconstruction (`103.53 MB`), Three.js v11 (`46.04 MB`), loading animation (`19.27 MB`) |
| `Real/` | `12,493.54 MB` (`12.49 GB`) | `434` | Primary field survey photography & drone media (`2026-08-29`) |
| `sites/` | `5,670.96 MB` (`5.67 GB`) | `2,710` | `sites/maladevi-research-xr/` (`3.68 GB`) & `sites/maladevi-explore/` (`1.99 GB`) |
| `tmp/` | `28.13 MB` | `98` | Pre-existing temporary workspace artifacts |
| Root scripts & `AGENTS.md` | `0.26 MB` | `20` | Project governance (`AGENTS.md`) + `19` media/catalogue scripts |

- **Key `AGENTS.md` Governance Constraints Audited & Enforced:**
  1. **Single Canonical Working `.blend` (`AGENTS.md` L15–16):** Retain strictly **1** editable working `.blend` in the workspace (`output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend`); set per-process `save_version = 0` before any save so `.blend1` backups are never spawned; keep backups archived inside `backups/` rather than loose duplicate `.blend` files. *(See Section 6.4 User Decision Point #1 for harmonizing this with staged `.blend` filenames.)*
  2. **Coordinate & Scale Conventions (`AGENTS.md` L25–26):** Blender `v57` uses `+X` East (entrance), `+Y` North (rock cliff), `+Z` Up (`1 unit = 1 m`); Three.js web apps use `+X` East, `+Y` Up, `+Z` South (`ThreeJS(x, y, z) = Blender(x, z, -y)`). Horizontal scale derives from *Encyclopaedia of Jaina Studies* (EJS) Vol. 1 p. 95 Fig. 58 (viewer p. 117) graphic-scale digitization (`3.048 / 135 = 0.022578 m/px`) — **not** a laser/total-station survey (`6.35%–6.77%` inter-bay variance vs COLMAP facade checks; heights are photo-estimated).
  3. **Evidence Hierarchy & Misattribution Guards (`AGENTS.md` L11, L24, L28–38, L73):** Published plan & historical study > real photographs > AI-generated appearance targets (appearance-only, never historical/dimensional proof). Keep NW rock-cut `Rock33` layout (`v11d`); mirrored north (`09_OPTIONAL_MIRRORED_NORTH`, `AI-05`) remains disabled/unverified. Exclude known misattributions: EJS viewer p. 121 Figs. 59–60 = Khajuraho Pārśvanātha; Cunningham Pl. XI (`fig02`) = Bajramath/Hindola; Gwalior *Śālabhañjikā* = Hindola Toraṇa; `DJI_0001.SRT` = ~43 km SW off-site (`23.434°N, 77.758°E`); `VID-03`/`VID-05` include Bajramath.
  4. **Active-Job & Publication Safety (`AGENTS.md` L11, L65):** `output/blender-reconstruction/RUNNING-JOBS.json` verified idle (`tool_session_id: null`, prior session `83118` terminal). Do not deploy over shared Hostinger `architure.aurenecosphere.com` root without explicit authorization.

### 2.2 All Seven Existing 3D / Historical Model States Across the Repo

| # | State / Asset Family | Location | Geometry / Asset Profile | Timeline / Historical Coverage |
|---|---|---|---|---|
| **1** | **Canonical Editable Blender Master (`v57`)** | `output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend` | `2,303,379,630 B` (`2.145 GiB`, Zstd-compressed). `4,740` total objs (`3,814` visible MESH, `771` hidden MESH, `74` CAMERA, `8` LIGHT, `73` EMPTY), `75` collection nodes, **`211,179,005` visible tris** (`69.87M` unique across `783` datablocks; `25` instanced) + **`194,077,012` hidden tris**, `437` modifiers (`368` BEVEL, `67` BOOLEAN, `2` SOLIDIFY; `0` viewport/render mismatches), `0` shape keys, `0` actions/NLA, `0` physics caches. | Single provisional restored fresh-sandstone draft (plus disabled `09_OPTIONAL_MIRRORED_NORTH` & `18` withdrawn collections). **No present-day damaged, construction, or deterioration state exists in `.blend`.** |
| **2** | **Legacy Full-Detail Web Export** | `sites/maladevi-explore/` (`full-detail-uncompressed/`, `dist/assets/full/`) | `62` `detail-*.glb` + `temple-00..02.glb` + `site-00.glb` (unreduced & meshopt-packed) + lightweight preview GLBs. | Single static restored state; no timeline. |
| **3** | **Quest 3 Standalone XR Derivative** | `output/quest3-xr/` & `sites/maladevi-research-xr/public/cdn/quest/` | `238` rebatched, zero-area-pruned LOD2 chunks (`2,394,061` tris; `batches-bundle.bin` `36.72 MB`); ARM64 Android APK `Maladevi-Quest3-XR-debug.apk`. | Static restored Quest derivative (also serves as Research XR base LOD2). |
| **4** | **Research XR Tiered `v10b`/`v11c`/`v11d`/`v11e` Packs** | `sites/maladevi-research-xr/public/assets/` & `output/threejs-v11-reconstruction/assets/` | `3` GPU-instanced LOD0 ornament packs (`138.67M` represented tris), `22` hero packs (`15` `v10b` + `7` `v11c` GLB+MXR), `7` byte-range bundles (`detail-v11e-00..06.bin`, `628.20 MB`), `3` COLMAP point clouds (`702,220` pts), `4` architecture + `32` sculpture GLBs in `output/master-reconstruction/`. | Discrete `Evidence` vs `Restored` vs `What-If` toggles. |
| **5** | **Legacy `v13` 6-Stage Discrete Timeline** | `sites/maladevi-research-xr/public/assets/timeline-stages/` | `45` `.mxr.gz` meshes (`1,986,793` tris, `22.34 MB` gz) + `6` survey PBR textures across `6` stages / `11` epochs (`stage-01-preconstruction` .. `stage-06-present-day`). | Discrete stage swaps; known `20.66%` open-edge Swiss-cheese decimation defect. |
| **6** | **Current `v14` Continuous 21-Milestone Modular Timeline** | `sites/maladevi-research-xr/public/assets/timeline-v2/` (mirrored in `hostinger-dist/`) | `48` architecture `.mxr.gz` components (`2,327,632` tris, `33.30 MB` gz, `1.21%` open edges on original sandstone), `2` DEM terrain meshes (`4 km` Terrarium/Copernicus DEM), `5` stratified Vindhyan geology meshes, `24` instanced botanical `.mxri.gz` files (`1.34M` represented tris). | `21` milestones (`ms-01-natural-ridge` .. `ms-21-present-2026`, `t ∈ [0, 1]`) & `19` localized events; suffers 10 abrupt-transition defects (Section 3.3). |
| **7** | **Other Derived Deliverables** | `output/loading-animation/`, `output/timeline-evolution/video/`, `output/web-hostinger-release/` | Orbiting miniature temple loader (GIF/WebP/PNG), 2 rendered documentary MP4s (`362.16 MB`), Hostinger `v10b`/`v11d`/`v11e` release manifests. | Auxiliary visual/deployment outputs. |

### 2.3 Reusable Scripts & Code Inventory (`465+` Scripts)

| Location | Script Count | Reusable Capabilities for Stages 1–4 |
|---|---:|---|
| `output/blender-reconstruction/scripts/` | `363` `.py` | Core `bpy` builders (`75` `build_*`, `13` `refine_*`, `5` `rebuild_*`, `rock33_partition.py`, `ground_porch_revision22.py`, `balcony42`/`capital41`/`niche44`/`frame45`/`minor44_geometry.py`), sandstone shaders (`build_detail50_sandstone*.py`, `build_detail52_triplanar.py`), COLMAP scale/recovery (`8` `recover_*`, `check_facade_scale.py`), mesh/seam audits (`84` `audit_*`, `24` `inspect_*`), video pipelines (`28` `render_*`, `5` `encode_*`). |
| `output/timeline-evolution/scripts/` + `geo-data/` | `25` `.py/.mjs` | Pure-NumPy MXR/MXRI builders (`stage_common.py`, `build_architecture_*.py`, `build_environment_*.py`), `fetch_gyaraspur_dem.py`, gap/seam audits, documentary video scripts (`render_timeline_documentary.mjs/.py`). |
| `sites/maladevi-research-xr/` (`scripts/`, `server/`, `public/js/`) | `31` `.py/.js/.mjs` | `v57` web exporters (`export_v57_web_assets.py`, `export_v57_all_pillars_lossless.py`, `build_detail_transport.py`, `build_hostinger_package.mjs`), OptiX probes, Three.js runtime (`scene3d.js`, `timeline_engine.js`, `environment_shaders.js`, `cinematic_director.js`, `app.js`, `mesh_worker.js`, `server.mjs`). |
| `output/quest3-xr/` | `22` `.py/.ps1/.gd` | Zero-area face pruning (`remove_degenerate_faces.py`), spatial rebatching, single-master validator (`check_single_master.py`), navigation sampler, Godot XR scripts. |
| Root (`19`), `output/threejs-v11-reconstruction/` (`6`), `sites/maladevi-explore/scripts/` (`5`), `output/loading-animation/` (`6`) | `36` | Media cataloguing/reporting, `v11` camera-fit/residual/walk verifiers, full-detail GLB packers, orbiting loader encoder. |
| `scripts/stage0_inspect_and_benchmark.py` *(Stage 0 new)* | `1` `.py` | Reusable read-only hardware check, `.blend` inspector, and Eevee/OptiX benchmark CLI with GPU/RAM telemetry. |

### 2.4 Reference Photography, Archival Plates & Provenance Inventory

All reference media across the repository were inventoried (`28` real photographs and `4` archival plan/plate scans visually inspected in Stage 0) with **strict provenance separation** between real photographic/archival evidence and AI-generated appearance targets:

| Source Folder / Record | Inventory & Size | Provenance Class & Key Audit Notes |
|---|---|---|
| **`Real/model photo/camera photos/`** | **`205` JPGs** (`1,173.21 MB`) | **Primary Real Field Photography (NEW — UNINDEXED in `reference-index.csv`).** Canon EOS R6 (`5472×3648`), captured `2026-08-29 11:54–14:25` (monsoon green season; RF16mm: 7, 35mm f/1.4: 52, EF 70–200mm f/2.8L: 146). Documents East entrance threshold (`MG__1845–1848`), ASI 2026 chalk block numbers `2`–`27` (`MG__1953/1955/1878`), rear SW bedrock shelf (`MG__1950`), exposed roof core (`MG__1905`), and Einstar Vega handheld scanning (`MG__1775`). |
| **`Real/model photo/Video/`** | **`154` JPGs, `24` MP4s, `51` SRTs** (`10,741.56 MB`) | **Primary Real Aerial/Drone Survey (NEW — UNINDEXED in `reference-index.csv`).** DJI Air 2S (`FC3411`), `5472×3648` stills (`DJI_0005`–`DJI_0287`, `2026-08-29 12:05–14:15`). All `154` JPGs & `50/51` SRTs GPS-verified at Maladevi (`23.658–23.659°N, 78.113–78.115°E`, alt `517.9–595.1 m`) covering rear NW/West cliff, two-tiered retaining bastions, nadir mandapa hole (`DJI_0209`), NE 3-flight stairs (`DJI_0018/0280/0282`), balconies, and hall architrave (`DJI_0236`). **Outlier guard:** `DJI_0001.SRT` is off-site (`23.434°N, 77.758°E`). |
| **`output/full-resolution-images/`** | **`199` JPGs** (`572.68 MB`) | **Documentary Real Photography (Wikimedia Commons).** `IMG-001`–`IMG-199` (`output/image-catalogue.csv`: 194 CC BY-SA 4.0, 3 CC BY 4.0, 2 Public Domain [Betten 1999]; dry/post-monsoon seasons 1999–2026). |
| **`output/full-resolution-images/publisher-files/`** | **`45` images + `1` txt** (`19.53 MB`) | **Documentary Secondary Publisher Photos** (Puratattva `PUR-001..013`, Team G Square, Hindu Temples of India, etc.). Mixed copyrights — reference only, non-redistributable. |
| **`output/videos/`** (`videos.json`) | **`11` videos** (`3,291.90 MB`: 10 MKV, 1 MP4) | Public tour videos (`VID-01`–`VID-11`); 34 extracted frames in `references/video-review/`. **Guard:** `VID-03`/`VID-05` include neighbouring Bajramath. |
| **`output/historic-photographs.json`** | **`4` catalogue records** (metadata only) | J. D. Beglar c. 1871–72 British Library `Photo 1002/26(1311–1314)` (duplicate `1003` series — do not double-count); scans not local. Kern Institute Leiden `P-041005` text metadata in `deep-historical-research/sources/leiden-87141.html.txt`. |
| **`output/deep-historical-research/`** & **`research/page-images/`** | **`145` files** (`241.05 MB`) + **`726` EJS JPGs** (`150.11 MB`) | **Primary Historical & Archival Sources.** Cunningham 1880, **EJS Vol. 1 pp. 115–118 / Fig. 58 (p. 117) / Pls. 22–24 (pp. 536–537)**, Krishna Deva 1968 Pls. 1–2 & 4–5, ASI `IAR` & Gwalior `AR` PDFs, `timeline.csv` (24 rows), `claims-reliability.csv` (14 claims). **Guards:** `fig02` = Bajramath/Hindola; EJS p. 121 = Khajuraho Pārśvanātha. |
| **`output/master-reconstruction/reference-audit/`** | **`6` files** (`0.30 MB`) | `reference-index.csv` (`218` rows = `199` Commons + `19` AI targets — **omits all `434` `Real/` files**), `sculpture-crosswalk.csv` (`32` provisional candidates). |
| **AI-GENERATED / SYNTHETIC TARGETS *(STRICTLY SEPARATED — NOT HISTORICAL PROOF)*** | `user-targets/` (`19` PNGs, `60.19 MB`); `references/generated-*` (`11` files); `output/imagegen/` (`20` PNGs + `13` prompts, `60.84 MB`) | Approved aesthetic/sandstone-finish inspiration only. **Must NEVER be cited as dimensional, structural, or historical evidence.** `AI-05` (`mirrored-north-option`) conflicts with documented rock-cut NW cliff. |

---

## 3. Identified Structural, Architectural & Animation Issues

### 3.1 Rear Floating / Hanging Geometry, Plinth Seams & Structural Defects

Both quantitative geometry audits (`logs/blender_inspection.json`, `v57-seam-audit.json`) and visual inspection of `renders/stage_0_benchmark/s3_02_rear_floating_diag_1080p.png` cross-referenced against DJI Air 2S rear/bastion surveys (`DJI_0005/0010/0021/0030/0121/0127/0132/0287`, `MG__1950`) confirm six concrete defects:

1. **Continuous Plinth Vertical Air Gap (`6.8–7.3 cm`):** In `v57`, `Temple plinth and original footprint` (`X[-10.634, 8.060], Y[-5.509, 5.644]`) begins at **`Z = +0.120 m`**, hovering **`6.8–7.3 cm`** above `Rev51 original terrace` (`Z = +0.048..0.0525 m`) and **`16.0 cm`** above `Hill-cut terrace solid support` (`Z = -0.040 m`) across **`50 / 75`** sampled 1 m × 1 m footprint cells — visually manifesting as a dark horizontal floating shadow undercut along the West/South plinth base.
2. **Shallow Terrace Slab vs. Real ~8–10 m Two-Tiered Retaining Bastion:** `v57` terminates `Hill-cut terrace solid support` at `Z = -1.60 m` (`1.56 m` thick) with only a `1.48 m` South curb (`Terrace retaining masonry facing valley`, `Y[-8.40, -7.88]`) sitting abruptly on a smooth tan hillside. Even `timeline-v2`'s `arch-terrace-revetment-base` stops at `Y = -5.37 m`. In reality (`DJI_0121/0127/0132/0282`), the L-shaped paved platform (bordered by a `~0.7–0.8 m` stone parapet and SE square masonry doorway structure) is carried by a **towering ~8–10 m battered dry-stone coursed-rubble upper bastion** stepping down onto a **second massive lower curved bastion** anchored deep into the steep valley slope (`5 m+` ASI consolidation in `IAR 1968–69`/`1972–73`) with rubble talus below SW.
3. **NW / West Rear Cliff Air Tunnel & Knife-Cut Seam:** Real photography (`DJI_0005/0010/0021/0030/0287`, `MG__1950`, `fig03` Fig. 58) proves the North/NW flank is cut directly into a vertical stratified Vindhyan cliff (forming `>75%` of the sanctum roof/NW corner and a `~1–1.5 m` narrow chasm at the surviving North balcony, `DJI_0205`) while the **West/SW shikhara base rests directly on and wedged flush against broad stepped sandstone bedrock shelves**. In `v57`, `Site cliff bed 0..3` forms coarse rectangular "pillow blocks" leaving a visible air tunnel/gap behind the West wall, while `Rock33` terminates against the West wall in an abrupt vertical knife-cut seam.
4. **Three Exact Coincident Duplicate Visible Mesh Pairs (`IoU = 1.0`, Z-Fighting Hazard):** `Rock33 rock-cut part` duplicates `Temple plinth` (`396` tris), `Sanctum offset walls` (`352` tris), and `Perimeter wall` (`938` tris) at identical bounds and triangle counts.
5. **Pillar & Site Vertical Discontinuities:** `v57-seam-audit.json` documents **`7.13 cm` vertical air gaps above the capitals of Sanctum pillars 1–3** (`Y = 4.549` vs `4.62` in Three.js Y-up); `logs/blender_inspection.json` flags `Rev30 P1/P2/P4 Flattened circular cushion` vertical disconnects above lower shaft components; scattered hillside boulders cast disconnected shadows.
6. **Additional Visual Defects Confirmed in `1080p` Benchmark Renders:** Untextured white-grey clay patch on the East-South `IMG010` provisional niche; mismatched porch pillar carving density (`P4` `3.48M`-tri collar vs simpler `P1–P3`); and a hard-edged trapezoidal photographic patch (`Rev52 provisional courtyard`, `IMG-173`) pasted onto the East courtyard corner.

### 3.2 Dual Staircase Assembly Audit (East Porch Doorway Steps & NE Hillside Approach)

Field photography confirms **two completely distinct staircase assemblies** at Maladevi, and existing 3D assets misrepresent **both**:

| Assembly | Existing `v57` & `timeline-v2` Geometry | Photo & Archival Ground Truth | Defect Severity & Resolution Requirement |
|---|---|---|---|
| **1. East Porch Doorway Steps** | **`v57` (`Rev22 restored doorway step 1..4`):** `4` primitive 12-tri cubes (`1.70 m` wide, **`31.25 cm` risers**, `38.0 cm` treads, **`39.43°` slope**, `Z = 0.0525 → 1.3025 m`), penetrating **`38.0 cm` inside the temple plinth solid** (`X = 7.68..8.06 m`), overshooting plinth top by `2.25 cm`, no cheek-walls/balustrades.<br>**`timeline-v2`:** Superimposes `5` procedural boxes (`1.92 m` wide, `24 cm` risers). | **`MG__1846–1848`, `IMG-007/109/168`, `fig05` Pl. 23 (Present-Day & mid-20th c.):** Porch pillars `P1–P4` sit on flat East forecourt paving (`z = 0`); mandapa threshold (`udumbara`) is `~1.1–1.2 m` higher. **NO full-width staircase or balustrades exist.** Left/center ~2/3 fully exposes three carved plinth courses (upturned lotus `padma` base with open cracks → dentil course → sculpted `udumbara` sill with central `mandaraka` scroll boss flanked by lions & devotees). Only the **right (north) ~1/3 (`~0.55–0.65 m` wide)** has an asymmetric stack of **4 plain uncarved red sandstone blocks** (~45° slope; bottom `~13 cm` mossy shim + `~18–20 cm` slab; middle `~28–30 cm` risers × `~28–30 cm` treads; zero side walls/balustrades). **`fig03` Fig. 58:** Draws a curved inner `chandrashila` between `P3–P4` and **no exterior flight east of `P1–P2`**. | **HIGH.** Present-day state must show the photo-verified asymmetric 4-block stack + exposed carved sill. Original c. 900 CE steps are undocumented — requires User Decision Point #2 (Section 6.4). |
| **2. NE Hillside Approach Staircase** | **`v57` (`Estimated stepped hillside approach`):** Single unbroken flight of `27` staggered axis-aligned sawtooth slabs (`1.95 m × 0.48 m`, `+0.38 m X / +0.30 m Y`, `0.135 m` rise, `15.58°`, `Z = 0.05 → 3.56 m`). **Visually confirmed colliding straight through brown cliff blocks at steps 10–13** (`s3_03_front_staircase_diag_1080p.png`), with **0 landings, 0 parapets/railings**, and `0.820` IoU self-support overlap.<br>**`timeline-v2`:** Conflicting coordinates between code polyline (`[16.8,0.05,-2.2]→[33.8,6.85,-10.0]`) and spec JSON (`[12.5,0.05,-4.2]→[26.5,5.80,-12.8]`). | **`DJI_0018/0127/0280/0282`, `IMG-008/009`, `ASI IAR 1990–91 p. 126`, `1991–92 p. 169`, `1992–93 p. 157`:** Explicitly documented **1990–1993 ASI realignment** (`~1.8–2.2 m` wide, `~6–7 m` rise) in **3 straight/gently angled flights separated by 2 intermediate landings**: Flight 1 (lower) = `14` risers → Landing 1 beside lower boulder → Flight 2 (middle) = `~13–14` risers → angled Landing 2 → Flight 3 (upper) = `~6–8` shallower risers meeting the curved cobblestone-pitched hilltop ridge walk. Flanked by low stone stringer kerbs carrying **white-painted 3-bar GI tubular pipe railings**. | **HIGH.** Valid **only** for Modern/Present-day (1990–2026); medieval phases must use an explicitly tagged interpretive hillside stone/earth path, never modern GI-railed stairs. |

### 3.3 All 10 Exact Root Causes of Abrupt Interactive Timeline Transitions

Code audit of `sites/maladevi-research-xr/public/` (`scene3d.js`, `timeline_engine.js`, `environment_shaders.js`, `cinematic_director.js`, `app.js`, and both timeline manifests) diagnosed **10 concrete technical causes** of popping, snapping, and discontinuous state transitions:

1. **Null `courseUniforms` on 11 Non-Stone `v2` Components (`scene3d.js` L1089–1119, L3656):** `_createCourseClippedMaterial()` only attaches `courseUniforms` to stone/paving/ashlar/cliff/terrain/rubble/timber materials, returning `courseUniforms: null` for `earth_ramp`, `rope`, `dark_cavity`, `bark`, `jungle_shrub`, `iron_steel`, and `gi_railing`. Eleven of 48 `timeline-v2` components (`const-haulage-ramps`, `const-scaffolding-ropes`, `deter-shikhara-breach-cavities`, `deter-creeping-vines-roots`, `deter-jungle-overgrowth-foliage`, `rest-1932-screw-jacks-props`, `rest-1935-iron-lintel-rails`, `rest-1992-asi-gi-railings`, `rest-2026-east-grille-frame`, `rest-2026-grille-mesh-fixtures`, `rest-2026-stone-numbering-plaques`) declare `buildAxis: "y"` and `buildRange`/`retireRange` but skip uniform updates and snap `visible: false ↔ true` in 1 frame.
2. **Environment `activeRange` / `retireRange` Mismatches & Missing `buildRange` (`timeline-v2/environment/manifest.json`; `timeline_engine.js` L1230, L1250):** `gyaraspur-terrain-preconstruction-overlay` and `cliff-strata-preconstruction` set `activeRange: [0.0, 0.115]` vs `retireRange: [0.068, 0.125]`, causing L1230 to hard-kill visibility at `t > 0.115` (snapping the final ~17% off in 1 frame, and defaulting to horizontal Y cake-slicing when `retireAxis` is absent). `cliff-strata-north` (`74,944` tris) and `cliff-strata-west-rock33` (`17,940` tris) specify `activeRange: [0.04, 1.0]` with no `buildRange`, popping `0% → 100%` at `t = 0.04`.
3. **Discrete Integer `InstancedMesh.count` Vegetation Popping (`scene3d.js` L3743–3750):** `ig.imesh.count = Math.round(ig.totalCount * ev.density)` pops full-scale trees, shrubs, vines, and grass tufts instantaneously by integer index with zero per-instance scale or opacity easing.
4. **Binary GLSL `discard` Course-Slicing & `-0.22 m` Detach Drops (`environment_shaders.js` L249–290; `timeline_engine.js` L1176–1209):** `blockSeated = subFrac > sweepOrder ? 1.0 : 0.0; if (coord > steppedLimit) discard;` pops blocks binary on/off and reveals hollow `DoubleSide` shell cross-sections through pillars/walls. `detachMode: "drop_course"` shifts a detachable mesh downward by only `-0.22 m` while top-down clipping, then snaps `visible = false` at `detachRange[1]` while separate `deter-rubble-*` meshes clip upward from the ground.
5. **Instantaneous `jumpToMilestone`, Era Buttons & Quick States (`scene3d.js` L3867–3875; `app.js` L380, L586–599, L2139, L2544–2549):** `jumpToMilestone()` defaults to `{ animate = false }`, causing milestone dots, Prev/Next, the 6 era phase buttons, and `Present / Restored` quick toggles to teleport `t` in 1 frame instead of smoothly tweening `this._tTransition`.
6. **Frozen Per-Component `v2` Materials & Step-Function `solarHour` (`scene3d.js` L1089–1115, L2961–2965, L3641–3648; `timeline_engine.js` L1024):** L3641–3648 mutates `this._materials.sandstone.color/roughness`, but each `v2` component holds an independent `MeshStandardMaterial` clone whose base tint, roughness, and rain-wetness stay frozen (only shared GLSL `uWeatheringMix` changes). `solarHour` steps discretely at milestone boundaries and is never forwarded from `_applyContinuousStateForRender()` to `updateClockAndSky()`.
7. **Hard `t`-Threshold Toggles for `Rock33`, `variantMode`, `LOD0` Heroes & Ornaments (`scene3d.js` L1894, L1912, L3560, L3675–3699, L3772–3776):** `cliff-strata-west-rock33` omits `replacesRock33: true`, leaving `_v2HasCustomRock33 = false` so Quest `lod2Group` Rock33 meshes snap ON over `v2` cliffs at `t >= 0.085`. `variantMode` snaps at `t = 0.44` / `0.64`; `CONSERVATION_HERO_IDS` snap at `t = 0.86`; `hyper-master-shikhara-facade` snaps at `t = 0.64`.
8. **Async Startup Race Triggering Full-Scene Swap (`scene3d.js` L655–658, L3580–3608):** `init()` triggers `_initTimelineV2Assets()` without awaiting, immediately executes `_applyContinuousStateForRender(1.0)` while `_v2ArchComponents.size === 0` (activating legacy `v13` fallback + Quest `lod2Group` + `valleyGround`), and then swaps the entire scene to `v2` seconds later when network fetch resolves.
9. **Legacy `v13` Fallback Whole-Stage Swaps (`scene3d.js` L2830–2908, L2952–3005, L3703–3729; `timeline_engine.js` L1037–1042):** Discrete visibility flips (`record.group.visible = (sid === stageId)`) across 5 breakpoints (`0.068, 0.228, 0.415, 0.635, 0.855`), binary `epochOnly`/`excludeEpochs` toggles, instant material preset snaps, and lazy-load stalls.
10. **Quantized Shadow Rebakes, Split-Screen Shadow Mismatch & Spline Kinks (`scene3d.js` L3777–3780, L5425–5444; `cinematic_director.js` L246–270; `app.js` L33–42):** Shadows only update when `|Δt| > 0.014` (~70 visible shadow jumps); split-screen scissor comparison reuses one stale shadow map across Period A and Period B; `CinematicDirector` evaluates Catmull-Rom splines independently per chapter (C1 velocity kinks), and `app.js`'s 8-chapter fallback is out of sync with `cinematic_director.js`'s 9 chapters.

### 3.4 Epistemic & Evidence Classification Matrix

Every architectural, site, and historical element in Stages 1–4 MUST carry explicit epistemic metadata matching this verified classification:

| Epistemic Class | Specific Maladevi Elements | Governance / Tagging Rule |
|---|---|---|
| **Directly Measured / Graphic-Scaled (with stated tolerances)** | Horizontal plan layout from EJS Vol. 1 Fig. 58 (`3.048 / 135 = 0.022578 m/px`, e.g., porch pillar spacing `~2.777 m`, south balcony axes `~6.186 m` & `~4.538 m`) — graphic-scale digitization ONLY, **NOT** a laser/total-station survey (`6.35%–6.77%` unresolved variance vs COLMAP south-facade checks). GPS georeference from 154 DJI Air 2S stills (`23.658–23.659°N, 78.113–78.115°E`). | Never label as "surveyed 1:1"; document scale calibration residuals explicitly. |
| **Reference-Derived (Real Field Photos & Primary Archival Logs)** | Present-day silhouettes (`2026-08-29`), NW/West bedrock cliff contact & two-tiered retaining bastions (`DJI_0005–0287`), asymmetric 4-block East threshold stack & exposed `udumbara` (`MG__1847–1848`, Pl. 23), 1990–93 ASI 3-flight NE approach stairs (`14 + ~13–14 + ~6–8` risers + GI rails), South base ashlar block layout & chalk numbers `2`–`27` (`MG__1955`), West shikhara delamination breach & nadir mandapa roof hole (`DJI_0209`, `IMG-188`), porch lotus ceiling hole (`IMG-199`), 1934–36 leaning hall ashlar piers (`3.0°` N lean) & iron lintel rails (`IMG-139`), East white steel grille & ASI booth (`MG__1845–1847`, `DJI_0282`), balcony baluster counts (`v905` 6 groups, `v704` & East-N 5 groups), weathering/biofilm/lichen/moss/ficus distribution. | Primary geometric and surface truth for Present-Day (2026) and documented conservation events (`1932–36`, `1968–73`, `1990–93`, `2026`). |
| **Estimated (Photo-Inferred, Unsurveyed)** | Absolute vertical elevations (shikhara apex, bastion drop `~8–10 m` + lower tier, threshold height `~1.1–1.2 m`, step riser/tread exact cm), relief carving depths & undercuts, `~20°` `kakshasana` rake, shikhara taper (`6.57%` holdout RMSE on `IMG-188`), occluded interior/north/ambulatory faces (`21` open/unresolved objects in 101-object register), and **`bhumi-amalaka` tier count** (source conflict: Krishna Deva = `6` vs EJS Vol. 1 = `7`; target photogrammetric check on `DJI_0051`/`DJI_0010`/`IMG-188`). | Tag `epistemic_class = "estimated_photo_inferred"` with explicit uncertainty notes. |
| **Undocumented / Interpretive** | Pre-850 CE uncut hillside rock contour & sub-plinth stratigraphy; c. 850–900 CE construction staging (bamboo scaffolding, A-frame hoists, haulage ramp, stone yard); original East porch steps/balustrades & medieval hillside approach path; intact pyramidal `phamsana` mandapa/porch roofs & lost `sukanasa` crowning lion; pre-weathering carving detail & original sanctum *mulanayaka* identity; exact dates/causes of medieval collapses; unphotographed north/west niches & disabled mirrored-north hypothesis (`AI-05`). | Tag `epistemic_class = "interpretive_inferred"` or `"illustrative_staging"`; keep visually & semantically distinguishable from documented evidence. |

---

## 4. Hardware & Software Verification Report

Source: `logs/hardware_verification.json` (captured `2026-11-25T17:11:06Z`, zero active background GPU/Blender/COLMAP/FFmpeg processes).

| Component | Verified Hardware / Software Specification | Operational Constraint / Risk |
|---|---|---|
| **Operating System** | Windows 11 (`10.0.26300-SP0`, `AMD64`), Host Python `3.13.7` | Standard Windows WDDM driver overhead reserves `~132 MB` of VRAM at idle. |
| **CPU** | AMD Ryzen 7 5800H with Radeon Graphics (`8` physical cores / `16` logical threads, `3,194 MHz` base, AVX2) | Strong CPU for Python/NumPy/FFmpeg; CPU Cycles too slow for 3,600 frames. |
| **Dedicated GPU** | **NVIDIA GeForce RTX 3050 Laptop GPU**, PCI `0000:01:00.0`, Compute Cap `8.6`, Max clocks `2100 MHz` core / `6001 MHz` mem, Driver **`576.02`**, idle `58°C`, `7.94 W` | **CRITICAL FINDING: Dedicated VRAM is `4,096 MB` (`4.0 GB`; `3,964 MB` free idle) — HALF of the `8 GB` assumed in project planning!** Must design all Stage 1–4 Eevee scenes to stay `< 3.2 GB` VRAM. |
| **System RAM & Pagefile** | **`15,774.8 MB` (`15.41 GiB`) usable RAM** (`5.47 GiB` free at baseline, `64%` OS load); `60,661.95 MB` (`59.24 GiB`) pagefile total (`43,660.63 MB` avail) | Loading unpruned `v57` (`211M` visible + `194M` hidden tris) pushed RAM load to `99%` and pagefile to `39.8–51.6 GB`. Purging hidden meshes in Stage 1 is mandatory. |
| **Storage (`C:`)** | `1,023.07 GB` (`952.80 GiB`) total; **`35.28 GiB` (`37.88 GB`) free** at hardware audit; **`37.02 GB` (`34.48 GiB`) free** post-benchmark | Tight free space (`< 4%` of drive). Requires strict frame-cache discipline and/or external drive for Stage 4's `3,600` 1080p PNGs (`~10.5–12 GB`). |
| **Blender Runtime** | **`Blender 5.2.1 LTS`** (`C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`), build `2026-08-25` (`9e2066aef7ef`), bundled Python `3.13.13` | Note API breaking change: Blender 5.2 uses `'BLENDER_EEVEE'` (`'BLENDER_EEVEE_NEXT'` removed); `Material.use_nodes`/`World.use_nodes` emit Blender 6.0 deprecation warnings. |
| **GPU Render Backends** | **Eevee (`BLENDER_EEVEE`):** Verified `OpenGL 4.6.0 NVIDIA 576.02` on `NVIDIA GeForce RTX 3050 Laptop GPU/PCIe/SSE2`.<br>**Cycles:** `OPTIX` (`CUDA_NVIDIA GeForce RTX 3050 Laptop GPU_0000:01:00_OptiX`) & `CUDA` enumerate cleanly; OptiX factory sanity render **PASS (`6.676 s`)**. | Eevee GPU is fully functional and primary for all video stages. Cycles OptiX works for small scenes (`< 15M` tris) but **cannot fit the unoptimized `211M`-tri `v57` BVH inside 4 GB VRAM** (timed out at `180 s`). |

---

## 5. 20-Frame Eevee GPU Rendering Benchmark & Cycles OptiX Probe

Source: `logs/stage_0_benchmark.json` (executed via reusable CLI `scripts/stage0_inspect_and_benchmark.py`, `2026-11-25T17:46:23Z`).

### 5.1 Benchmark Execution Conditions & Read-Only Hygiene

- **Preserved Geometry:** All **`3,814` visible meshes (`211,179,005` triangles)** rendered untouched from `v57`.
- **In-Memory-Only Stability Safeguards (zero disk edits; `v57` SHA-256 verified identical before/after):**
  1. Purged `736` hidden withdrawn objects in memory only (`194.08M` hidden tris; `1,171 → 818` mesh datablocks, `135 → 80` images) after an initial unpurged run hit `39.8 GB` pagefile thrashing.
  2. Downscaled `12` duplicate 8K environment textures (`dry_ground_rocks_*_8k` + `.001`, `rock_face_*_8k` + `.001`) from `8192×8192` to `2048×2048` in memory only (`3,108 MB → ~194 MB` uncompressed RGBA8 GPU texture memory).
- **Load & Setup Timing:** `.blend` read = `17.137 s`; in-memory RAM/texture hygiene setup = `19.013 s`; total wall time across all 20 frames = `1,036.854 s` (`17.28 min`).
- **Telemetry Across 969 Samples (`nvidia-smi` + OS process monitors):**
  - **GPU VRAM:** mean `2,191.43 MB`, **peak `3,759.0 MB / 4,096.0 MB`** (min free **`206.0 MB`** — hitting the 4 GB VRAM ceiling at 1080p).
  - **GPU Thermal / Compute / Power:** mean temp `59.44°C`, **peak `72.0°C`** (thermally safe); peak GPU util **`100%`** (mean `20.61%`), peak memory util **`81%`**, peak power **`84.4 W`** (mean `17.59 W`).
  - **System RAM / Pagefile / Blender Process:** peak system RAM used `15,774.18 MB` (`99%` load, min `0.62 MB` free); peak pagefile `51,619.33 MB` (`50.4 GiB`, mean `37,861 MB`); Blender peak working set **`10,108.16 MB`** (`23,465.38 MB` peak private commit).
  - **Engine Warnings:** `20/20` frames logged Eevee velocity-buffer fallback warnings (non-fatal; motion blur not required for static benchmark stills).

### 5.2 Group-Level Benchmark Summary

| Benchmark Group | Resolution | Eevee Settings (`use_raytracing=False`) | Frames | Cold Frame 1 (GPU Upload) | Warm Mean (Median) | Warm Min / Max | Group Total | PNG Valid |
|---|---|---|---:|---:|---:|---:|---:|:---:|
| **Stage 1 Preview** | `640×360` | `4 spp`, shadow pool `128 MB`, 1 ray, 4 steps, scale `0.60` | `8` | `170.418 s` | **`1.675 s`** (`1.385 s`) | `0.999 s` / `3.999 s` | `182.143 s` | **8/8 PASS** |
| **Stage 2 Preview** | `854×480` | `8 spp`, shadow pool `128 MB`, 1 ray, 6 steps, scale `0.75` | `6` | `84.334 s` | **`2.291 s`** (`2.131 s`) | `1.899 s` / `2.946 s` | `95.788 s` | **6/6 PASS** |
| **Stage 3/4 High-Q** | `1920×1080` | `16 spp`, shadow pool `256 MB`, 2 rays, 6 steps, scale `0.85` | `6` | `429.141 s` | **`50.647 s`** (`56.058 s`) | `15.935 s` / `72.231 s` | `682.377 s` | **6/6 PASS** |
| **Cycles OptiX Probe** | `640×360` | Factory `16 spp` / Full `v57` `8 spp` (`OPTIX`) | `1 + 1` | Factory **`6.676 s` PASS** | **Full `v57` TIMED OUT (`180 s`)** | `v57` 211M-tri BVH exceeds 4 GB VRAM (peak `253 MB` VRAM before host-RAM BVH stall, `194.3 s` wall) | `194.288 s` | Factory PASS / `v57` OOM-Bound |

### 5.3 Complete 20-Frame Benchmark Table & Output Paths (`24.52 MB` Total)

| # | Frame ID | Group | Res / Samples | Scene / Diagnostic Category | Render Time | Size (B) | Output Path |
|---:|---|---|---|---:|---:|---:|---|
| 1 | `s1_01_full_overview_se` | Stage 1 (Cold) | `640×360` / 4 | Original completed temple draft overview | `170.418 s` | `369,682` | `renders/stage_0_benchmark/s1_01_full_overview_se.png` |
| 2 | `s1_02_rear_west_floating_diag` | Stage 1 (Warm) | `640×360` / 4 | Rear structure & foundation diagnostic | `3.999 s` | `340,399` | `renders/stage_0_benchmark/s1_02_rear_west_floating_diag.png` |
| 3 | `s1_03_rear_nw_cliff_contact` | Stage 1 (Warm) | `640×360` / 4 | Rear NW cliff/rock contact diagnostic | `1.692 s` | `330,245` | `renders/stage_0_benchmark/s1_03_rear_nw_cliff_contact.png` |
| 4 | `s1_04_front_staircase_diag` | Stage 1 (Warm) | `640×360` / 4 | Front staircase & East approach diagnostic | `1.385 s` | `383,255` | `renders/stage_0_benchmark/s1_04_front_staircase_diag.png` |
| 5 | `s1_05_east_doorway_steps_closeup` | Stage 1 (Warm) | `640×360` / 4 | East porch doorway steps / plinth junction | `0.999 s` | `321,501` | `renders/stage_0_benchmark/s1_05_east_doorway_steps_closeup.png` |
| 6 | `s1_06_pillar_carving_detail` | Stage 1 (Warm) | `640×360` / 4 | Detailed geometry: pillars & carvings | `1.039 s` | `322,392` | `renders/stage_0_benchmark/s1_06_pillar_carving_detail.png` |
| 7 | `s1_07_site_vegetation_hillside` | Stage 1 (Warm) | `640×360` / 4 | Site terrain & vegetation | `1.587 s` | `337,235` | `renders/stage_0_benchmark/s1_07_site_vegetation_hillside.png` |
| 8 | `s1_08_interior_hall_pillars` | Stage 1 (Warm) | `640×360` / 4 | Detailed interior hall pillars | `1.024 s` | `279,183` | `renders/stage_0_benchmark/s1_08_interior_hall_pillars.png` |
| 9 | `s2_01_full_overview_se` | Stage 2 (Cold) | `854×480` / 8 | Original completed temple draft overview | `84.334 s` | `653,735` | `renders/stage_0_benchmark/s2_01_full_overview_se.png` |
| 10 | `s2_02_rear_west_floating_diag` | Stage 2 (Warm) | `854×480` / 8 | Rear structure & foundation diagnostic | `2.946 s` | `588,691` | `renders/stage_0_benchmark/s2_02_rear_west_floating_diag.png` |
| 11 | `s2_03_front_staircase_diag` | Stage 2 (Warm) | `854×480` / 8 | Front staircase & East approach diagnostic | `2.131 s` | `670,587` | `renders/stage_0_benchmark/s2_03_front_staircase_diag.png` |
| 12 | `s2_04_south_shikhara_carvings` | Stage 2 (Warm) | `854×480` / 8 | Detailed geometry: south shikhara carvings | `2.067 s` | `626,698` | `renders/stage_0_benchmark/s2_04_south_shikhara_carvings.png` |
| 13 | `s2_05_site_vegetation_hillside` | Stage 2 (Warm) | `854×480` / 8 | Site terrain & vegetation | `2.411 s` | `590,658` | `renders/stage_0_benchmark/s2_05_site_vegetation_hillside.png` |
| 14 | `s2_06_interior_hall_pillars` | Stage 2 (Warm) | `854×480` / 8 | Detailed interior hall pillars | `1.899 s` | `468,294` | `renders/stage_0_benchmark/s2_06_interior_hall_pillars.png` |
| 15 | `s3_01_full_overview_1080p` | Stage 3/4 (Cold) | `1920×1080` / 16 | Original completed temple draft overview | `429.141 s` | `3,297,905` | `renders/stage_0_benchmark/s3_01_full_overview_1080p.png` |
| 16 | `s3_02_rear_floating_diag_1080p` | Stage 3/4 (Warm) | `1920×1080` / 16 | Rear structure & foundation diagnostic | `57.251 s` | `2,852,984` | `renders/stage_0_benchmark/s3_02_rear_floating_diag_1080p.png` |
| 17 | `s3_03_front_staircase_diag_1080p` | Stage 3/4 (Warm) | `1920×1080` / 16 | Front staircase & East approach diagnostic | `56.058 s` | `3,301,199` | `renders/stage_0_benchmark/s3_03_front_staircase_diag_1080p.png` |
| 18 | `s3_04_carvings_pillars_closeup_1080p` | Stage 3/4 (Warm) | `1920×1080` / 16 | Detailed geometry: pillars & carvings | `15.935 s` | `2,561,031` | `renders/stage_0_benchmark/s3_04_carvings_pillars_closeup_1080p.png` |
| 19 | `s3_05_site_vegetation_1080p` | Stage 3/4 (Warm) | `1920×1080` / 16 | Site terrain & vegetation | `51.761 s` | `2,891,919` | `renders/stage_0_benchmark/s3_05_site_vegetation_1080p.png` |
| 20 | `s3_06_aerial_site_overview_1080p` | Stage 3/4 (Warm) | `1920×1080` / 16 | Aerial complete site overview | `72.231 s` | `3,328,333` | `renders/stage_0_benchmark/s3_06_aerial_site_overview_1080p.png` |

### 5.4 Root Diagnosis of the 1080p VRAM Cliff & Category Coverage Limits

- **Why 1080p Jumped 22× (`2.29 s/f → 50.65 s/f`):** At `360p` and `480p` (`shadow_pool_size = 128 MB`), working GPU buffers fit comfortably inside `4,096 MB` VRAM. At `1080p`, doubling the shadow pool to `256 MB`, increasing shadow rays (`2`), and rendering `1920×1080` G-buffers over `211.18M` visible tris drove VRAM to **`3,759 MB`** (`206 MB` free), triggering PCIe shared-memory paging (`15.94 s` on tightly culled closeup `s3_04` vs `72.23 s` on full-site aerial `s3_06`).
- **Benchmarked vs. Not-Yet-Implemented Scene Categories (`logs/stage_0_benchmark.json`):**
  - *Present & Benchmarked in `v57`:* (1) Original completed temple fresh-sandstone draft; (2) Dense carved architectural geometry (`211M` tris); (3) Basic hillside terrain, `Rock33` bedrock, and provisional trees.
  - *NOT Yet Present in `.blend` — MUST Be Re-Benchmarked Once Built in Stages 1–2:* (1) Present-day damaged/conservation temple state in Blender; (2) Procedural moss, crustose lichen, and biofilm weathering shaders + botanical scatter; (3) Rainfall particles, wet-stone roughness, and puddles; (4) Construction scaffolding, hoists, haulage ramp, and course-by-course assembly; (5) Stone erosion, cracks, and pre-baked rigid-body collapse debris physics.

---

## 6. Proposed Implementation Plan (Stages 1–4 + Interactive Timeline Upgrade)

### 6.1 Concrete 4 GB VRAM & 16 GB RAM Optimization Architecture (Zero Sculptural Loss)

Before authoring new historical effects, Stage 1 will execute five surgical GPU/memory optimizations that preserve **100% of unique carved architectural and sculptural fidelity** while eliminating the 4 GB VRAM cliff:

1. **Purge `194.08M` Hidden Withdrawn Triangles (`771` Hidden Meshes / `18` Withdrawn Collections):** Permanently remove superseded revision collections from the active working scene (100% preserved inside `backups/stage_0_pre_upgrade_2026-11-25/blender_files_backup.zip`) → drops Blender commit RAM from `23.5 GB` (`51.6 GB` pagefile) into physical RAM (`< 8 GB`).
2. **Deduplicate & Cap Environment Textures (`3,108 MB → ~194 MB` VRAM):** Consolidate the `6` duplicate `.001` 8K texture copies (`dry_ground_rocks_*`, `rock_face_*`) and standardize background rock/soil maps to `2048×2048` (reserving `4K` maps strictly for hero carved sandstone close-ups) → **93.8% GPU texture memory savings**.
3. **Optimize Non-Hero Over-Tessellated Instanced Hotspots (Saving `~143–146M` Tris Without Visible Quality Loss):**
   - `Rev34 MASTER source-contour flower mesh` (`227,220` tris × `546` instances = **`124,062,120` tris — `58.75%` of the entire scene!**): Bake high-res relief normal/cavity map onto a clean `~4,000–8,000`-tri master → saves **`~120M` tris** while preserving identical crisp ornament silhouettes.
   - `Rev34 MASTER thin incised lozenge mesh` (`6,816` tris × `1,966` instances = `13,400,256` tris): Rebuild as clean `~600–1,000`-tri instanced master → saves **`~11.5M` tris**.
   - `05_ESTIMATED_VEGETATION` provisional trees (`1.31M` tris each; **`14.58M` tris** across `56` objects in collection `05_ESTIMATED_VEGETATION`): Replace with photo-grounded Vindhyan scrub/ficus instanced foliage assets (`~30K–80K` tris each) → saves **`~12–13.5M` tris** while dramatically improving botanical realism. **Strict collection guard:** Stage 1 tree optimization MUST filter strictly by collection `05_ESTIMATED_VEGETATION` (never a `vegetation`/`foliage` keyword match, which produced the `17.77M`-tri inspection bucket by including carved stone `Niche jamb foliage...` objects) so all carved stone foliage remains 100% untouched.
   - **Resulting Target Active Budget:** `~40–60M` visible tris (`100%` of unique carved pillars, `kakshasana` railings, doorway jambs, niches, and shikhara reliefs preserved intact), keeping Eevee `1080p` (`shadow_pool_size = 128 MB`, `16 spp`) strictly **`< 3.2 GB` VRAM** and cutting warm 1080p frame times from **`50.65 s/f`** down to a target **`~5–12 s/f`**.
4. **Eliminate Coincident Duplicate Meshes:** Resolve the `3` `IoU = 1.0` `Rock33` vs plinth/sanctum/perimeter duplicate pairs to remove Z-fighting and wasted rasterization.
5. **Cycles OptiX Scope:** Reserve Cycles OptiX strictly for targeted camera-bounded hero detail renders (`< 15M` tris) if requested in Stage 3; use Eevee GPU for all full-scene stills and all 1,800–3,600-frame video productions.

### 6.2 Stage-by-Stage Execution Roadmap (Strict Gate-Controlled Workflow)

- **Stage 1 — Structural Corrections, Grounding, Dual Staircases, Persistent Stone IDs & `360p` Preview (`640×360`, `12 FPS`, `150 seconds` / `1,800` frames):**
  - Integrate all **359 newly inventoried `Real/` Canon R6 + DJI Air 2S photographs** into `output/master-reconstruction/reference-audit/reference-index.csv`, and resolve the `6.35%–6.77%` Fig. 58 vs COLMAP scale check and `6` vs `7` `bhumi-amalaka` count via `DJI_0051`/`DJI_0010`/`IMG-188`.
  - Apply the 4 GB VRAM optimization pass (Section 6.1) and verify zero sculptural silhouette loss via before/after closeups.
  - **Fix Rear Floating & Foundation Defects:** Close the `6.8–7.3 cm` plinth undercut gap onto the paved terrace apron (`~18–22 cm` raised south apron per `MG__1950/1955`); build the real **~8–10 m two-tiered battered dry-stone retaining bastion** descending continuously into the steep Gyaraspur valley terrain (`DJI_0121/0127/0132/0282`, including the SE parapet & doorway structure); replace blocky `Site cliff bed 0..3` with continuous stepped NW/West sandstone bedrock shelves contacting the West/SW shikhara (`DJI_0005/0010/0021/0030`, `MG__1950`); close the `7.13 cm` sanctum pillar and `Rev30` porch cushion air gaps; fix the untextured `IMG010` clay patch and `IMG-173` hard-edged courtyard patch.
  - **Fix Both Staircase Assemblies:** (a) Rebuild East porch doorway steps per User Decision #2 (photo-verified asymmetric 4-block stack + exposed carved `udumbara` sill for present-day; explicitly tagged interpretive original threshold/moonstone for c. 900 CE); (b) Replace the cliff-colliding 27-slab NE sawtooth with the documented **1990–93 ASI 3-flight / 2-landing stairway** (`14 + ~13–14 + ~6–8` risers + stone kerbs + white 3-bar GI pipe rails for Modern/Present-day, and an interpretive hillside path for medieval eras).
  - **Establish Persistent Architectural & Stone ID Architecture:** Assign deterministic persistent IDs (`stone_id`, `zone`, `course_z`, `epistemic_class`, `era_birth`, `era_detach`) across courses, blocks, niches, and conservation elements so construction, ageing, and collapse operate on the **same persistent objects** across `T ∈ [0, 1]`.
  - **Stage 1 Deliverables:** Updated canonical Blender master (plus verified Stage 1 backup snapshot), structural diagnostic stills, `150 s` `640×360` (`1,800` frames @ `12 FPS`) Eevee preview video, and Stage 1 re-benchmark log → **STOP for User Approval**.

- **Stage 2 — Continuous Timeline Animation, Weathering/Moss/Rain Shaders, Interactive Web Upgrade & `480p` Preview (`854×480`, `24 FPS`, `150 seconds` / `3,600` frames):**
  - **Continuous Construction → Prime → Deterioration → Conservation Pipeline (`T ∈ [0, 1]`):**
    - *Construction (Illustrative):* Course-by-course eased physical block placement (no hard binary slicing), temporary bamboo scaffolding, A-frame hoists, haulage ramp, and stone-dressing yard.
    - *Multi-Century Weathering & Biological Growth:* Unified time-driven procedural sandstone shader transitioning smoothly from fresh warm pink-ochre ashlar → charcoal-brown cyanobacteria rain-wash biofilm → pale sage-grey & yellow-orange crustose lichen → monsoon olive-green moss, crevice ferns, and SW cliff ficus roots (`DJI_0018/0051/0164/0268`, `MG__1825/1865`).
    - *Atmospheric & Rainfall Effects:* Animated monsoon rainfall streaks/particles, dynamic wet-stone roughness darkening, and courtyard/apron water puddles.
    - *Pre-Baked Deterioration & Collapse Physics:* Pre-baked rigid-body / fractured masonry collapses forming the documented West `bhadra` shikhara breach (`DJI_0005/0010`, `IMG-188`), collapsed upper mandapa `phamsana` roof & open nadir hall hole (`DJI_0209`), jagged porch lotus ceiling hole (`IMG-199`), South-central `v704` veneer loss (`MG__1953`), and rear/SW rubble talus (`DJI_0030/0132`), followed by documented historical conservation fixtures (`1934–36` leaning ashlar piers & iron rails `IMG-139`, `1968–73` bastion repair, `1990–93` ASI NE stairs & GI rails, `2026` East white steel grille, ASI booth, and chalk block numbers `2`–`27`).
  - **Interactive Web Timeline Upgrade (`sites/maladevi-research-xr/public/`):** Resolve **all 10 audited abrupt-transition root causes** (Section 3.3): unified alpha/growth shader uniforms for the 11 non-stone components; aligned `activeRange`/`retireRange` + smooth `buildRange` for `cliff-strata-north`/`west-rock33`; per-instance scale/opacity matrix easing replacing integer `InstancedMesh.count` popping; solid-capped breach transitions & eased physical collapse transforms replacing binary GLSL `discard` and `-0.22 m` box drops; eased `this._tTransition` tweening on `jumpToMilestone`/era buttons/quick toggles; synchronized per-component material weathering/wetness + continuous `solarHour` sky interpolation; `replacesRock33: true` + smooth hero cross-fades; awaited `v2` manifest bootstrap eliminating the startup `v13→v2` swap; continuous shadow updates + dual shadow maps in split-screen mode; C1-continuous camera spline & synced 9-chapter table.
  - **Stage 2 Deliverables:** Re-benchmarked Eevee GPU timings (including all newly added shaders/particles/physics), `150 s` `854×480` (`3,600` frames @ `24 FPS`, preserving the exact `150`-second historical timing across `12 → 24 FPS`) Eevee full-timeline preview video, upgraded local interactive web viewer verified in desktop browser → **STOP for User Approval**.

- **Stage 3 — High-Resolution Photographic & Archival Polish (`30` `1080p` Stills & Direct Photo Comparisons):**
  - Refine fine relief carvings, weathered stone edges, joint shadows, moss/lichen micro-detail, and lighting mood against `Real/` Canon EOS R6 & DJI Air 2S plates (`MG__1845–1955`, `DJI_0051/0094/0164/0236`) and archival plates (`EJS` Pls. 22–24, Krishna Deva Pls. 1–5).
  - Render `30` `1920×1080` inspection stills covering every era, rear bastion/cliff contact, both staircases, interior hall/sanctum, and camera-matched side-by-side photo comparison sheets (plus optional Cycles OptiX hero closeups on `< 15M`-tri subsets) → **STOP for User Approval**.

- **Stage 4 — Final `1080p` Production Render (`1920×1080`, `24 FPS`, `150 seconds` / `3,600` Frames), Mastering & Local Web Sync:**
  - Resumable batch render (`200` frames/batch, `18` batches) with automated VRAM (`< 3.5 GB`), thermal (`< 78°C`), and PNG integrity guards.
  - Encode lossless/high-bitrate master `1920×1080` `24 FPS` (`150 s`) MP4 + web-streaming MP4 with chapter markers and truthful provenance/epistemic captions (explicitly distinguishing Documented vs Inferred vs Illustrative eras).
  - Sync final assets into local interactive web viewer (no Hostinger public deployment unless separately authorized) → **Final Stage 4 User Acceptance**.

### 6.3 Disk Headroom Management Plan (`C:` Currently `35.28–37.02 GB` Free)

| Demand Source | Estimated Peak Footprint | Mitigation Strategy |
|---|---:|---|
| Stage 0 Verified Backup *(already written)* | `2.56 GB` | Retained intact in `backups/stage_0_pre_upgrade_2026-11-25/`. |
| Stage 1 `360p` PNG Sequence (`1,800` f × `~0.34 MB`) | `~0.61 GB` | Fits easily; encode verified MP4 immediately. |
| Stage 2 `480p` PNG Sequence (`3,600` f × `~0.60 MB`) | `~2.16 GB` | Fits easily; encode verified MP4 immediately. |
| Stage 3 `1080p` Stills (`30` f × `~3.0 MB`) | `~0.09 GB` | Negligible; retain permanently. |
| Stage 4 `1080p` PNG Sequence (`3,600` f × `~3.0 MB`) | `~10.8–12.0 GB` | **Active management required:** encode verified per-batch intermediate segments (`200` frames ≈ `0.6 GB`) and prune/archive verified raw PNG batches — or route Stage 4 PNGs to a user-designated external/secondary drive — keeping `C:` strictly `> 20 GB` free at all times. |
| Windows Pagefile Surge during Blender Runs | `~10–30 GB` *(currently up to `51.6 GB` on unoptimized `v57`)* | Purging `194M` hidden tris in Stage 1 eliminates the `~30 GB` pagefile balloon immediately. |

### 6.4 Explicit User Decision Points Required Before Approving Stage 1

Please confirm your preference on these **4 decision points** when reviewing Stage 0:

1. **`.blend` Versioning Governance (`AGENTS.md` Single-`.blend` Rule vs. Staged `.blend` Files):**
   - `AGENTS.md` (2026-10-31) requires retaining strictly **1** canonical editable `.blend` in the working tree (`save_version = 0`), whereas a multi-stage pipeline often writes `blender/stage_1_structural.blend` .. `stage_4_final.blend` (`~1.2–2.3 GB` each = `~6–9 GB` on tight `C:`).
   - **Recommended Option A:** Preserve the single canonical working `.blend` rule in the working tree and store immutable SHA-256-verified `.zip` snapshots (`stage_0`, `stage_1`, `stage_2`, `stage_3`, `stage_4`) inside `backups/`.  
   - **Option B:** Explicitly authorize separate loose `.blend` stage files under `blender/` (confirming the extra `~6–9 GB` disk allocation on `C:`).
2. **East Porch Doorway Steps Policy (Present-Day vs. Original c. 900 CE):**
   - Present-day/mid-20th-c. evidence (`MG__1847–1848`, Pl. 23) confirms an **asymmetric north-1/3 stack of 4 plain uncarved blocks** beside an exposed carved `udumbara` sill; original c. 900 CE exterior steps are undocumented (Fig. 58 shows only an inner `chandrashila` moonstone between `P3–P4`).
   - **Recommended Option A:** Model the exact photo-verified asymmetric 4-block stack + exposed carved sill for Modern/Present-Day, and an explicitly tagged *Interpretive* low axial stone threshold + inner `chandrashila` for c. 900 CE.  
   - **Option B:** Specify a different interpretive original step/balustrade design for c. 900 CE.
3. **4 GB VRAM Optimization Approval (`124M`-tri Flower Master, `14.58M`-tri `05_ESTIMATED_VEGETATION` Trees, `194M` Hidden Tris, `3.11 GB` Duplicate 8K Textures):**
   - **Recommended:** Authorize purging the `194.08M` hidden withdrawn tris from the active working scene (already backed up in `blender_files_backup.zip`), deduplicating/2K-capping the 12 background 8K rock/ground maps, and baking/re-meshing the over-tessellated instanced flower (`227K → ~4K–8K` tris), lozenge (`6.8K → ~0.8K` tris), and provisional tree masters (strictly filtered by collection `05_ESTIMATED_VEGETATION` so carved stone `Niche jamb foliage...` stays untouched) while leaving all unique carved sculptures, pillars, balconies, doorways, and shikhara reliefs at full fidelity.
4. **Disk Headroom Strategy on `C:` (`~35–37 GB` Free):**
   - **Recommended Option A:** Keep `C:` above `20+ GB` free by batch-encoding & pruning verified intermediate PNG frames in Stage 4 (and optionally authorizing cleanup of non-canonical legacy caches such as `output/blender-reconstruction/video-textured-120/` [`9.79 GB`] later).  
   - **Option B:** Provide an external/secondary drive path for Stage 1–4 PNG sequences and render caches.

---

## 7. Updated Stage 1–4 Rendering Time Estimates

Derived directly from `logs/stage_0_benchmark.json` (RTX 3050 Laptop 4 GB VRAM, Blender 5.2.1 LTS Eevee GPU). All unoptimized baselines incorporate measured `.blend` load + cold GPU upload amortized per batch; future-effects margins and post-optimization targets are explicitly marked **provisional** and **must be re-benchmarked** once Stage 1–2 geometry/shaders/particles exist.

| Stage | Target Deliverable | Measured Warm Rate (`v57`) | Unoptimized `v57` Baseline `[Benchmark-Derived]` | Unoptimized + Future-Effects Margin `[Provisional]` | Post-VRAM-Optimization Target (`<3.2 GB` VRAM, `shadow_pool=128`) `[Provisional — Must Re-Benchmark]` |
|---|---|---:|---:|---:|---:|
| **Stage 1** | `640×360`, `12 FPS`, `150 s` (`1,800` frames; `4 spp`, `6` batches of `300`) | `1.675 s/f` (`187.6 s` cold/batch) | **`69.0 min` (`1.15 hr`)** | **`76.5–94.1 min` (`1.28–1.57 hr`)** *(1.15×–1.50×)* | **`~35–60 min` (`~0.6–1.0 hr`)** |
| **Stage 2** | `854×480`, `24 FPS`, `150 s` (`3,600` frames; `8 spp`, `12` batches of `300`) | `2.291 s/f` (`101.5 s` cold/batch) | **`157.8 min` (`2.63 hr`)** | **`205.9–295.2 min` (`3.43–4.92 hr`)** *(1.35×–2.00×)* | **`~90–168 min` (`~1.5–2.8 hr`)** |
| **Stage 3** | `30` stills @ `1920×1080` Eevee (`16 spp`, `1` batch) | `50.647 s/f` (`446.3 s` cold) | **`32.8 min` (`0.55 hr`)** | **`45.4–64.4 min` (`0.76–1.07 hr`)** *(1.50×–2.25×)* | **`~9–18 min` (`~0.15–0.30 hr`)** *(+ optional OptiX hero closeups `<15M` tris)* |
| **Stage 4** | `1920×1080`, `24 FPS`, `150 s` (`3,600` frames; `16 spp`, `18` batches of `200`) | `50.647 s/f` (`446.3 s` cold/batch) | **`3,172.7 min` (`52.88 hr`)** | **`78.20–128.85 hr`** *(1.50×–2.50× on unoptimized 211M tris)* | **`~8–18 hr`** *(target `~5–12 s/f` warm once flower/tree/texture optimization removes the 4 GB VRAM cliff)* |

> [!IMPORTANT]
> Rendering Stage 4 (`3,600` frames @ `1080p`) **without** executing the Stage 1 4 GB VRAM optimization plan would require an impractical **`52.9–128.9 hours`** due to PCIe shared-memory paging at `3,759 MB / 4,096 MB` VRAM. Executing the Section 6.1 optimization plan is therefore a hard engineering prerequisite for feasible `1080p` production on this laptop GPU.

---

## 8. Backup Confirmation & Cryptographic Verification

Source: `backups/stage_0_pre_upgrade_2026-11-25/BACKUP_MANIFEST.json` (`OVERALL STATUS: PASS`, executed `2026-11-25T17:03:37Z` – `17:07:20Z`).

- **Disk Space Before / After Backup (`C:`):** `43.107 GB` free (`43,107,446,784 B`) before → `37.824 GB` free (`37,823,975,424 B`) immediately after backup (`37.024 GB` / `34.482 GiB` post-benchmark). Exact net Stage 0 backup footprint: **`2.558 GB` (`2,557,856,978 B`)**.
- **Canonical `.blend` Verification:** Strictly **1** `.blend` in working tree (`output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend`, `2,303,379,630 B`, Zstd header `28b52ffd`). Source pre-backup SHA-256 = source post-backup SHA-256 = archived ZIP member SHA-256 = `AGENTS.md` canonical hash = **`3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083`**.

| Artifact (`backups/stage_0_pre_upgrade_2026-11-25/`) | Size (Bytes / MB) | Compression / Scope | Verification | Archive / File SHA-256 |
|---|---:|---|---|---|
| `blender_files_backup.zip` | `2,303,380,018 B` (`2,303.38 MB`) | `ZIP_STORED` (source `.blend` is Zstd-compressed); sole `.blend` master | **`1 / 1` PASS** (`0` mismatches) | `eb88c944f25d7167e2844105aca2b14bb19b84ea71f96a54f2e63de93db74745` |
| `scripts_and_governance_backup.zip` | `51,608,181 B` (`51.61 MB`; `140.29 MB` uncomp.) | `ZIP_DEFLATED(6)`; `AGENTS.md`, root scripts, `output/` catalogs, `blender-reconstruction/scripts/` & manifests/notes, `research/` text/JSON/CSV/PY/MD, `master-reconstruction/` manifests & 36 GLBs, `deep-historical-research/` text/data/scripts, `threejs-v11` audit/register/assets, `quest3-xr/scripts`, `web-hostinger-release/` scripts + `v11e/`, `loading-animation/` scripts, `maladevi-explore/scripts` | **`1,659 / 1,659` PASS** (`0` mismatches) | `998665290e4906577ade04b63957f0b6f9f07f43b1ce77226deb060b4246fb5a` |
| `timeline_and_web_xr_backup.zip` | `201,439,436 B` (`201.44 MB`; `232.53 MB` uncomp.) | `ZIP_DEFLATED(6)`; `output/timeline-evolution/` (excl. `video/`) & `sites/maladevi-research-xr/` source, `scripts/`, `server/`, `data/`, `public/index.html`, `styles.css`, `js/`, `public/assets/*.json`, `timeline-stages/`, `timeline-v2/`, `glb/`, `textures/`, `loading/`, `targets/`, `gpu-renders/`, `pointclouds/` | **`428 / 428` PASS** (`0` mismatches) | `9b0725874d08e414c6190b9a60d3f54597975d55d10271c0fdeaeed1c8dd8ea3` |
| `media_integrity_manifest.json` | `219,548 B` (`0.22 MB`) | Complete SHA-256 manifest of **`738` immutable media & heavy binary delivery files** (`18,186,289,137 B` / `18.186 GB`): `Real/` (`434` files, `12.494 GB`), `output/full-resolution-images/` (`245`, `620.98 MB`), `output/videos/` (`11`, `3.452 GB`), `output/images/` (`2`, `0.30 MB`), `output/timeline-evolution/video/` (`4`, `362.16 MB`), `public/assets/lod0/` (`34`, `629.30 MB`), `public/assets/detail-transport/` (`8`, `628.20 MB`) | **738/738 hashed** | `1d545c1ca97d1b1704012f471d937f9ff82b5b9d52860a63fbb0770c16391f67` |
| `BACKUP_MANIFEST.json` | `1,209,796 B` (`1.21 MB`) | Master backup manifest: timestamps, git state, disk before/after, folder sizes, all `2,088` member-level SHA-256 verifications, media summary, and `26` documented exclusions with byte counts & disk-headroom rationale | **`PASS`** | `11293cf5af1a6279c6db406ae51d419bb58fd48d76b5e83aa3176b7b8421a93c` |

- **Documented Exclusions from ZIP Duplication (for Disk Headroom on `43 GB`-Free `C:`):** `.git` (`60.32 GB`), COLMAP photogrammetry cache (`18.98 GB`), `Real/` & `output/videos/` & `full-resolution-images/` & `lod0/` & `detail-transport/` (`18.19 GB` — 100% protected by cryptographic SHA-256 in `media_integrity_manifest.json`), rendered frame sequences `video-textured-120`/`video-showcase-120`/`video-final` (`14.11 GB`), local toolchains `quest3-xr/tools` & `blender-reconstruction/tools` (`5.80 GB`), derived deployment mirrors/archives (`hostinger-dist`, `Maladevi-Hostinger-public_html.zip`, `maladevi-explore/dist`, `full-detail-uncompressed`, `web-hostinger-release/site` & `v10b`, `quest3-xr/project` & `delivery`), and reinstallable `node_modules/` (`31.12 MB`). Exact byte counts and file counts for all `26` exclusions are logged in `BACKUP_MANIFEST.json`.

---

## 9. Next Action

Stage 0 is **COMPLETE** and **AWAITING EXPLICIT USER APPROVAL**. Refer to `APPROVALS.md` for the complete file inventory and formal approval gate. **No Stage 1 modifications will begin until the user explicitly approves Stage 0 and resolves the four decision points in Section 6.4.**
