"""Stage 4 Orchestrator: Build 3,600-Frame Continuous Evolution Timeline, Preflight & Resumable 1080p Render + Encode.

Workspace: c:\\Users\\sriva\\Documents\\ChatGPT\\Maladevi
Target Deliverable:
  renders/stage_4_1080p/Maladevi_Temple_Historical_Evolution_1080p_24fps.mp4
  - 1920x1080, 24 FPS, 150.00 seconds (3,600 frames), H.264 25 Mbps, yuv420p, faststart

Governance:
  - Always restores cleanly from the approved Stage 1+3 backup ZIP before running mod_03 + mod_04
    (guarantees 100% deterministic, idempotent canonical .blend builds).
  - Enforces per-process `bpy.context.preferences.filepaths.save_version = 0` (ZERO .blend1 files).
  - Fresh-reopen verification in a new Blender process (`--factory-startup --python-exit-code 1`).
  - 100% crash-resumable batched rendering (`animation=True`, 180f/batch default) with PNG IHDR+IEND
    validation, GPU thermal cooldown (>79 C), and C: disk headroom guard (<10 GB pause).

Usage:
    python scripts/stage4/run_stage4_build_and_render.py build-and-preflight
    python scripts/stage4/run_stage4_build_and_render.py preflight-only
    python scripts/stage4/run_stage4_build_and_render.py render-batch --start-frame 1 --end-frame 900 --batch-size 180
    python scripts/stage4/run_stage4_build_and_render.py render-all-and-encode --batch-size 180
    python scripts/stage4/run_stage4_build_and_render.py encode-only
"""

from __future__ import annotations

import argparse
import ctypes
import datetime
import hashlib
import json
import os
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path
from typing import Any

WORKSPACE = Path(r"c:\Users\sriva\Documents\ChatGPT\Maladevi")
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")
FFMPEG_EXE = Path(r"C:\ffmpeg\bin\ffmpeg.exe")
FFPROBE_EXE = Path(r"C:\ffmpeg\bin\ffprobe.exe")
FONT_FILE_FFMPEG = "C\\:/Windows/Fonts/segoeui.ttf"

CANONICAL_BLEND = WORKSPACE / "output" / "blender-reconstruction" / "Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
STAGE13_BACKUP_ZIP = WORKSPACE / "backups" / "stage_1_3_upgraded_2026-11-26" / "blender_upgraded_backup.zip"
STAGE13_BACKUP_MEMBER = "output/blender-reconstruction/Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend"
EXPECTED_STAGE13_SHA256 = "702550749aa3a15877d585ac70ee14404f1e932a33fd1b379bfaf4cffd8ee13b"

STAGE4_SCRIPTS_DIR = Path(__file__).resolve().parent
LOGS_DIR = WORKSPACE / "logs"
STAGE4_OUT_DIR = WORKSPACE / "renders" / "stage_4_1080p"
FRAMES_DIR = STAGE4_OUT_DIR / "frames"
KEYFRAMES_DIR = STAGE4_OUT_DIR / "keyframes_check"
FINAL_MP4 = STAGE4_OUT_DIR / "Maladevi_Temple_Historical_Evolution_1080p_24fps.mp4"

PROGRESS_JSON = LOGS_DIR / "stage_4_render_progress.json"
RENDER_LOG = LOGS_DIR / "stage_4_render.log"

TOTAL_FRAMES = 3600
FPS = 24
RES_X = 1920
RES_Y = 1080
EEVEE_SAMPLES = 16
PNG_COMPRESSION = 85

PREFLIGHT_KEYFRAMES: list[tuple[int, str]] = [
    (1, "Phase 1 — Original uncut landscape"),
    (360, "Phase 1 end — Ground preparation complete"),
    (640, "Phase 2 — Two-tier bastion & foundation rising"),
    (1080, "Phase 3 — Stone shaping & carving yard active"),
    (1620, "Phase 4 — Progressive temple assembly mid-way"),
    (2040, "Phase 5 — Original completed temple (c. 900 CE)"),
    (2420, "Phase 6 — Initial centuries weathering"),
    (2900, "Phase 7 — Active monsoon rainfall & moss/jungle growth"),
    (3250, "Phase 8 — Asynchronous falling-stone deterioration & peak jungle"),
    (3600, "Phase 9 — Present-day temple (2026)"),
]

# 9 exact historical phases (0-indexed frame numbers n for ffmpeg drawtext between(n, a, b))
VIDEO_PHASES: list[tuple[int, int, str]] = [
    (0, 359, "Phase 1  |  Original Landscape & Ground Preparation"),
    (360, 839, "Phase 2  |  Foundation & Two-Tier Bastion Construction"),
    (840, 1319, "Phase 3  |  Stone Shaping & Relief Carving"),
    (1320, 1919, "Phase 4  |  Temple Superstructure Assembly"),
    (1920, 2159, "Phase 5  |  Original Completed Temple (c. 900 CE)"),
    (2160, 2639, "Phase 6  |  Passage of Time & Stone Weathering"),
    (2640, 3119, "Phase 7  |  Monsoon Rainfall, Moss & Jungle Overgrowth"),
    (3120, 3479, "Phase 8  |  Structural Deterioration & Conservation"),
    (3480, 3599, "Phase 9  |  Present-Day Temple (2026)"),
]


