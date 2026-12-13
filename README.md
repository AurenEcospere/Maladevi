# Maladevi Temple (Gyaraspur) — Interactive WebXR, Timeline & Model Integration

Collaborative repository for the **Maladevi Temple** 3D web platform, historical evolution timeline, Meta Quest 2/3 WebXR viewer, Explainable AI (SHAP/LIME) & Knowledge Graph backend, and Blender-to-Web model integration pipeline.

> **Repository scope:** This repo contains the web application, model-integration/export scripts, and runnable 3D web assets under 100 MB. Heavy source modeling files (`*.blend`), raw photogrammetry/COLMAP reconstructions, raw 1080p PNG frame sequences, and local backups stay on the lead modeler's workstation.

---

## Quick Start for Colleagues

### Prerequisites
- **Node.js v22+ / v24+** (uses built-in `node:sqlite`, `node:http`, and `fetch`)
- **Git**

### 1. Clone the repository
```bash
git clone https://github.com/AurenEcospere/Maladevi.git
cd Maladevi
```

### 2. Install web dependencies
```bash
cd sites/maladevi-research-xr
npm install
```

### 3. Fetch the `>100 MB` assets from Google Drive & build `detail-transport/`
Because GitHub enforces a strict 100 MB per-file limit, the two `>100 MB` web assets are hosted in Google Drive (`Maladevi-Temple-Web-Large-Assets`):

- **Google Drive Folder:** https://drive.google.com/drive/folders/1PWgSnAvQetrsp_c8-Chzfr833XaGEHQt
- `public/assets/lod0/heroes/v57-lossless-porch-p3-p4.mxr.gz` (100.43 MiB)
- `public/assets/videos/maladevi-stage4-evolution-1080p.mp4` (182.58 MiB)

Run the included setup script from `sites/maladevi-research-xr` to download both files, verify their SHA-256 checksums, and deterministically rebuild the ranged-HTTP `public/assets/detail-transport/detail-v11e-*.bin` bundles (~599 MiB) locally:

```bash
node scripts/setup_large_assets.mjs
```

> **If the Drive folder is restricted to invited team emails** (not "Anyone with the link"): download the two files in your browser from the Drive link above into any local folder, then run:
> ```bash
> node scripts/setup_large_assets.mjs --from-dir "<path-to-downloaded-folder>"
> ```

To verify at any time that all large assets and all 33 `detail-transport` members are intact:
```bash
node scripts/setup_large_assets.mjs --verify
```

### 4. Run the local web app
```bash
npm start
```
Open **http://localhost:8788** in Chrome, Edge, or a WebXR headset browser.

---

## Key Directories

| Path | Purpose |
|---|---|
| `sites/maladevi-research-xr/public/` | Frontend HTML/CSS, Three.js / WebXR viewer (`js/`), shaders, timeline, and 3D web assets (`assets/`) |
| `sites/maladevi-research-xr/server/` | Node.js HTTP/WebSocket server (`server.mjs`), Knowledge Graph (`knowledge_graph.mjs`), and SHAP/LIME XAI engine (`xai_and_nlg.mjs`) |
| `sites/maladevi-research-xr/scripts/` | Asset setup (`setup_large_assets.mjs`), Blender export/integration scripts (`*.py`), Hostinger static packager (`build_hostinger_package.mjs`), and automated QA (`verify_*.mjs`) |
| `output/quest3-xr/project/assets/` | Base `LOD2` 3D temple geometry (238 gzipped `MXR1` batches, textures, `model.json`, and CC BY-SA 4.0 credits) |
| `output/thumbnails/` & `output/images.json` | Site photo archive thumbnails and attribution metadata |
| `output/blender-reconstruction/renders/` | 4 studio reference renders (`pillar.png`, `balcony.png`, `interior.png`, `site.png`) |
| `output/blender-reconstruction/research/reconstruction-evidence.csv` | Architectural & sculptural evidence register |
| `scripts/` & `simulations/` | Historical construction/weathering simulation schedules and Blender pipeline scripts |

---

## Verification & QA Scripts

From `sites/maladevi-research-xr/`:
```bash
node scripts/setup_large_assets.mjs --verify   # Verify >100 MB Drive assets + 33 detail-transport members
node scripts/verify_xai_and_assets.mjs         # Backend API, XAI & asset checks
node scripts/verify_timeline_continuity.mjs    # 9-phase historical timeline continuity checks
node scripts/verify_webxr_quest.mjs            # Meta Quest 2/3 WebXR controller & budget checks
```

---

## Model Integration Workflow

1. Source `.blend` modeling stays local on the modeler's machine (excluded via `.gitignore`).
2. Updated web-ready `.mxr.gz` / `.mxri.gz` / `.glb` / timeline assets are exported into `sites/maladevi-research-xr/public/assets/` (or `output/quest3-xr/project/assets/` for LOD2 base batches).
3. After any `public/assets/lod0/` mesh update, rebuild the ranged-HTTP detail bundles:
   ```bash
   node scripts/setup_large_assets.mjs --rebuild-transport
   ```
   (or `python scripts/build_detail_transport.py`).
4. If an updated binary exceeds 100 MB, upload it to the shared Google Drive folder and update its Drive file ID, byte size, and SHA-256 in `sites/maladevi-research-xr/scripts/setup_large_assets.mjs`.

---

## Attribution & Scientific Honesty

- Site photography retains original **CC BY-SA 4.0** credits in `output/quest3-xr/project/assets/CREDITS.txt`, `output/quest3-xr/project/assets/SOURCE-PHOTO-CREDITS.csv`, and `output/images.json`.
- Plan dimensions follow graphic-scale digitization (`3.048 / 135 m/px`) from *Encyclopaedia of Jaina Studies* Vol. 1, Fig. 58; heights and relief depths remain photo-informed estimates rather than a terrestrial LiDAR survey.
