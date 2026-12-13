#!/usr/bin/env node
/**
 * Maladevi Research XR — Large Asset Setup & Detail Transport Builder
 *
 * Fetches the >100 MB assets stored in Google Drive (kept out of Git due to
 * GitHub's 100 MB per-file limit), verifies exact SHA-256 hashes, and
 * deterministically builds public/assets/detail-transport/detail-v11e-*.bin
 * + index-v11e.json from public/assets/lod0/ with zero external dependencies.
 *
 * Usage:
 *   node scripts/setup_large_assets.mjs
 *   node scripts/setup_large_assets.mjs --from-dir /path/to/downloaded-drive-folder
 *   node scripts/setup_large_assets.mjs --verify
 *   node scripts/setup_large_assets.mjs --rebuild-transport
 */

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, "..");
const ASSETS_DIR = path.join(APP_ROOT, "public", "assets");
const TRANSPORT_DIR = path.join(ASSETS_DIR, "detail-transport");

export const DRIVE_FOLDER_ID = "1PWgSnAvQetrsp_c8-Chzfr833XaGEHQt";
export const DRIVE_FOLDER_URL = `https://drive.google.com/drive/folders/${DRIVE_FOLDER_ID}`;

export const LARGE_ASSETS = [
  {
    name: "v57-lossless-porch-p3-p4.mxr.gz",
    relPath: "public/assets/lod0/heroes/v57-lossless-porch-p3-p4.mxr.gz",
    driveId: "1AD0f9KqtZFaTH7tWxBWll1sUTyU8Z3Ya",
    bytes: 105304327,
    sha256: "0d31519f280f27481f3e6f80bc6c20d0bfa10649534d7bb59851caedb5b5e59e",
    description: "Lossless v57 LOD0 porch pillars P3-P4 hero carving pack (100.4 MiB)",
  },
  {
    name: "maladevi-stage4-evolution-1080p.mp4",
    relPath: "public/assets/videos/maladevi-stage4-evolution-1080p.mp4",
    driveId: "1iFS_ZRb5QtAghMs74XPK190BUWWQ4NIL",
    bytes: 191445306,
    sha256: "31d61e915f5521cef5e51fd9b756a64cfef6796b685a587c78c12fe298eff421",
    description: "Stage 4 150s 1080p 24fps historical evolution film (182.6 MiB)",
  },
];

function formatMiB(bytes) {
  return `${(bytes / (1024 * 1024)).toFixed(2)} MiB`;
}

function sha256File(filePath) {
  return new Promise((resolve, reject) => {
    const hash = crypto.createHash("sha256");
    const stream = fs.createReadStream(filePath);
    stream.on("data", (chunk) => hash.update(chunk));
    stream.on("error", reject);
    stream.on("end", () => resolve(hash.digest("hex")));
  });
}

async function isAssetValid(asset, destPath) {
  if (!fs.existsSync(destPath)) return false;
  const stat = fs.statSync(destPath);
  if (stat.size !== asset.bytes) return false;
  const actual = await sha256File(destPath);
  return actual.toLowerCase() === asset.sha256.toLowerCase();
}

function parseDriveConfirmForm(html) {
  const actionMatch = html.match(/action="(https:\/\/[^"]*drive\.usercontent\.google\.com\/download[^"]*)"/i);
  if (!actionMatch) return null;
  const url = new URL(actionMatch[1].replace(/&amp;/g, "&"));
  const inputRe = /<input[^>]+type="hidden"[^>]*>/gi;
  for (const tag of html.match(inputRe) || []) {
    const nameMatch = tag.match(/name="([^"]+)"/i);
    const valMatch = tag.match(/value="([^"]*)"/i);
    if (nameMatch && valMatch) {
      url.searchParams.set(nameMatch[1], valMatch[1].replace(/&amp;/g, "&"));
    }
  }
  return url.toString();
}