# ---------------------------------------------------------------------------
# Host Utilities
# ---------------------------------------------------------------------------

def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def log_line(msg: str) -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    line = f"[{utc_now_iso()}] {msg}"
    print(line, flush=True)
    with RENDER_LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def disk_free_gb(path: Path = WORKSPACE) -> float:
    return round(shutil.disk_usage(path).free / (1024 ** 3), 2)


def validate_png_1080p(path: Path, expected_w: int = RES_X, expected_h: int = RES_Y, min_bytes: int = 50_000) -> bool:
    """Fast structural PNG validator: checks signature, IHDR exact dimensions, size, and IEND trailer."""
    try:
        if not path.is_file():
            return False
        sz = path.stat().st_size
        if sz < min_bytes:
            return False
        with path.open("rb") as f:
            head = f.read(24)
            if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
                return False
            w, h = struct.unpack(">II", head[16:24])
            if w != expected_w or h != expected_h:
                return False
            f.seek(max(0, sz - 12))
            tail = f.read(12)
            if b"IEND" not in tail:
                return False
        return True
    except OSError:
        return False


def query_gpu_snapshot() -> dict[str, float | None]:
    try:
        p = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=memory.used,memory.free,temperature.gpu,utilization.gpu,power.draw",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if p.returncode == 0 and p.stdout.strip():
            parts = [x.strip() for x in p.stdout.strip().splitlines()[0].split(",")]
            if len(parts) >= 5:
                pwr = None
                try:
                    pwr = float(parts[4])
                except ValueError:
                    pass
                return {
                    "vram_used_mb": float(parts[0]),
                    "vram_free_mb": float(parts[1]),
                    "gpu_temp_c": float(parts[2]),
                    "gpu_util_pct": float(parts[3]),
                    "power_draw_w": pwr,
                }
    except Exception:
        pass
    return {"vram_used_mb": None, "vram_free_mb": None, "gpu_temp_c": None, "gpu_util_pct": None, "power_draw_w": None}


def query_windows_memory() -> dict[str, Any]:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    m = MEMORYSTATUSEX()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return {
        "ram_load_pct": int(m.dwMemoryLoad),
        "ram_avail_mb": round(m.ullAvailPhys / (1024 ** 2), 1),
        "pagefile_used_mb": round((m.ullTotalPageFile - m.ullAvailPageFile) / (1024 ** 2), 1),
    }


def query_process_ram_mb(pid: int) -> tuple[float | None, float | None]:
    try:
        class PMC(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t),
            ]

        h = ctypes.windll.kernel32.OpenProcess(0x1010, False, int(pid))
        if not h:
            return None, None
        try:
            p = PMC()
            p.cb = ctypes.sizeof(p)
            if not ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(p), ctypes.sizeof(p)):
                return None, None
            return round(p.PeakWorkingSetSize / (1024 ** 2), 1), round(p.PrivateUsage / (1024 ** 2), 1)
        finally:
            ctypes.windll.kernel32.CloseHandle(h)
    except Exception:
        return None, None


class TelemetryPoller:
    def __init__(self, target_pid: int, interval_sec: float = 1.0):
        self.target_pid = target_pid
        self.interval_sec = interval_sec
        self._stop = threading.Event()
        self.samples: list[dict[str, Any]] = []
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> dict[str, Any]:
        self._stop.set()
        self._thread.join(timeout=5.0)
        return self.summarize()

    def _run(self) -> None:
        while not self._stop.is_set():
            g = query_gpu_snapshot()
            m = query_windows_memory()
            pws, priv = query_process_ram_mb(self.target_pid)
            self.samples.append({**g, **m, "blender_peak_ws_mb": pws, "blender_private_mb": priv})
            self._stop.wait(self.interval_sec)

    def summarize(self) -> dict[str, Any]:
        if not self.samples:
            return {"sample_count": 0}

        def st(k: str) -> dict[str, float | None]:
            vals = [x[k] for x in self.samples if x.get(k) is not None]
            if not vals:
                return {"min": None, "mean": None, "max": None}
            return {"min": round(min(vals), 2), "mean": round(statistics.mean(vals), 2), "max": round(max(vals), 2)}

        return {
            "sample_count": len(self.samples),
            "vram_used_mb": st("vram_used_mb"),
            "vram_free_mb": st("vram_free_mb"),
            "gpu_temp_c": st("gpu_temp_c"),
            "gpu_util_pct": st("gpu_util_pct"),
            "power_draw_w": st("power_draw_w"),
            "ram_load_pct": st("ram_load_pct"),
            "pagefile_used_mb": st("pagefile_used_mb"),
            "blender_peak_ws_mb": st("blender_peak_ws_mb"),
            "blender_private_mb": st("blender_private_mb"),
        }


def find_blend1_files(folder: Path) -> list[str]:
    return sorted(
        str(p) for p in folder.rglob("*.blend*") if not p.name.lower().endswith(".blend")
    )


