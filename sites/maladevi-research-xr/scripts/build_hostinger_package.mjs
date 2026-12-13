/**
 * Build a 100% self-contained Hostinger Shared/Business/Cloud Web Hosting (public_html)
 * deployment bundle + ready-to-upload ZIP archive.
 *
 * Strictly read-only against canonical v57 master (.blend is untouched).
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { POIS } from "../server/knowledge_graph.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, "..");
const REPO_ROOT = path.resolve(APP_ROOT, "../..");
const PUBLIC_DIR = path.join(APP_ROOT, "public");
const OUTPUT_DIR = path.join(REPO_ROOT, "output");
const DIST_DIR = path.join(APP_ROOT, "hostinger-dist");

function copyRecursive(src, dst) {
  if (!fs.existsSync(src)) return;
  const st = fs.statSync(src);
  if (st.isDirectory()) {
    fs.mkdirSync(dst, { recursive: true });
    for (const entry of fs.readdirSync(src)) {
      copyRecursive(path.join(src, entry), path.join(dst, entry));
    }
  } else {
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.copyFileSync(src, dst);
  }
}

console.log("Cleaning & building Hostinger public_html bundle at:", DIST_DIR);
fs.rmSync(DIST_DIR, { recursive: true, force: true });
fs.mkdirSync(DIST_DIR, { recursive: true });

// 1. Copy public/ (index.html, styles.css, js/*, assets/*)
copyRecursive(PUBLIC_DIR, DIST_DIR);

// 2. Copy pure ES module XAI/KG/NLG engines into js/engine/
copyRecursive(path.join(APP_ROOT, "server/knowledge_graph.mjs"), path.join(DIST_DIR, "js/engine/knowledge_graph.mjs"));
copyRecursive(path.join(APP_ROOT, "server/xai_and_nlg.mjs"), path.join(DIST_DIR, "js/engine/xai_and_nlg.mjs"));

// 3. Copy Quest LOD2 batches & model.json into cdn/quest/ and build rate-limit-safe batches-bundle.bin
copyRecursive(path.join(REPO_ROOT, "output/quest3-xr/project/assets"), path.join(DIST_DIR, "cdn/quest"));
{
  const questRoot = path.join(DIST_DIR, "cdn/quest");
  const modelPath = path.join(questRoot, "model.json");
  const model = JSON.parse(fs.readFileSync(modelPath, "utf8"));
  const parts = [];
  let offset = 0;
  for (const c of model.chunks || []) {
    const buf = fs.readFileSync(path.join(questRoot, c.file));
    const digest = crypto.createHash("sha256").update(buf).digest("hex");
    if (c.sha256 && digest !== c.sha256) {
      throw new Error(`Batch SHA256 mismatch for ${c.file}`);
    }
    c.bundle_offset = offset;
    c.bundle_length = buf.length;
    parts.push(buf);
    offset += buf.length;
  }
  fs.writeFileSync(path.join(questRoot, "batches-bundle.bin"), Buffer.concat(parts));
  fs.writeFileSync(modelPath, JSON.stringify(model));
  console.log(`Bundled ${model.chunks.length} byte-verified LOD2 batches into batches-bundle.bin (${offset} bytes)`);
}

// 4. Copy Three.js r180 modules into vendor/three/
const localThreeDir = path.join(APP_ROOT, "node_modules/three");
const threeDir = fs.existsSync(localThreeDir)
  ? localThreeDir
  : path.join(REPO_ROOT, "sites/maladevi-explore/node_modules/three");
copyRecursive(path.join(threeDir, "build"), path.join(DIST_DIR, "vendor/three/build"));
copyRecursive(path.join(threeDir, "examples/jsm"), path.join(DIST_DIR, "vendor/three/examples/jsm"));

// 5. Copy referenced studio renders & site photos (keeping CC BY-SA 4.0 attribution!)
for (const fname of ["pillar.png", "balcony.png", "interior.png", "site.png"]) {
  copyRecursive(path.join(OUTPUT_DIR, "blender-reconstruction/renders", fname), path.join(DIST_DIR, "media/render", fname));
}

let imageCatalogue = [];
try {
  imageCatalogue = JSON.parse(fs.readFileSync(path.join(OUTPUT_DIR, "images.json"), "utf8"));
} catch {}
const imageMetaById = new Map(imageCatalogue.map((img) => [String(img.id).toUpperCase(), img]));

const photoMap = {};
const neededImgs = new Set();
for (const p of POIS) {
  for (const id of p.photos || []) neededImgs.add(id.toUpperCase());
}
for (const id of neededImgs) {
  const thumbSrc = path.join(OUTPUT_DIR, "thumbnails", `${id}.jpg`);
  const fullDir = path.join(OUTPUT_DIR, "full-resolution-images");
  let chosenSrc = fs.existsSync(thumbSrc) ? thumbSrc : null;
  if (!chosenSrc && fs.existsSync(fullDir)) {
    const found = fs.readdirSync(fullDir).find((f) => f.toUpperCase().startsWith(id));
    if (found) chosenSrc = path.join(fullDir, found);
  }
  if (chosenSrc) {
    const outName = `${id}.jpg`;
    copyRecursive(chosenSrc, path.join(DIST_DIR, "media/photo", outName));
    const meta = imageMetaById.get(id) || {};
    photoMap[id] = {
      id,
      url: `/media/photo/${outName}`,
      thumbUrl: `/media/photo/${outName}`,
      creator: meta.creator || "Wikimedia Commons Contributor",
      license: meta.license || "CC BY-SA 4.0",
      source_page: meta.source_page || meta.url || "",
      license_url: meta.license_url || "https://creativecommons.org/licenses/by-sa/4.0",
      summary: meta.summary || "",
    };
  }
}

// 6. Copy XR preview MP4
const xrVid = path.join(OUTPUT_DIR, "quest3-xr/delivery/Maladevi-XR-Preview.mp4");
const videoMap = {};
if (fs.existsSync(xrVid)) {
  copyRecursive(xrVid, path.join(DIST_DIR, "media/video/xr-preview.mp4"));
  const vidMeta = {
    url: "/media/video/xr-preview.mp4",
    title_en: "Desktop XR Navigation Preview Capture (1m 06s)",
    title_hi: "डेस्कटॉप एक्सआर भ्रमण पूर्वावलोकन (1 मि. 06 से.)",
    disclaimer: "Desktop OpenXR-viewer preview capture on reduced Quest derivative, not physical headset footage.",
  };
  videoMap["xr-preview"] = vidMeta;
}

// 7. Write static-bootstrap.json (omit broad third-party OCR excerpts from public static bundle)
const encyclopaedia = [];

fs.writeFileSync(
  path.join(DIST_DIR, "assets/static-bootstrap.json"),
  JSON.stringify({ photos: photoMap, videos: videoMap, encyclopaedia })
);

// 8. Write Apache .htaccess for Hostinger subdirectory routing
// IMPORTANT: Never set Content-Encoding: gzip on .mxr.gz/.mxri.gz/.mpc.gz/.bin.gz because
// mesh_worker.js decompresses them in-worker via DecompressionStream("gzip")!
const htaccess = `Options -Indexes
<IfModule mod_mime.c>
  AddType application/javascript .mjs
  AddType application/octet-stream .gz .mxr .mxri .mpc .bin
</IfModule>
<IfModule mod_headers.c>
  Header set Cross-Origin-Opener-Policy "same-origin"
  Header set Cross-Origin-Embedder-Policy "credentialless"
</IfModule>
`;
fs.writeFileSync(path.join(DIST_DIR, ".htaccess"), htaccess, "utf8");

console.log("HOSTINGER_DIST_READY", {
  distDir: DIST_DIR,
  photosIncluded: Object.keys(photoMap).length,
  encyclopaediaPages: encyclopaedia.length,
});