async function downloadFromGoogleDrive(asset, destPath) {
  const partPath = `${destPath}.part`;
  fs.mkdirSync(path.dirname(destPath), { recursive: true });

  const initialUrl = `https://drive.usercontent.google.com/download?id=${encodeURIComponent(asset.driveId)}&export=download&confirm=t`;
  let res = await fetch(initialUrl, {
    redirect: "follow",
    headers: { "User-Agent": "MaladeviAssetSetup/1.0" },
  });

  if (!res.ok) {
    throw new Error(`HTTP ${res.status} downloading ${asset.name} from Google Drive`);
  }

  let contentType = (res.headers.get("content-type") || "").toLowerCase();
  if (contentType.includes("text/html")) {
    const html = await res.text();
    const confirmUrl = parseDriveConfirmForm(html);
    if (!confirmUrl) {
      const looksRestricted =
        /accounts\.google\.com|ServiceLogin|Sign in|AccessDenied|Request access/i.test(html);
      if (looksRestricted) {
        throw new Error(
          `Google Drive returned a sign-in / access-restricted page for ${asset.name}.\n` +
          `Either:\n` +
          `  1) Ask the repo owner to set "${DRIVE_FOLDER_URL}" sharing to "Anyone with the link (Viewer)", OR\n` +
          `  2) Download the files manually in your browser from:\n` +
          `     ${DRIVE_FOLDER_URL}\n` +
          `     and run:\n` +
          `     node scripts/setup_large_assets.mjs --from-dir "<path-to-downloaded-folder>"`
        );
      }
      throw new Error(`Unexpected HTML response from Google Drive for ${asset.name}`);
    }
    res = await fetch(confirmUrl, {
      redirect: "follow",
      headers: { "User-Agent": "MaladeviAssetSetup/1.0" },
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status} downloading ${asset.name} after confirmation`);
    }
    contentType = (res.headers.get("content-type") || "").toLowerCase();
    if (contentType.includes("text/html")) {
      throw new Error(`Google Drive still returned HTML instead of binary for ${asset.name}`);
    }
  }

  if (!res.body) {
    throw new Error(`Empty response stream for ${asset.name}`);
  }

  let downloaded = 0;
  let lastLoggedPct = -10;
  const hash = crypto.createHash("sha256");

  const nodeStream = Readable.fromWeb(res.body);
  nodeStream.on("data", (chunk) => {
    downloaded += chunk.length;
    hash.update(chunk);
    const pct = Math.floor((downloaded / asset.bytes) * 100);
    if (pct >= lastLoggedPct + 10) {
      lastLoggedPct = pct;
      process.stdout.write(`  ... ${asset.name}: ${Math.min(pct, 100)}% (${formatMiB(downloaded)} / ${formatMiB(asset.bytes)})\n`);
    }
  });

  try {
    await pipeline(nodeStream, fs.createWriteStream(partPath));
  } catch (err) {
    fs.rmSync(partPath, { force: true });
    throw err;
  }

  const actualSha = hash.digest("hex");
  if (downloaded !== asset.bytes || actualSha.toLowerCase() !== asset.sha256.toLowerCase()) {
    fs.rmSync(partPath, { force: true });
    throw new Error(
      `Integrity mismatch for ${asset.name}: got ${downloaded} bytes (sha256 ${actualSha}), ` +
      `expected ${asset.bytes} bytes (sha256 ${asset.sha256})`
    );
  }

  fs.renameSync(partPath, destPath);
}

async function copyFromLocalDir(asset, fromDir, destPath) {
  const candidates = [
    path.join(fromDir, asset.name),
    path.join(fromDir, asset.relPath),
  ];
  const srcPath = candidates.find((p) => fs.existsSync(p) && fs.statSync(p).isFile());
  if (!srcPath) {
    throw new Error(`Could not find ${asset.name} inside ${fromDir}`);
  }
  fs.mkdirSync(path.dirname(destPath), { recursive: true });
  fs.copyFileSync(srcPath, destPath);
  const ok = await isAssetValid(asset, destPath);
  if (!ok) {
    fs.rmSync(destPath, { force: true });
    throw new Error(`Copied ${srcPath} failed SHA-256 / size check (expected ${asset.sha256})`);
  }
}

function getDetailSpecPaths() {
  const scene = JSON.parse(fs.readFileSync(path.join(ASSETS_DIR, "v57-scene-graph.json"), "utf8"));
  const manifest = JSON.parse(fs.readFileSync(path.join(ASSETS_DIR, "hyperdetail-packs.json"), "utf8"));
  const specs = [
    ...(scene.lod0_heroes || []),
    ...(scene.lod0_instanced || []),
    ...(manifest.packs || []),
  ];
  return [...new Set(specs.map((s) => s.file))].sort();
}

function readExactSync(fd, length, position) {
  const buf = Buffer.allocUnsafe(length);
  let totalRead = 0;
  while (totalRead < length) {
    const n = fs.readSync(fd, buf, totalRead, length - totalRead, position + totalRead);
    if (n <= 0) break;
    totalRead += n;
  }
  return { buf, bytesRead: totalRead };
}

function writeExactSync(fd, data, position) {
  let totalWritten = 0;
  while (totalWritten < data.length) {
    const n = fs.writeSync(fd, data, totalWritten, data.length - totalWritten, position + totalWritten);
    if (n <= 0) throw new Error("Short write while packing detail-transport bundle");
    totalWritten += n;
  }
}

export function verifyDetailTransport(transportDir = TRANSPORT_DIR) {
  const indexPath = path.join(transportDir, "index-v11e.json");
  if (!fs.existsSync(indexPath)) {
    return { ok: false, reason: "index-v11e.json missing" };
  }
  const index = JSON.parse(fs.readFileSync(indexPath, "utf8"));
  const expectedPaths = getDetailSpecPaths();
  if (Object.keys(index).length !== expectedPaths.length) {
    return { ok: false, reason: `index has ${Object.keys(index).length} entries, expected ${expectedPaths.length}` };
  }

  const fdCache = new Map();
  try {
    for (const rel of expectedPaths) {
      const entry = index[rel];
      if (!entry) return { ok: false, reason: `missing index entry for ${rel}` };
      const bundlePath = path.join(transportDir, entry.bundle);
      if (!fs.existsSync(bundlePath)) {
        return { ok: false, reason: `missing bundle ${entry.bundle}` };
      }
      let fd = fdCache.get(bundlePath);
      if (fd === undefined) {
        fd = fs.openSync(bundlePath, "r");
        fdCache.set(bundlePath, fd);
      }
      const { buf, bytesRead } = readExactSync(fd, entry.length, entry.offset);
      if (bytesRead !== entry.length) {
        return { ok: false, reason: `short read for ${rel} in ${entry.bundle}` };
      }
      const actualSha = crypto.createHash("sha256").update(buf).digest("hex");
      if (actualSha !== entry.sha256) {
        return { ok: false, reason: `SHA-256 mismatch for ${rel} in ${entry.bundle}` };
      }
      const srcPath = path.join(ASSETS_DIR, rel);
      if (fs.existsSync(srcPath)) {
        const srcStat = fs.statSync(srcPath);
        if (srcStat.size !== entry.length) {
          return { ok: false, reason: `source size changed for ${rel}` };
        }
      }
    }
    return { ok: true, count: expectedPaths.length };
  } finally {
    for (const fd of fdCache.values()) {
      try { fs.closeSync(fd); } catch {}
    }
  }
}

/**
 * Deterministically builds detail-v11e-00..NN.bin and index-v11e.json from
 * public/assets/lod0/* (matches scripts/build_detail_transport.py byte-for-byte).
 */
export function buildDetailTransport(transportDir = TRANSPORT_DIR) {
  fs.mkdirSync(transportDir, { recursive: true });
  const paths = getDetailSpecPaths();
  const sources = new Map();
  for (const rel of paths) {
    const full = path.join(ASSETS_DIR, rel);
    if (!fs.existsSync(full)) {
      throw new Error(`Missing source LOD0 member required to build detail-transport: public/assets/${rel}`);
    }
    sources.set(rel, fs.statSync(full).size);
  }

  const sortedDesc = [...sources.entries()].sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0;
  });

  const groups = [];
  for (const [name, size] of sortedDesc) {
    if (size < 1_000_000) continue;
    let group = groups.find((g) => g.total + size <= 110_000_000);
    if (!group) {
      group = { total: 0, paths: [] };
      groups.push(group);
    }
    group.total += size;
    group.paths.push(name);
  }

  const smallPaths = paths.filter((p) => sources.get(p) < 1_000_000);
  const small = {
    total: smallPaths.reduce((acc, p) => acc + sources.get(p), 0),
    paths: smallPaths,
  };

  const index = {};
  const allGroups = [small, ...groups];
  for (let number = 0; number < allGroups.length; number++) {
    const group = allGroups[number];
    if (!group.paths.length) continue;
    const bundleName = `detail-v11e-${String(number).padStart(2, "0")}.bin`;
    const bundlePath = path.join(transportDir, bundleName);
    const fd = fs.openSync(bundlePath, "w");
    let offset = 0;
    try {
      for (const rel of group.paths) {
        const data = fs.readFileSync(path.join(ASSETS_DIR, rel));
        if (data.length < 2 || data[0] !== 0x1f || data[1] !== 0x8b) {
          throw new Error(`Source is not a gzip member: ${rel}`);
        }
        const digest = crypto.createHash("sha256").update(data).digest("hex");
        index[rel] = {
          bundle: bundleName,
          offset,
          length: data.length,
          whole: number === 0,
          sha256: digest,
        };
        writeExactSync(fd, data, offset);
        offset += data.length;
      }
    } finally {
      fs.closeSync(fd);
    }
    console.log(`  Built ${bundleName} (${formatMiB(offset)}, ${group.paths.length} members)`);
  }

  fs.writeFileSync(path.join(transportDir, "index-v11e.json"), `${JSON.stringify(index, null, 2)}`, "utf8");
  const check = verifyDetailTransport(transportDir);
  if (!check.ok) {
    throw new Error(`Post-build verification failed: ${check.reason}`);
  }
  console.log(`  [OK] Verified all ${check.count} detail-transport members.`);
}

async function main() {
  const args = process.argv.slice(2);
  const verifyOnly = args.includes("--verify");
  const skipTransport = args.includes("--skip-transport");
  const rebuildTransport = args.includes("--rebuild-transport");
  const fromDirIdx = args.indexOf("--from-dir");
  const fromDir = fromDirIdx >= 0 ? args[fromDirIdx + 1] : process.env.MALADEVI_LARGE_ASSETS_DIR || null;

  if (fromDirIdx >= 0 && !fromDir) {
    console.error("Error: --from-dir requires a directory path.");
    process.exit(1);
  }

  console.log("Maladevi Temple Research XR — Large Assets Setup");
  console.log(`Google Drive folder: ${DRIVE_FOLDER_URL}\n`);

  let missingCount = 0;
  for (const asset of LARGE_ASSETS) {
    const destPath = path.join(APP_ROOT, asset.relPath);
    if (await isAssetValid(asset, destPath)) {
      console.log(`[OK] ${asset.relPath} (${formatMiB(asset.bytes)}, SHA-256 verified)`);
      continue;
    }
    if (verifyOnly) {
      console.error(`[MISSING/INVALID] ${asset.relPath}`);
      missingCount++;
      continue;
    }
    if (fromDir) {
      console.log(`[COPY] ${asset.name} from ${fromDir} -> ${asset.relPath}`);
      await copyFromLocalDir(asset, path.resolve(fromDir), destPath);
      console.log(`[OK] ${asset.relPath} verified.`);
    } else {
      console.log(`[DOWNLOAD] ${asset.name} (${formatMiB(asset.bytes)}) -> ${asset.relPath}`);
      await downloadFromGoogleDrive(asset, destPath);
      console.log(`[OK] ${asset.relPath} downloaded & SHA-256 verified.`);
    }
  }

  if (verifyOnly) {
    if (!skipTransport) {
      const check = verifyDetailTransport();
      if (check.ok) {
        console.log(`[OK] public/assets/detail-transport/ (${check.count}/${check.count} members SHA-256 verified)`);
      } else {
        console.error(`[MISSING/INVALID] public/assets/detail-transport/: ${check.reason}`);
        missingCount++;
      }
    }
    if (missingCount > 0) {
      console.error(`\nVerification failed (${missingCount} issue(s)). Run: npm run setup:assets`);
      process.exit(1);
    }
    console.log("\nAll large assets and detail-transport bundles are present and verified.");
    return;
  }

  if (!skipTransport) {
    console.log("\nChecking ranged-HTTP detail-transport bundles...");
    const existing = rebuildTransport ? { ok: false, reason: "forced rebuild" } : verifyDetailTransport();
    if (existing.ok) {
      console.log(`[OK] public/assets/detail-transport/ already up to date (${existing.count}/${existing.count} verified).`);
    } else {
      console.log(`[BUILD] Packing public/assets/detail-transport/ from public/assets/lod0/ (${existing.reason})...`);
      buildDetailTransport();
    }
  }

  console.log("\nDone! Start the local web app with:\n  npm start\nThen open http://localhost:8788");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => {
    console.error(`\nERROR: ${err.message}`);
    process.exit(1);
  });
}