def restore_stage13_baseline_blend() -> str:
    """Restore pristine approved Stage 1+3 canonical .blend from verified ZIP backup."""
    if not STAGE13_BACKUP_ZIP.is_file():
        raise FileNotFoundError(f"Stage 1+3 backup ZIP missing: {STAGE13_BACKUP_ZIP}")
    log_line(f"[RESTORE] Restoring Stage 1+3 canonical baseline from {STAGE13_BACKUP_ZIP.name}...")
    h = hashlib.sha256()
    with zipfile.ZipFile(STAGE13_BACKUP_ZIP, "r") as zf:
        with zf.open(STAGE13_BACKUP_MEMBER) as src, CANONICAL_BLEND.open("wb") as dst:
            for chunk in iter(lambda: src.read(8 * 1024 * 1024), b""):
                dst.write(chunk)
                h.update(chunk)
    digest = h.hexdigest()
    if digest != EXPECTED_STAGE13_SHA256:
        raise RuntimeError(f"Stage 1+3 restored SHA-256 mismatch! Got {digest}, expected {EXPECTED_STAGE13_SHA256}")
    log_line(f"[RESTORE] Verified Stage 1+3 baseline SHA-256: {digest}")
    return digest


# ---------------------------------------------------------------------------
# Phase A: Build Stage 4 Timeline & 10-Keyframe Preflight
# ---------------------------------------------------------------------------

def run_build_stage4_host(skip_restore: bool = False) -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    for mod in ("mod_03_construction_and_carving.py", "mod_04_ageing_rain_physics.py"):
        if not (STAGE4_SCRIPTS_DIR / mod).is_file():
            raise FileNotFoundError(f"Missing required Stage 4 module: {STAGE4_SCRIPTS_DIR / mod}")

    if not skip_restore:
        sha_before = restore_stage13_baseline_blend()
    else:
        sha_before = sha256_file(CANONICAL_BLEND)
    size_before = CANONICAL_BLEND.stat().st_size

    tmp_out = LOGS_DIR / "_tmp_stage4_build.json"
    env = os.environ.copy()
    env["OPTIX_CACHE_PATH"] = tempfile.gettempdir()

    cmd = [
        str(BLENDER_EXE),
        "--background",
        "--factory-startup",
        "--python-exit-code", "1",
        "--python", str(Path(__file__).resolve()),
        "--",
        "--blender-internal", "build-stage4",
        "--blend", str(CANONICAL_BLEND),
        "--out", str(tmp_out),
    ]
    log_line("[BUILD] Launching Blender 5.2 Stage 4 timeline build (mod_03 + mod_04)...")
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    poller = TelemetryPoller(proc.pid, interval_sec=1.0)
    poller.start()
    logs: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        ls = line.rstrip()
        logs.append(ls)
        if any(tag in ls for tag in ("[STAGE4]", "[MOD03]", "[MOD04]", "Error:", "Traceback")):
            log_line(ls)
    rc = proc.wait()
    telem = poller.stop()
    wall = round(time.perf_counter() - t0, 3)

    if rc != 0:
        raise RuntimeError(f"Stage 4 build failed (rc={rc}):\n" + "\n".join(logs[-80:]))

    blend1s = find_blend1_files(CANONICAL_BLEND.parent)
    if blend1s:
        raise RuntimeError(f"Governance violation: .blend1 created: {blend1s}")

    sha_after = sha256_file(CANONICAL_BLEND)
    size_after = CANONICAL_BLEND.stat().st_size
    build_stats = json.loads(tmp_out.read_text(encoding="utf-8"))
    tmp_out.unlink(missing_ok=True)

    report = {
        "timestamp_utc": utc_now_iso(),
        "canonical_blend": str(CANONICAL_BLEND),
        "before": {"sha256": sha_before, "size_bytes": size_before, "size_mb": round(size_before / (1024 ** 2), 2)},
        "after": {"sha256": sha_after, "size_bytes": size_after, "size_mb": round(size_after / (1024 ** 2), 2)},
        "blend1_files_found": blend1s,
        "wall_time_sec": wall,
        "telemetry": telem,
        "build_stats": build_stats,
    }
    out_path = LOGS_DIR / "stage_4_build_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    log_line(
        f"[BUILD] Stage 4 canonical .blend saved ({report['before']['size_mb']} -> {report['after']['size_mb']} MB) "
        f"in {wall}s | SHA-256: {sha_after}"
    )
    return report


