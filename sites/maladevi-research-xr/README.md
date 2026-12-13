# Maladevi Temple · v57 Digital Heritage, WebXR & Explainable AI Platform

Full-stack research web application built on the canonical **v57** Blender master (`output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend`), preserving `v57` **100% untouched** (`SHA256: 3a6bbb3bd091069e292b0e82932f8240cbd2fba242b3729bafa7d883c8b8f083`).

## Quick Start (Local)

```powershell
cd sites/maladevi-research-xr
npm install
node scripts/setup_large_assets.mjs
node server/server.mjs
```

Open `http://localhost:8788` in Chrome, Edge, or a WebXR headset browser.

### Large Assets (`>100 MB` via Google Drive)

Two assets exceed GitHub's 100 MB per-file limit and are hosted in Google Drive (`Maladevi-Temple-Web-Large-Assets`):
- **Drive Folder:** https://drive.google.com/drive/folders/1PWgSnAvQetrsp_c8-Chzfr833XaGEHQt
- `public/assets/lod0/heroes/v57-lossless-porch-p3-p4.mxr.gz` (100.43 MiB)
- `public/assets/videos/maladevi-stage4-evolution-1080p.mp4` (182.58 MiB)

Running `node scripts/setup_large_assets.mjs` downloads both files into their exact paths, verifies their SHA-256 hashes, and builds `public/assets/detail-transport/detail-v11e-00..06.bin` + `index-v11e.json` locally from `public/assets/lod0/`.

If the Drive folder is restricted to invited team emails instead of public link access, download both files in your browser and run:
```powershell
node scripts/setup_large_assets.mjs --from-dir "<path-to-downloaded-folder>"
```

Verify all large assets and all 33 `detail-transport` members anytime with:
```powershell
node scripts/setup_large_assets.mjs --verify
```

## Architecture & Scientific Honesty Disclosures

- **Zero-Degradation Progressive Multi-LOD**:
  - **LOD2 Base Shell**: 238 spatial gzipped `MXR1` batches (`2,394,061` triangles across all `3,814` visible `v57` objects) for `<2s` startup and smooth VR/desktop frame rates.
  - **LOD0-Instanced (Lossless `v57`)**: `138,667,056` unreduced `v57` triangles rendered in 3 GPU `InstancedMesh` draw calls (`6.74 MB` gzipped).
  - **LOD0-Hero Carvings (Lossless `v57`)**: `15,538,858` unreduced float32 triangles across 8 streamable packs (including `06_V57_PROVISIONAL_IMG010_MIDDLE_TIER`, `v56` niche/reveal, `P4` collar/pot/capitals, `IMG086` third separator, `IMG109` scalloped cornice & north ribbed corbel, `v573` 12-course pediment, and `06_ROCK33` NW rock-cut partition).
- **Provenance & Metrology**:
  - Plan dimensions follow graphic-scale digitization (`3.048 / 135 m/px`) from *Encyclopaedia of Jaina Studies* Vol. 1, Fig. 58 (viewer p. 117 / printed p. 95); heights and relief depths are photo-informed estimates, not a `<±5 mm` physical terrestrial LiDAR survey.
  - Pre-loaded COLMAP photogrammetry point clouds (`702,220` points across exterior, interior, and hillside components) are diagnostic evidence layers; new `.ply`, `.xyz`, and `.glb` laser scans and camera meshes can be dropped directly into the **Scans & LOD0** tab.
  - The rejected Mirrored-North study (`09_OPTIONAL_MIRRORED_NORTH`) is disabled by default and accessible strictly inside **What-If Counterfactual Mode** with explicit disclosure that Fig. 58 proves the northwest corner is rock-cut.
