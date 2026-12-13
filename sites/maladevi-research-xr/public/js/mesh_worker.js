/**
 * Dedicated Off-Main-Thread Geometry Decompression & Normal-Winding Web Worker.
 *
 * Fetches .mxr.gz / .mxri.gz / .mpc.gz in background threads, decompresses gzip via
 * DecompressionStream, aligns triangle CCW winding to outward vertex normals in C-speed
 * typed arrays, and returns Transferable ArrayBuffers with ZERO main-thread blocking!
 */

let bundlePromise;
let detailIndexPromise;
const sharedDetailFiles = new Map();

async function fetchGeometry(url, options) {
  const retryable = new Set([429, 502, 503, 504]);
  for (let attempt = 0; ; attempt++) {
    const response = await fetch(url, options);
    if (response.ok) return response;
    if (!retryable.has(response.status) || attempt === 3) {
      await response.body?.cancel();
      throw new Error(`HTTP ${response.status} for ${url}`);
    }
    const header = response.headers.get("Retry-After");
    const advised = !header ? 0 : Number.isFinite(Number(header))
      ? 1000 * Number(header) : Date.parse(header) - Date.now();
    await response.body?.cancel();
    if (advised > 30_000) throw new Error(`HTTP ${response.status} for ${url}; retry later`);
    const wait = Math.max(advised || 0, 1400 * (2 ** attempt)) + 300 * Math.random();
    await new Promise(resolve => setTimeout(resolve, wait));
  }
}