def run_preflight_keyframes_host() -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)

    sha_before = sha256_file(CANONICAL_BLEND)
    tmp_out = LOGS_DIR / "_tmp_stage4_preflight.json"
    env = os.environ.copy()
    env["OPTIX_CACHE_PATH"] = tempfile.gettempdir()

    cmd = [
        str(BLENDER_EXE),
        "--background",
        "--factory-startup",
        "--python-exit-code", "1",
        "--python", str(Path(__file__).resolve()),
        "--",
        "--blender-internal", "preflight-keyframes",
        "--blend", str(CANONICAL_BLEND),
        "--out", str(tmp_out),
        "--renders-dir", str(KEYFRAMES_DIR),
    ]
    log_line("[PREFLIGHT] Launching fresh-reopen Blender 5.2 verification + 10-keyframe 1080p render...")
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    poller = TelemetryPoller(proc.pid, interval_sec=1.0)
    poller.start()
    logs: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        ls = line.rstrip()
        logs.append(ls)
        if any(tag in ls for tag in ("[PREFLIGHT]", "Saved:", "Error:", "Traceback")):
            log_line(ls)
    rc = proc.wait()
    telem = poller.stop()
    wall = round(time.perf_counter() - t0, 3)

    sha_after = sha256_file(CANONICAL_BLEND)
    if sha_before != sha_after:
        raise RuntimeError("CRITICAL: Canonical .blend modified during read-only preflight!")
    if rc != 0:
        raise RuntimeError(f"Preflight failed (rc={rc}):\n" + "\n".join(logs[-80:]))

    data = json.loads(tmp_out.read_text(encoding="utf-8"))
    tmp_out.unlink(missing_ok=True)

    kfs = data["keyframes"]
    for kf in kfs:
        kf["png_header_valid"] = validate_png_1080p(Path(kf["output_png"]))
    warm = [k["render_sec"] for k in kfs[1:]] if len(kfs) > 1 else [k["render_sec"] for k in kfs]
    peak_vram = telem.get("vram_used_mb", {}).get("max")

    report = {
        "timestamp_utc": utc_now_iso(),
        "canonical_blend": str(CANONICAL_BLEND),
        "blend_sha256_verified": sha_after,
        "read_only_verified": sha_before == sha_after,
        "wall_time_sec": wall,
        "velocity_buffer_warnings": sum(1 for ln in logs if "velocity geometry buffer" in ln.lower()),
        "telemetry": telem,
        "peak_vram_mb": peak_vram,
        "peak_vram_under_3700mb": (peak_vram is not None and peak_vram < 3700.0),
        "timing_summary": {
            "blend_load_sec": data["blend_load_sec"],
            "keyframe_count": len(kfs),
            "first_frame_cold_sec": kfs[0]["render_sec"] if kfs else None,
            "warm_mean_sec": round(statistics.mean(warm), 3) if warm else None,
            "warm_min_sec": round(min(warm), 3) if warm else None,
            "warm_max_sec": round(max(warm), 3) if warm else None,
            "all_pngs_valid": all(k["png_header_valid"] for k in kfs),
        },
        "verification": data["verification"],
        "gpu_context": data["gpu_context"],
        "keyframes": kfs,
    }
    out_path = LOGS_DIR / "stage_4_preflight_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    log_line(
        f"[PREFLIGHT] Done {len(kfs)}/10 keyframes in {wall}s | Warm mean: {report['timing_summary']['warm_mean_sec']}s | "
        f"Peak VRAM: {peak_vram} MB | All valid: {report['timing_summary']['all_pngs_valid']}"
    )
    return report


# ---------------------------------------------------------------------------
# Phase B: Resumable Batched 3,600-Frame 1080p Render + H.264 25 Mbps Encode
# ---------------------------------------------------------------------------

def scan_frame_status(start_f: int = 1, end_f: int = TOTAL_FRAMES) -> tuple[list[int], list[int]]:
    valid_frames: list[int] = []
    missing_frames: list[int] = []
    for f in range(start_f, end_f + 1):
        p = FRAMES_DIR / f"frame_{f:04d}.png"
        if validate_png_1080p(p):
            valid_frames.append(f)
        else:
            missing_frames.append(f)
    return valid_frames, missing_frames


def group_contiguous_runs(frame_nums: list[int], max_run_len: int) -> list[tuple[int, int]]:
    if not frame_nums:
        return []
    runs: list[tuple[int, int]] = []
    s = frame_nums[0]
    prev = s
    for f in frame_nums[1:]:
        if f == prev + 1 and (f - s + 1) <= max_run_len:
            prev = f
        else:
            runs.append((s, prev))
            s = f
            prev = f
    runs.append((s, prev))
    return runs


def _load_or_init_progress() -> dict[str, Any]:
    if PROGRESS_JSON.exists():
        try:
            return json.loads(PROGRESS_JSON.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "started_utc": utc_now_iso(),
        "total_target_frames": TOTAL_FRAMES,
        "completed_frames": 0,
        "remaining_frames": TOTAL_FRAMES,
        "status": "INITIALIZED",
        "batches_history": [],
        "peak_vram_mb": 0.0,
        "peak_gpu_temp_c": 0.0,
        "peak_blender_ws_mb": 0.0,
    }


def _save_progress(prog: dict[str, Any]) -> None:
    prog["updated_utc"] = utc_now_iso()
    prog["disk_c_free_gb"] = disk_free_gb()
    PROGRESS_JSON.write_text(json.dumps(prog, indent=2), encoding="utf-8")


def _thermal_cooldown_if_needed() -> None:
    snap = query_gpu_snapshot()
    temp = snap.get("gpu_temp_c")
    if temp is not None and temp > 79.0:
        log_line(f"[THERMAL] GPU temp {temp:.1f} C > 79 C; cooling down up to 45s...")
        t_start = time.time()
        while time.time() - t_start < 45.0:
            time.sleep(5.0)
            t2 = query_gpu_snapshot().get("gpu_temp_c")
            if t2 is not None and t2 <= 72.0:
                log_line(f"[THERMAL] Cooled to {t2:.1f} C in {round(time.time() - t_start, 1)}s.")
                return
        t_end = query_gpu_snapshot().get("gpu_temp_c")
        log_line(f"[THERMAL] Cooldown window complete (GPU temp now {t_end} C).")


def run_resumable_render_host(
    start_frame: int = 1,
    end_frame: int = TOTAL_FRAMES,
    batch_size: int = 180,
) -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    prog = _load_or_init_progress()
    prog["status"] = "RENDERING"
    prog["canonical_blend_sha256"] = sha256_file(CANONICAL_BLEND)

    valid_all, _ = scan_frame_status(1, TOTAL_FRAMES)
    valid_range, missing_range = scan_frame_status(start_frame, end_frame)
    prog["completed_frames"] = len(valid_all)
    prog["remaining_frames"] = TOTAL_FRAMES - len(valid_all)
    _save_progress(prog)

    log_line(
        f"[RENDER-BATCH] Range {start_frame}..{end_frame} | Already valid in range: {len(valid_range)} | "
        f"Missing/corrupt: {len(missing_range)} | Global: {len(valid_all)}/{TOTAL_FRAMES} | C: free {disk_free_gb()} GB"
    )
    if not missing_range:
        log_line(f"[RENDER-BATCH] All frames in {start_frame}..{end_frame} already valid!")
        return prog

    runs = group_contiguous_runs(missing_range, max_run_len=batch_size)
    env = os.environ.copy()
    env["OPTIX_CACHE_PATH"] = tempfile.gettempdir()

    for run_idx, (r_start, r_end) in enumerate(runs, start=1):
        free_gb = disk_free_gb()
        if free_gb < 10.0:
            prog["status"] = "PAUSED_LOW_DISK"
            prog["pause_reason"] = f"C: free space {free_gb} GB < 10.0 GB floor before batch {r_start}..{r_end}"
            _save_progress(prog)
            log_line(f"[ABORT-DISK] {prog['pause_reason']}")
            raise SystemExit(2)

        _thermal_cooldown_if_needed()

        n_batch = r_end - r_start + 1
        log_line(
            f"[BATCH {run_idx}/{len(runs)}] Launching Blender persistent session for frames {r_start:04d}..{r_end:04d} "
            f"({n_batch} frames) | C: free {free_gb} GB"
        )

        # Up to 2 attempts per batch run (on retry, skips already-written frames!)
        cur_start = r_start
        for attempt in (1, 2):
            _, rem_in_run = scan_frame_status(cur_start, r_end)
            if not rem_in_run:
                break
            sub_start, sub_end = rem_in_run[0], rem_in_run[-1]
            cmd = [
                str(BLENDER_EXE),
                "--background",
                "--factory-startup",
                "--python-exit-code", "1",
                "--python", str(Path(__file__).resolve()),
                "--",
                "--blender-internal", "render-range",
                "--blend", str(CANONICAL_BLEND),
                "--renders-dir", str(FRAMES_DIR),
                "--start-frame", str(sub_start),
                "--end-frame", str(sub_end),
            ]
            t0 = time.perf_counter()
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
            poller = TelemetryPoller(proc.pid, interval_sec=1.5)
            poller.start()
            saved_in_sub = 0
            tail_lines: list[str] = []
            assert proc.stdout is not None
            for line in proc.stdout:
                ls = line.rstrip()
                tail_lines.append(ls)
                if len(tail_lines) > 80:
                    tail_lines.pop(0)
                if "Saved:" in ls:
                    saved_in_sub += 1
                    if saved_in_sub == 1 or saved_in_sub % 25 == 0 or saved_in_sub == (sub_end - sub_start + 1):
                        elapsed = time.perf_counter() - t0
                        rate = elapsed / max(1, saved_in_sub)
                        log_line(
                            f"  [PROGRESS] Batch {sub_start:04d}..{sub_end:04d}: {saved_in_sub}/{sub_end - sub_start + 1} "
                            f"saved ({elapsed:.1f}s elapsed, {rate:.2f}s/f incl. cold start)"
                        )
                elif any(k in ls for k in ("[BATCH-RENDER]", "Error:", "Traceback", "Out of memory")):
                    log_line("  " + ls)
            rc = proc.wait()
            telem = poller.stop()
            wall = round(time.perf_counter() - t0, 2)

            v_sub, m_sub = scan_frame_status(sub_start, sub_end)
            peak_vram = telem.get("vram_used_mb", {}).get("max") or 0.0
            peak_temp = telem.get("gpu_temp_c", {}).get("max") or 0.0
            peak_ws = telem.get("blender_peak_ws_mb", {}).get("max") or 0.0
            prog["peak_vram_mb"] = max(float(prog.get("peak_vram_mb") or 0.0), float(peak_vram))
            prog["peak_gpu_temp_c"] = max(float(prog.get("peak_gpu_temp_c") or 0.0), float(peak_temp))
            prog["peak_blender_ws_mb"] = max(float(prog.get("peak_blender_ws_mb") or 0.0), float(peak_ws))

            batch_rec = {
                "timestamp_utc": utc_now_iso(),
                "range": [sub_start, sub_end],
                "attempt": attempt,
                "returncode": rc,
                "frames_validated": len(v_sub),
                "frames_missing_after": len(m_sub),
                "wall_sec": wall,
                "effective_sec_per_frame": round(wall / max(1, len(v_sub)), 3),
                "peak_vram_mb": peak_vram,
                "peak_gpu_temp_c": peak_temp,
                "peak_blender_ws_mb": peak_ws,
                "disk_c_free_gb": disk_free_gb(),
            }
            prog.setdefault("batches_history", []).append(batch_rec)

            valid_all, _ = scan_frame_status(1, TOTAL_FRAMES)
            prog["completed_frames"] = len(valid_all)
            prog["remaining_frames"] = TOTAL_FRAMES - len(valid_all)
            recent_rates = [b["effective_sec_per_frame"] for b in prog["batches_history"][-6:] if b["frames_validated"] >= 20]
            if recent_rates:
                avg_spf = round(statistics.mean(recent_rates), 3)
                prog["avg_effective_sec_per_frame"] = avg_spf
                prog["eta_remaining_hours"] = round((prog["remaining_frames"] * avg_spf) / 3600.0, 2)
            _save_progress(prog)

            if rc == 0 and not m_sub:
                log_line(
                    f"[BATCH DONE] {sub_start:04d}..{sub_end:04d} PASS in {wall}s ({batch_rec['effective_sec_per_frame']}s/f) | "
                    f"VRAM peak {peak_vram} MB | Temp peak {peak_temp} C | Global {prog['completed_frames']}/{TOTAL_FRAMES} "
                    f"(ETA {prog.get('eta_remaining_hours')} hr)"
                )
                break

            oom = any("out of memory" in ln.lower() for ln in tail_lines)
            log_line(f"[BATCH WARN] {sub_start:04d}..{sub_end:04d} attempt {attempt} rc={rc}, missing={len(m_sub)}, oom={oom}")
            if oom or attempt == 2:
                prog["status"] = "PAUSED_GPU_OOM" if oom else "PAUSED_BATCH_ERROR"
                prog["last_error_tail"] = tail_lines[-25:]
                _save_progress(prog)
                raise RuntimeError(f"Batch {sub_start}..{sub_end} failed after attempt {attempt} (rc={rc}, oom={oom})")
            time.sleep(15.0)

    valid_all, missing_all = scan_frame_status(1, TOTAL_FRAMES)
    prog["completed_frames"] = len(valid_all)
    prog["remaining_frames"] = len(missing_all)
    prog["status"] = "ALL_FRAMES_COMPLETE" if not missing_all else f"RANGE_{start_frame}_{end_frame}_COMPLETE"
    _save_progress(prog)
    return prog