async function detailBytes(url) {
  const key = new URL(url, self.location.href).pathname.replace(/^\/assets\//, "");
  if (!key.startsWith("lod0/")) return null;
  if (!detailIndexPromise) {
    detailIndexPromise = fetchGeometry("/assets/detail-transport/index-v11e.json")
      .then(response => response.json())
      .catch(error => {
        if (/HTTP 404\b/.test(String(error?.message || ""))) {
          return {};
        }
        detailIndexPromise = null;
        throw error;
      });
  }
  const source = (await detailIndexPromise)[key];
  if (!source) return null;
  const { bundle, offset, length, whole } = source;
  if (!/^detail-v11e-\d{2}\.bin$/.test(bundle) || !Number.isSafeInteger(offset) || offset < 0 ||
      !Number.isSafeInteger(length) || length <= 0) throw new Error("Invalid detail bundle entry");
  const path = `/assets/detail-transport/${bundle}`;
  if (whole) {
    if (!sharedDetailFiles.has(path)) {
      const download = fetchGeometry(path).then(response => response.arrayBuffer()).catch(error => {
        sharedDetailFiles.delete(path);
        throw error;
      });
      sharedDetailFiles.set(path, download);
    }
    const bytes = await sharedDetailFiles.get(path);
    if (offset + length > bytes.byteLength) throw new Error("Incomplete detail bundle");
    return new Blob([bytes.slice(offset, offset + length)]).stream();
  }
  const end = offset + length - 1;
  const response = await fetchGeometry(path, { headers: { Range: `bytes=${offset}-${end}` } });
  if (response.status !== 206 ||
      !response.headers.get("Content-Range")?.startsWith(`bytes ${offset}-${end}/`)) {
    await response.body?.cancel();
    throw new Error("The server did not return the requested detail range");
  }
  return response.body;
}

async function fetchAndGunzip(url) {
  if (url.includes("/batches-bundle.bin")) {
    const [base, fragment] = url.split("#");
    const [offset, length] = (fragment || "").split(":").map(Number);
    if (!Number.isSafeInteger(offset) || !Number.isSafeInteger(length) || offset < 0 || length <= 0) {
      throw new Error("Invalid geometry bundle range");
    }
    bundlePromise ||= fetchGeometry(base).then(response => response.arrayBuffer()).catch(error => {
      bundlePromise = null;
      throw error;
    });
    const data = await bundlePromise;
    if (offset + length > data.byteLength) throw new Error("Geometry bundle is incomplete");
    if (typeof DecompressionStream === "undefined") {
      throw new Error("This browser cannot decompress the geometry bundle");
    }
    return await new Response(
      new Blob([data.slice(offset, offset + length)]).stream().pipeThrough(new DecompressionStream("gzip"))
    ).arrayBuffer();
  }
  const stream = await detailBytes(url) || (await fetchGeometry(url)).body;
  if (typeof DecompressionStream !== "undefined" && stream) {
    const ds = new DecompressionStream("gzip");
    return await new Response(stream.pipeThrough(ds)).arrayBuffer();
  }
  throw new Error("This browser cannot decompress the geometry");
}

function sanitizeNormals(pos, nor, rawIdx) {
  const ni = rawIdx.length;
  for (let t = 0; t < ni; t += 3) {
    const i0 = rawIdx[t] * 3;
    const i1 = rawIdx[t + 1] * 3;
    const i2 = rawIdx[t + 2] * 3;
    const n0Bad = nor[i0] * nor[i0] + nor[i0 + 1] * nor[i0 + 1] + nor[i0 + 2] * nor[i0 + 2] < 1e-6;
    const n1Bad = nor[i1] * nor[i1] + nor[i1 + 1] * nor[i1 + 1] + nor[i1 + 2] * nor[i1 + 2] < 1e-6;
    const n2Bad = nor[i2] * nor[i2] + nor[i2 + 1] * nor[i2 + 1] + nor[i2 + 2] * nor[i2 + 2] < 1e-6;
    if (n0Bad || n1Bad || n2Bad) {
      const ax = pos[i1] - pos[i0], ay = pos[i1 + 1] - pos[i0 + 1], az = pos[i1 + 2] - pos[i0 + 2];
      const bx = pos[i2] - pos[i0], by = pos[i2 + 1] - pos[i0 + 1], bz = pos[i2 + 2] - pos[i0 + 2];
      let gx = ay * bz - az * by;
      let gy = az * bx - ax * bz;
      let gz = ax * by - ay * bx;
      const gl = Math.hypot(gx, gy, gz);
      if (gl > 1e-10) {
        gx /= gl; gy /= gl; gz /= gl;
      } else {
        gx = 0; gy = 1; gz = 0;
      }
      if (n0Bad) { nor[i0] = gx; nor[i0 + 1] = gy; nor[i0 + 2] = gz; }
      if (n1Bad) { nor[i1] = gx; nor[i1 + 1] = gy; nor[i1 + 2] = gz; }
      if (n2Bad) { nor[i2] = gx; nor[i2 + 1] = gy; nor[i2 + 2] = gz; }
    }
  }
  for (let i = 0; i < nor.length; i += 3) {
    const l = Math.hypot(nor[i], nor[i + 1], nor[i + 2]);
    if (!Number.isFinite(l) || l < 1e-6) {
      nor[i] = 0; nor[i + 1] = 1; nor[i + 2] = 0;
    } else if (Math.abs(l - 1) > 1e-3) {
      nor[i] /= l; nor[i + 1] /= l; nor[i + 2] /= l;
    }
  }
}

function alignWindingCCW(pos, nor, rawIdx, swapInitial, sign = 1) {
  const ni = rawIdx.length;
  const out = new Uint32Array(ni);
  for (let t = 0; t < ni; t += 3) {
    const i0 = rawIdx[t];
    const i1 = swapInitial ? rawIdx[t + 2] : rawIdx[t + 1];
    const i2 = swapInitial ? rawIdx[t + 1] : rawIdx[t + 2];

    const i03 = i0 * 3, i13 = i1 * 3, i23 = i2 * 3;
    const ax = pos[i13] - pos[i03], ay = pos[i13 + 1] - pos[i03 + 1], az = pos[i13 + 2] - pos[i03 + 2];
    const bx = pos[i23] - pos[i03], by = pos[i23 + 1] - pos[i03 + 1], bz = pos[i23 + 2] - pos[i03 + 2];
    const gx = ay * bz - az * by;
    const gy = az * bx - ax * bz;
    const gz = ax * by - ay * bx;
    const dot = (gx * nor[i03] + gy * nor[i03 + 1] + gz * nor[i03 + 2]) * sign;

    out[t] = i0;
    if (dot >= 0) {
      out[t + 1] = i1;
      out[t + 2] = i2;
    } else {
      out[t + 1] = i2;
      out[t + 2] = i1;
    }
  }
  return out;
}

self.onmessage = async (ev) => {
  const { jobId, kind, url } = ev.data;
  try {
    const buf = await fetchAndGunzip(url);
    const dv = new DataView(buf);

    if (kind === "lod2" || kind === "hero") {
      const nv = dv.getUint32(4, true);
      const ni = dv.getUint32(8, true);
      const posView = new Float32Array(buf, 12, nv * 3);
      const norView = new Float32Array(buf, 12 + nv * 12, nv * 3);
      const idxView = new Uint32Array(buf, 12 + nv * 24, ni);

      const pos = new Float32Array(posView);
      const nor = new Float32Array(norView);
      sanitizeNormals(pos, nor, idxView);
      const idx = alignWindingCCW(pos, nor, idxView, kind === "lod2", 1);

      // Compute tight AABB in worker so main thread skips bounding computation!
      let minX = Infinity, minY = Infinity, minZ = Infinity;
      let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
      for (let i = 0; i < pos.length; i += 3) {
        const x = pos[i], y = pos[i + 1], z = pos[i + 2];
        if (x < minX) minX = x; if (x > maxX) maxX = x;
        if (y < minY) minY = y; if (y > maxY) maxY = y;
        if (z < minZ) minZ = z; if (z > maxZ) maxZ = z;
      }

      self.postMessage(
        {
          jobId,
          ok: true,
          nv,
          ni,
          bounds: [minX, minY, minZ, maxX, maxY, maxZ],
          posBuf: pos.buffer,
          norBuf: nor.buffer,
          idxBuf: idx.buffer,
        },
        [pos.buffer, nor.buffer, idx.buffer]
      );
      return;
    }

    if (kind === "instanced") {
      const nv = dv.getUint32(4, true);
      const ni = dv.getUint32(8, true);
      const nPos = dv.getUint32(12, true);
      const nNeg = dv.getUint32(16, true);

      let offset = 20;
      const pos = new Float32Array(new Float32Array(buf, offset, nv * 3));
      offset += nv * 12;
      const nor = new Float32Array(new Float32Array(buf, offset, nv * 3));
      offset += nv * 12;
      const rawIdx = new Uint32Array(buf, offset, ni);
      offset += ni * 4;
      sanitizeNormals(pos, nor, rawIdx);

      const idxPos = nPos > 0 ? alignWindingCCW(pos, nor, rawIdx, false, 1) : new Uint32Array(0);
      const idxNeg = nNeg > 0 ? alignWindingCCW(pos, nor, rawIdx, false, -1) : new Uint32Array(0);

      const posMats = nPos > 0 ? new Float32Array(new Float32Array(buf, offset, nPos * 16)) : new Float32Array(0);
      offset += nPos * 64;
      const negMats = nNeg > 0 ? new Float32Array(new Float32Array(buf, offset, nNeg * 16)) : new Float32Array(0);

      // Compute local mesh radius for fast screen-space error & frustum culling
      let maxR2 = 0;
      for (let i = 0; i < pos.length; i += 3) {
        const r2 = pos[i] * pos[i] + pos[i + 1] * pos[i + 1] + pos[i + 2] * pos[i + 2];
        if (r2 > maxR2) maxR2 = r2;
      }

      self.postMessage(
        {
          jobId,
          ok: true,
          nv,
          ni,
          nPos,
          nNeg,
          localRadius: Math.sqrt(maxR2),
          posBuf: pos.buffer,
          norBuf: nor.buffer,
          idxPosBuf: idxPos.buffer,
          idxNegBuf: idxNeg.buffer,
          posMatsBuf: posMats.buffer,
          negMatsBuf: negMats.buffer,
        },
        [pos.buffer, nor.buffer, idxPos.buffer, idxNeg.buffer, posMats.buffer, negMats.buffer]
      );
      return;
    }

    if (kind === "pointcloud") {
      const count = dv.getUint32(4, true);
      const pos = new Float32Array(new Float32Array(buf, 8, count * 3));
      const rgbU8 = new Uint8Array(buf, 8 + count * 12, count * 3);
      const colors = new Float32Array(count * 3);
      for (let i = 0; i < count * 3; i++) colors[i] = rgbU8[i] / 255;

      self.postMessage(
        { jobId, ok: true, count, posBuf: pos.buffer, colBuf: colors.buffer },
        [pos.buffer, colBufTransfer(colors)]
      );
    }
  } catch (err) {
    self.postMessage({ jobId, ok: false, error: err.message || String(err) });
  }
};

function colBufTransfer(arr) {
  return arr.buffer;
}