def _escape_drawtext(text: str) -> str:
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def run_encode_mp4_host() -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    if not FFMPEG_EXE.is_file() or not FFPROBE_EXE.is_file():
        raise FileNotFoundError(f"ffmpeg/ffprobe missing at {FFMPEG_EXE}")

    valid_all, missing_all = scan_frame_status(1, TOTAL_FRAMES)
    if missing_all:
        raise RuntimeError(
            f"Cannot encode MP4: {len(missing_all)}/{TOTAL_FRAMES} frames missing or corrupt! First 15: {missing_all[:15]}"
        )
    log_line(f"[ENCODE] Verified {len(valid_all)}/{TOTAL_FRAMES} valid 1920x1080 PNG frames. Building 9-phase drawtext filter...")

    # Build clean minimal bottom-left architectural phase label filtergraph
    draw_filters = []
    for n0, n1, label in VIDEO_PHASES:
        esc = _escape_drawtext(label)
        draw_filters.append(
            f"drawtext=fontfile='{FONT_FILE_FFMPEG}':text='{esc}':"
            f"fontcolor=white@0.95:fontsize=26:x=44:y=h-76:"
            f"box=1:boxcolor=black@0.48:boxborderw=12:"
            f"enable='between(n,{n0},{n1})'"
        )
    vf_script = LOGS_DIR / "_stage4_drawtext_filter.txt"
    vf_script.write_text(",\n".join(draw_filters), encoding="utf-8")

    cmd = [
        str(FFMPEG_EXE),
        "-y",
        "-framerate", str(FPS),
        "-start_number", "1",
        "-i", str(FRAMES_DIR / "frame_%04d.png"),
        "-filter_complex_script", str(vf_script),
        "-c:v", "libx264",
        "-preset", "medium",
        "-b:v", "25M",
        "-maxrate", "30M",
        "-bufsize", "50M",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
        str(FINAL_MP4),
    ]
    log_line(f"[ENCODE] Running ffmpeg -> {FINAL_MP4}")
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    encode_sec = round(time.perf_counter() - t0, 2)
    vf_script.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg encode failed (rc={proc.returncode}):\n{proc.stderr[-3000:]}")

    # Verify with ffprobe
    p_probe = subprocess.run(
        [
            str(FFPROBE_EXE),
            "-v", "error",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            str(FINAL_MP4),
        ],
        capture_output=True,
        text=True,
    )
    if p_probe.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {p_probe.stderr}")
    probe_json = json.loads(p_probe.stdout)

    # Full decode integrity check (-xerror)
    p_dec = subprocess.run(
        [str(FFMPEG_EXE), "-v", "error", "-xerror", "-i", str(FINAL_MP4), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    decode_ok = (p_dec.returncode == 0 and not p_dec.stderr.strip())
    mp4_sha = sha256_file(FINAL_MP4)
    mp4_bytes = FINAL_MP4.stat().st_size

    vstream = next((s for s in probe_json.get("streams", []) if s.get("codec_type") == "video"), {})
    report = {
        "timestamp_utc": utc_now_iso(),
        "output_mp4": str(FINAL_MP4),
        "mp4_sha256": mp4_sha,
        "mp4_size_bytes": mp4_bytes,
        "mp4_size_mb": round(mp4_bytes / (1024 ** 2), 2),
        "encode_sec": encode_sec,
        "source_frames_verified": len(valid_all),
        "decode_xerror_pass": decode_ok,
        "decode_stderr": p_dec.stderr.strip(),
        "video_stream_summary": {
            "codec_name": vstream.get("codec_name"),
            "width": vstream.get("width"),
            "height": vstream.get("height"),
            "pix_fmt": vstream.get("pix_fmt"),
            "r_frame_rate": vstream.get("r_frame_rate"),
            "nb_frames": vstream.get("nb_frames"),
            "duration": probe_json.get("format", {}).get("duration"),
            "bit_rate": probe_json.get("format", {}).get("bit_rate"),
        },
        "ffprobe": probe_json,
    }
    out_path = LOGS_DIR / "stage_4_encode_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    prog = _load_or_init_progress()
    prog["status"] = "COMPLETE_ENCODED_VERIFIED" if decode_ok else "ENCODE_DECODE_WARNING"
    prog["final_mp4"] = str(FINAL_MP4)
    prog["final_mp4_sha256"] = mp4_sha
    prog["final_mp4_size_mb"] = report["mp4_size_mb"]
    _save_progress(prog)

    log_line(
        f"[ENCODE] Done in {encode_sec}s | {report['mp4_size_mb']} MB | "
        f"{report['video_stream_summary']} | decode_xerror={decode_ok} | SHA-256: {mp4_sha}"
    )
    return report


# ---------------------------------------------------------------------------
# Blender Internal Runners
# ---------------------------------------------------------------------------

def _configure_stage4_render_settings(bpy: Any, scene: Any) -> None:
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = PNG_COMPRESSION
    scene.render.use_motion_blur = False
    scene.render.use_persistent_data = False
    scene.render.use_file_extension = True
    scene.render.use_overwrite = True

    scene.eevee.taa_render_samples = EEVEE_SAMPLES
    scene.eevee.use_shadows = True
    scene.eevee.shadow_pool_size = "128"
    scene.eevee.shadow_ray_count = 1
    scene.eevee.shadow_step_count = 6
    scene.eevee.shadow_resolution_scale = 0.80
    scene.eevee.use_raytracing = False

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    cam = bpy.data.objects.get("CAM_Stage4_Architectural_Master")
    if cam is not None and cam.type == "CAMERA":
        scene.camera = cam
        cam.data.clip_start = 0.05
        cam.data.clip_end = 4500.0


def _blender_build_stage4(blend_path: Path, out_path: Path) -> None:
    import bpy

    sys.path.insert(0, str(STAGE4_SCRIPTS_DIR))
    sys.path.insert(0, str(WORKSPACE / "scripts" / "upgrade"))
    import mod_03_construction_and_carving as mod03
    import mod_04_ageing_rain_physics as mod04

    t0 = time.perf_counter()
    print(f"[STAGE4] Opening approved Stage 1+3 canonical blend: {blend_path}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t0, 3)

    stats: dict[str, Any] = {"load_sec": load_sec, "mod_03": {}, "mod_04": {}}

    t1 = time.perf_counter()
    print("[STAGE4] Running mod_03_construction_and_carving.build_construction_and_carving_timeline()...", flush=True)
    mod03.build_construction_and_carving_timeline(stats["mod_03"])
    stats["mod_03_sec"] = round(time.perf_counter() - t1, 3)
    print(f"[STAGE4] mod_03 finished in {stats['mod_03_sec']}s", flush=True)

    t2 = time.perf_counter()
    print("[STAGE4] Running mod_04_ageing_rain_physics.build_ageing_rain_and_deterioration_timeline()...", flush=True)
    mod04.build_ageing_rain_and_deterioration_timeline(stats["mod_04"])
    stats["mod_04_sec"] = round(time.perf_counter() - t2, 3)
    print(f"[STAGE4] mod_04 finished in {stats['mod_04_sec']}s", flush=True)

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    _configure_stage4_render_settings(bpy, scene)
    scene.frame_set(1)
    bpy.context.view_layer.update()

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)

    # Strictly enforce single working .blend rule (ZERO .blend1 backups)
    bpy.context.preferences.filepaths.save_version = 0
    t_save = time.perf_counter()
    print(f"[STAGE4] Saving Stage 4 animated canonical master (save_version=0, compress=True) -> {blend_path}", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    stats["save_sec"] = round(time.perf_counter() - t_save, 3)
    stats["active_camera"] = scene.camera.name if scene.camera else None
    stats["frame_range"] = [scene.frame_start, scene.frame_end, scene.render.fps]
    stats["datablocks"] = {
        "objects": len(bpy.data.objects),
        "meshes": len(bpy.data.meshes),
        "materials": len(bpy.data.materials),
        "images": len(bpy.data.images),
        "actions": len(bpy.data.actions),
    }
    out_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"[STAGE4] Build & save complete in {stats['save_sec']}s", flush=True)


def _blender_preflight_keyframes(blend_path: Path, out_path: Path, renders_dir: Path) -> None:
    import bpy

    renders_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    print(f"[PREFLIGHT] Fresh-reopening Stage 4 canonical blend: {blend_path}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t0, 3)

    scene = bpy.context.scene
    _configure_stage4_render_settings(bpy, scene)

    missing_imgs = [
        im.name for im in bpy.data.images
        if im.packed_file is None and im.source == "FILE" and not os.path.exists(bpy.path.abspath(im.filepath))
    ]
    cam = scene.camera
    verification = {
        "fresh_reopen_ok": True,
        "load_sec": load_sec,
        "active_camera": cam.name if cam else None,
        "camera_location": [round(float(x), 3) for x in cam.matrix_world.translation] if cam else None,
        "frame_range": [scene.frame_start, scene.frame_end, scene.render.fps],
        "actions_count": len(bpy.data.actions),
        "missing_external_images": missing_imgs,
    }
    print(f"[PREFLIGHT] Reopen OK in {load_sec}s | cam={verification['active_camera']} | actions={verification['actions_count']} | missing_imgs={len(missing_imgs)}", flush=True)

    kf_results: list[dict[str, Any]] = []
    for kf, desc in PREFLIGHT_KEYFRAMES:
        scene.frame_set(kf)
        bpy.context.view_layer.update()
        out_png = renders_dir / f"keyframe_f{kf:04d}.png"
        scene.render.filepath = str(out_png)
        tf0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        dt = round(time.perf_counter() - tf0, 3)
        nbytes = out_png.stat().st_size if out_png.exists() else 0
        rec = {
            "frame": kf,
            "description": desc,
            "render_sec": dt,
            "output_png": str(out_png),
            "png_bytes": nbytes,
        }
        kf_results.append(rec)
        print(f"[PREFLIGHT] f{kf:04d} ({desc}) -> {dt:.3f}s ({nbytes:,} B)", flush=True)

    import gpu
    gpu_ctx = {
        "vendor": gpu.platform.vendor_get(),
        "renderer": gpu.platform.renderer_get(),
        "version": gpu.platform.version_get(),
        "device_type": gpu.platform.device_type_get(),
        "backend_type": gpu.platform.backend_type_get(),
    }
    out_path.write_text(
        json.dumps(
            {
                "blend_load_sec": load_sec,
                "verification": verification,
                "gpu_context": gpu_ctx,
                "keyframes": kf_results,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def _blender_render_range(blend_path: Path, renders_dir: Path, start_frame: int, end_frame: int) -> None:
    import bpy

    renders_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t0, 3)
    scene = bpy.context.scene
    _configure_stage4_render_settings(bpy, scene)

    scene.frame_start = start_frame
    scene.frame_end = end_frame
    scene.frame_step = 1
    scene.render.filepath = str(renders_dir / "frame_####")
    print(
        f"[BATCH-RENDER] Loaded in {load_sec}s | Rendering frames {start_frame:04d}..{end_frame:04d} "
        f"({end_frame - start_frame + 1}f) @ {RES_X}x{RES_Y} ({EEVEE_SAMPLES} spp, shadow_pool=128)...",
        flush=True,
    )
    bpy.ops.render.render(animation=True)
    print(f"[BATCH-RENDER] Range {start_frame:04d}..{end_frame:04d} complete.", flush=True)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    if "--blender-internal" in sys.argv:
        idx = sys.argv.index("--blender-internal")
        bargs = sys.argv[idx + 1:]
        p = argparse.ArgumentParser()
        p.add_argument("subcmd", choices=["build-stage4", "preflight-keyframes", "render-range"])
        p.add_argument("--blend", required=True)
        p.add_argument("--out", default="")
        p.add_argument("--renders-dir", default=str(FRAMES_DIR))
        p.add_argument("--start-frame", type=int, default=1)
        p.add_argument("--end-frame", type=int, default=TOTAL_FRAMES)
        ns = p.parse_args(bargs)
        if ns.subcmd == "build-stage4":
            _blender_build_stage4(Path(ns.blend), Path(ns.out))
        elif ns.subcmd == "preflight-keyframes":
            _blender_preflight_keyframes(Path(ns.blend), Path(ns.out), Path(ns.renders_dir))
        elif ns.subcmd == "render-range":
            _blender_render_range(Path(ns.blend), Path(ns.renders_dir), ns.start_frame, ns.end_frame)
        return

    p = argparse.ArgumentParser(description="Stage 4 Continuous Evolution Build, Preflight & 3,600-Frame 1080p Render")
    p.add_argument(
        "command",
        choices=["build-and-preflight", "preflight-only", "render-batch", "render-all-and-encode", "encode-only"],
    )
    p.add_argument("--start-frame", type=int, default=1)
    p.add_argument("--end-frame", type=int, default=TOTAL_FRAMES)
    p.add_argument("--batch-size", type=int, default=180)
    p.add_argument("--skip-restore", action="store_true")
    ns = p.parse_args()

    if ns.command == "build-and-preflight":
        run_build_stage4_host(skip_restore=ns.skip_restore)
        run_preflight_keyframes_host()
    elif ns.command == "preflight-only":
        run_preflight_keyframes_host()
    elif ns.command == "render-batch":
        run_resumable_render_host(ns.start_frame, ns.end_frame, ns.batch_size)
    elif ns.command == "render-all-and-encode":
        run_resumable_render_host(ns.start_frame, ns.end_frame, ns.batch_size)
        run_encode_mp4_host()
    elif ns.command == "encode-only":
        run_encode_mp4_host()


if __name__ == "__main__":
    main()
