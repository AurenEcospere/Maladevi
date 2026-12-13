"""Stage 0 Hardware Verification, Read-Only Blender Inspection, and Eevee GPU Benchmark.

Workspace: c:\\Users\\sriva\\Documents\\ChatGPT\\Maladevi
STRICT SAFETY GUARANTEE:
- NEVER modifies, overwrites, or saves ANY existing .blend file, mesh, material,
  texture, reference file, or site file.
- Computes SHA-256 of every inspected .blend file before and after every Blender
  invocation and asserts byte-for-byte identity.

Usage:
    python scripts/stage0_inspect_and_benchmark.py verify-hardware
    python scripts/stage0_inspect_and_benchmark.py inspect
    python scripts/stage0_inspect_and_benchmark.py benchmark
    python scripts/stage0_inspect_and_benchmark.py all
"""

from __future__ import annotations

import argparse
import ctypes
import datetime
import hashlib
import json
import math
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

WORKSPACE = Path(r"c:\Users\sriva\Documents\ChatGPT\Maladevi")
BLENDER_EXE = Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")
LOGS_DIR = WORKSPACE / "logs"
RENDERS_DIR = WORKSPACE / "renders" / "stage_0_benchmark"
RUNNING_JOBS_FILE = WORKSPACE / "output" / "blender-reconstruction" / "RUNNING-JOBS.json"


# ---------------------------------------------------------------------------
# Shared Utilities (Host Python)
# ---------------------------------------------------------------------------

def utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_all_blend_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            low = fn.lower()
            if low.endswith(".blend") or ".blend" in low and low.split(".blend")[-1].isdigit():
                found.append(Path(dirpath) / fn)
    return sorted(found)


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
        "ram_total_bytes": int(m.ullTotalPhys),
        "ram_total_mb": round(m.ullTotalPhys / (1024 ** 2), 2),
        "ram_total_gb": round(m.ullTotalPhys / (1024 ** 3), 2),
        "ram_available_bytes": int(m.ullAvailPhys),
        "ram_available_mb": round(m.ullAvailPhys / (1024 ** 2), 2),
        "ram_available_gb": round(m.ullAvailPhys / (1024 ** 3), 2),
        "ram_load_percent": int(m.dwMemoryLoad),
        "pagefile_total_mb": round(m.ullTotalPageFile / (1024 ** 2), 2),
        "pagefile_available_mb": round(m.ullAvailPageFile / (1024 ** 2), 2),
    }


def query_physical_cores_windows() -> int | None:
    try:
        # SYSTEM_LOGICAL_PROCESSOR_INFORMATION (RelationProcessorCore == 0)
        class SLPI(ctypes.Structure):
            _fields_ = [
                ("ProcessorMask", ctypes.c_size_t),
                ("Relationship", ctypes.c_int),
                ("Reserved", ctypes.c_ulonglong * 2),
            ]

        buf_len = ctypes.c_ulong(0)
        ctypes.windll.kernel32.GetLogicalProcessorInformation(None, ctypes.byref(buf_len))
        if buf_len.value == 0:
            return None
        count = buf_len.value // ctypes.sizeof(SLPI)
        arr = (SLPI * count)()
        ok = ctypes.windll.kernel32.GetLogicalProcessorInformation(arr, ctypes.byref(buf_len))
        if not ok:
            return None
        return sum(1 for item in arr if item.Relationship == 0)
    except Exception:
        return None


def query_cpu_registry() -> dict[str, Any]:
    import winreg
    info: dict[str, Any] = {
        "processor_env": platform.processor(),
        "logical_processors": os.cpu_count(),
        "physical_cores": query_physical_cores_windows(),
    }
    try:
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
        )
        info["name"] = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        info["vendor"] = winreg.QueryValueEx(key, "VendorIdentifier")[0].strip()
        info["base_clock_mhz"] = int(winreg.QueryValueEx(key, "~MHz")[0])
        winreg.CloseKey(key)
    except Exception as exc:
        info["registry_error"] = str(exc)
    return info


def query_nvidia_smi() -> dict[str, Any]:
    fields = [
        "name",
        "driver_version",
        "memory.total",
        "memory.free",
        "memory.used",
        "temperature.gpu",
        "utilization.gpu",
        "utilization.memory",
        "compute_cap",
        "pci.bus_id",
        "clocks.max.graphics",
        "clocks.max.memory",
        "power.limit",
        "power.draw",
    ]
    cmd = [
        "nvidia-smi",
        f"--query-gpu={','.join(fields)}",
        "--format=csv,noheader,nounits",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    gpus = []
    if proc.returncode == 0:
        for line in proc.stdout.strip().splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= len(fields):
                rec = dict(zip(fields, parts))
                gpus.append({
                    "name": rec["name"],
                    "driver_version": rec["driver_version"],
                    "vram_total_mb": float(rec["memory.total"]),
                    "vram_total_gb": round(float(rec["memory.total"]) / 1024.0, 2),
                    "vram_free_mb": float(rec["memory.free"]),
                    "vram_used_mb": float(rec["memory.used"]),
                    "temperature_c": float(rec["temperature.gpu"]),
                    "gpu_utilization_pct": float(rec["utilization.gpu"]),
                    "memory_utilization_pct": float(rec["utilization.memory"]),
                    "compute_capability": rec["compute_cap"],
                    "pci_bus_id": rec["pci.bus_id"],
                    "max_graphics_clock_mhz": rec["clocks.max.graphics"],
                    "max_memory_clock_mhz": rec["clocks.max.memory"],
                    "power_limit_w": rec["power.limit"],
                    "power_draw_w": rec["power.draw"],
                })
    apps_proc = subprocess.run(
        ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader,nounits"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    compute_apps = []
    if apps_proc.returncode == 0:
        for line in apps_proc.stdout.strip().splitlines():
            if line.strip():
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 3:
                    compute_apps.append({
                        "pid": parts[0],
                        "process_name": parts[1],
                        "used_memory_mb": parts[2],
                    })
    return {
        "returncode": proc.returncode,
        "gpus": gpus,
        "active_compute_apps": compute_apps,
        "stderr": proc.stderr.strip(),
    }


def query_process_ram_mb(pid: int) -> float | None:
    """Query process working set in MB via Windows GetProcessMemoryInfo."""
    try:
        class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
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

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        PROCESS_VM_READ = 0x0010
        handle = ctypes.windll.kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ, False, int(pid)
        )
        if not handle:
            return None
        try:
            pmc = PROCESS_MEMORY_COUNTERS_EX()
            pmc.cb = ctypes.sizeof(pmc)
            ok = ctypes.windll.psapi.GetProcessMemoryInfo(
                handle, ctypes.byref(pmc), ctypes.sizeof(pmc)
            )
            if not ok:
                return None
            return round(pmc.WorkingSetSize / (1024 ** 2), 2)
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)
    except Exception:
        return None


def query_process_peak_ram_mb(pid: int) -> tuple[float | None, float | None, float | None]:
    """Return (working_set_mb, peak_working_set_mb, private_commit_mb)."""
    try:
        class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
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

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        PROCESS_VM_READ = 0x0010
        handle = ctypes.windll.kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ, False, int(pid)
        )
        if not handle:
            return None, None, None
        try:
            pmc = PROCESS_MEMORY_COUNTERS_EX()
            pmc.cb = ctypes.sizeof(pmc)
            ok = ctypes.windll.psapi.GetProcessMemoryInfo(
                handle, ctypes.byref(pmc), ctypes.sizeof(pmc)
            )
            if not ok:
                return None, None, None
            return (
                round(pmc.WorkingSetSize / (1024 ** 2), 2),
                round(pmc.PeakWorkingSetSize / (1024 ** 2), 2),
                round(pmc.PrivateUsage / (1024 ** 2), 2),
            )
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)
    except Exception:
        return None, None, None


class TelemetryPoller:
    """Background poller for GPU VRAM/temp/util and target process/system RAM."""

    def __init__(self, target_pid: int | None = None, interval_sec: float = 0.5):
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

    def _poll_once(self) -> None:
        sample: dict[str, Any] = {"t": round(time.time(), 3)}
        try:
            proc = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=memory.used,memory.free,temperature.gpu,utilization.gpu,utilization.memory,power.draw",
                    "--format=csv,noheader,nounits",
                ],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                parts = [p.strip() for p in proc.stdout.strip().splitlines()[0].split(",")]
                if len(parts) >= 6:
                    sample["vram_used_mb"] = float(parts[0])
                    sample["vram_free_mb"] = float(parts[1])
                    sample["gpu_temp_c"] = float(parts[2])
                    sample["gpu_util_pct"] = float(parts[3])
                    sample["mem_util_pct"] = float(parts[4])
                    try:
                        sample["power_draw_w"] = float(parts[5])
                    except ValueError:
                        sample["power_draw_w"] = None
        except Exception:
            pass

        mem = query_windows_memory()
        sample["sys_ram_used_mb"] = round(mem["ram_total_mb"] - mem["ram_available_mb"], 2)
        sample["sys_ram_avail_mb"] = mem["ram_available_mb"]
        sample["sys_ram_load_pct"] = mem["ram_load_percent"]
        sample["pagefile_used_mb"] = round(mem["pagefile_total_mb"] - mem["pagefile_available_mb"], 2)

        if self.target_pid is not None:
            ws, peak_ws, priv = query_process_peak_ram_mb(self.target_pid)
            sample["proc_ws_mb"] = ws
            sample["proc_peak_ws_mb"] = peak_ws
            sample["proc_private_mb"] = priv

        self.samples.append(sample)

    def _run(self) -> None:
        while not self._stop.is_set():
            self._poll_once()
            self._stop.wait(self.interval_sec)

    def summarize(self) -> dict[str, Any]:
        if not self.samples:
            return {"sample_count": 0}

        def stats(key: str) -> dict[str, float | None]:
            vals = [s[key] for s in self.samples if s.get(key) is not None]
            if not vals:
                return {"min": None, "mean": None, "max": None}
            return {
                "min": round(min(vals), 2),
                "mean": round(statistics.mean(vals), 2),
                "max": round(max(vals), 2),
            }

        return {
            "sample_count": len(self.samples),
            "vram_used_mb": stats("vram_used_mb"),
            "vram_free_mb": stats("vram_free_mb"),
            "gpu_temp_c": stats("gpu_temp_c"),
            "gpu_util_pct": stats("gpu_util_pct"),
            "mem_util_pct": stats("mem_util_pct"),
            "power_draw_w": stats("power_draw_w"),
            "sys_ram_used_mb": stats("sys_ram_used_mb"),
            "sys_ram_avail_mb": stats("sys_ram_avail_mb"),
            "sys_ram_load_pct": stats("sys_ram_load_pct"),
            "pagefile_used_mb": stats("pagefile_used_mb"),
            "blender_ws_mb": stats("proc_ws_mb"),
            "blender_peak_ws_mb": stats("proc_peak_ws_mb"),
            "blender_private_commit_mb": stats("proc_private_mb"),
        }


# ---------------------------------------------------------------------------
# Phase 1: Hardware & Software Verification
# ---------------------------------------------------------------------------

def run_verify_hardware() -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    du = shutil.disk_usage(WORKSPACE)
    running_jobs = None
    if RUNNING_JOBS_FILE.exists():
        running_jobs = json.loads(RUNNING_JOBS_FILE.read_text(encoding="utf-8"))

    # Enumerate active processes via pure Win32 Toolhelp32 (fast & sandbox-safe, no WMI)
    active_heavy = []
    try:
        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [
                ("dwSize", ctypes.c_ulong),
                ("cntUsage", ctypes.c_ulong),
                ("th32ProcessID", ctypes.c_ulong),
                ("th32DefaultHeapID", ctypes.c_void_p),
                ("th32ModuleID", ctypes.c_ulong),
                ("cntThreads", ctypes.c_ulong),
                ("th32ParentProcessID", ctypes.c_ulong),
                ("pcPriClassBase", ctypes.c_long),
                ("dwFlags", ctypes.c_ulong),
                ("szExeFile", ctypes.c_wchar * 260),
            ]

        TH32CS_SNAPPROCESS = 0x00000002
        snap = ctypes.windll.kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if snap and snap != -1:
            try:
                pe = PROCESSENTRY32W()
                pe.dwSize = ctypes.sizeof(pe)
                if ctypes.windll.kernel32.Process32FirstW(snap, ctypes.byref(pe)):
                    while True:
                        exe = pe.szExeFile
                        low = exe.lower()
                        if any(k in low for k in ("blender.exe", "colmap.exe", "ffmpeg.exe")):
                            active_heavy.append({"pid": int(pe.th32ProcessID), "exe": exe})
                        if not ctypes.windll.kernel32.Process32NextW(snap, ctypes.byref(pe)):
                            break
            finally:
                ctypes.windll.kernel32.CloseHandle(snap)
    except Exception as exc:
        active_heavy.append({"enum_error": str(exc)})

    # Query Blender CLI version + Eevee GPU context + Cycles CUDA/OptiX devices
    probe_expr = r"""
import bpy, json, os, sys, tempfile
s = bpy.context.scene
engines = {}
for e in ['BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES', 'BLENDER_WORKBENCH']:
    try:
        s.render.engine = e
        engines[e] = 'available'
    except Exception as ex:
        engines[e] = f'unavailable: {ex}'

# Initialize GPU context via minimal Eevee still render
s.render.engine = 'BLENDER_EEVEE'
s.render.resolution_x = 64
s.render.resolution_y = 64
s.render.resolution_percentage = 100
s.eevee.taa_render_samples = 1
out_png = os.path.join(tempfile.gettempdir(), 'stage0_hw_eevee_probe.png')
s.render.filepath = out_png
bpy.ops.render.render(write_still=True)

import gpu
gpu_info = {
    'vendor': gpu.platform.vendor_get(),
    'renderer': gpu.platform.renderer_get(),
    'version': gpu.platform.version_get(),
    'device_type': gpu.platform.device_type_get(),
    'backend_type': gpu.platform.backend_type_get(),
}
if os.path.exists(out_png):
    os.remove(out_png)

prefs = bpy.context.preferences.addons['cycles'].preferences
cycles_devices = {}
for backend in ['OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'NONE']:
    try:
        prefs.compute_device_type = backend
        prefs.get_devices()
        cycles_devices[backend] = [
            {'name': d.name, 'type': d.type, 'use': bool(d.use), 'id': d.id}
            for d in prefs.devices
        ]
    except Exception as ex:
        cycles_devices[backend] = str(ex)

result = {
    'version': list(bpy.app.version),
    'version_string': bpy.app.version_string,
    'build_date': bpy.app.build_date.decode('utf-8', 'replace'),
    'build_time': bpy.app.build_time.decode('utf-8', 'replace'),
    'build_hash': bpy.app.build_hash.decode('utf-8', 'replace'),
    'build_branch': bpy.app.build_branch.decode('utf-8', 'replace'),
    'bundled_python_version': sys.version,
    'engines': engines,
    'eevee_gpu_context': gpu_info,
    'cycles_devices': cycles_devices,
    'eevee_properties_count': len(s.eevee.bl_rna.properties) - 1,
}
print('STAGE0_HW_JSON=' + json.dumps(result))
"""
    blender_probe: dict[str, Any] = {"executable": str(BLENDER_EXE), "exists": BLENDER_EXE.exists()}
    if BLENDER_EXE.exists():
        bproc = subprocess.run(
            [str(BLENDER_EXE), "--background", "--factory-startup", "--python-expr", probe_expr],
            capture_output=True,
            text=True,
            timeout=90,
        )
        blender_probe["returncode"] = bproc.returncode
        for line in bproc.stdout.splitlines():
            if line.startswith("STAGE0_HW_JSON="):
                blender_probe.update(json.loads(line[len("STAGE0_HW_JSON="):]))
                break
        if bproc.returncode != 0:
            blender_probe["stderr"] = bproc.stderr[-2000:]

    blend_files = find_all_blend_files(WORKSPACE)
    blend_inventory = []
    for bf in blend_files:
        st = bf.stat()
        blend_inventory.append({
            "path": str(bf),
            "relative_path": str(bf.relative_to(WORKSPACE)),
            "size_bytes": st.st_size,
            "size_gb": round(st.st_size / (1024 ** 3), 4),
            "mtime_utc": datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).isoformat(),
            "sha256": sha256_file(bf),
        })

    report = {
        "timestamp_utc": utc_now_iso(),
        "workspace": str(WORKSPACE),
        "os": {
            "platform": platform.platform(),
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "host_python_version": sys.version,
        },
        "cpu": query_cpu_registry(),
        "memory": query_windows_memory(),
        "storage_workspace_drive": {
            "drive": str(WORKSPACE.drive),
            "total_bytes": du.total,
            "used_bytes": du.used,
            "free_bytes": du.free,
            "total_gb": round(du.total / (1024 ** 3), 2),
            "used_gb": round(du.used / (1024 ** 3), 2),
            "free_gb": round(du.free / (1024 ** 3), 2),
        },
        "gpu_nvidia_smi": query_nvidia_smi(),
        "blender": blender_probe,
        "pre_run_safety_checks": {
            "running_jobs_file": str(RUNNING_JOBS_FILE),
            "running_jobs_status": running_jobs,
            "active_blender_colmap_ffmpeg_processes": active_heavy,
            "gpu_idle_for_benchmark": len(active_heavy) == 0,
        },
        "workspace_blend_files": blend_inventory,
    }

    out_path = LOGS_DIR / "hardware_verification.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[verify-hardware] Wrote {out_path}")
    return report


# ---------------------------------------------------------------------------
# Phase 2: Read-Only Blender File Inspection (Outer Runner + Inner Blender)
# ---------------------------------------------------------------------------

def run_inspect_host() -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    blend_files = find_all_blend_files(WORKSPACE)
    if not blend_files:
        raise FileNotFoundError(f"No .blend files found under {WORKSPACE}")

    inspections = []
    for bf in blend_files:
        sha_before = sha256_file(bf)
        out_single = LOGS_DIR / f"_tmp_inspect_{bf.stem}.json"
        t0 = time.perf_counter()
        proc = subprocess.Popen(
            [
                str(BLENDER_EXE),
                "--background",
                "--factory-startup",
                "--python-exit-code", "1",
                "--python", str(Path(__file__).resolve()),
                "--",
                "--blender-internal",
                "inspect",
                "--blend", str(bf),
                "--out", str(out_single),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        poller = TelemetryPoller(target_pid=proc.pid, interval_sec=0.5)
        poller.start()
        stdout_lines: list[str] = []
        assert proc.stdout is not None
        for line in proc.stdout:
            stdout_lines.append(line.rstrip())
            if line.startswith("[INSPECT]"):
                print(line.rstrip(), flush=True)
        rc = proc.wait()
        telem = poller.stop()
        elapsed = round(time.perf_counter() - t0, 3)

        sha_after = sha256_file(bf)
        if sha_before != sha_after:
            raise RuntimeError(f"CRITICAL: .blend SHA-256 changed during inspection: {bf}")
        if rc != 0:
            raise RuntimeError(
                f"Blender inspect failed (rc={rc}) for {bf}:\n" + "\n".join(stdout_lines[-60:])
            )

        data = json.loads(out_single.read_text(encoding="utf-8"))
        out_single.unlink(missing_ok=True)
        data["file_integrity"] = {
            "sha256_before": sha_before,
            "sha256_after": sha_after,
            "read_only_verified": sha_before == sha_after,
            "size_bytes": bf.stat().st_size,
            "size_gb": round(bf.stat().st_size / (1024 ** 3), 4),
        }
        data["inspection_process_telemetry"] = {
            "wall_time_sec": elapsed,
            "telemetry": telem,
        }
        inspections.append(data)

    final_report = {
        "timestamp_utc": utc_now_iso(),
        "workspace": str(WORKSPACE),
        "total_blend_files_found": len(blend_files),
        "blend_files": inspections,
    }
    out_path = LOGS_DIR / "blender_inspection.json"
    out_path.write_text(json.dumps(final_report, indent=2), encoding="utf-8")
    print(f"[inspect] Wrote {out_path}")
    return final_report


# ---------------------------------------------------------------------------
# Inner Blender Inspection Implementation (Strictly Read-Only)
# ---------------------------------------------------------------------------

def _blender_inspect(blend_path: Path, out_path: Path) -> None:
    import bpy
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    t_start = time.perf_counter()
    print(f"[INSPECT] Opening read-only: {blend_path}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t_start, 3)
    print(f"[INSPECT] Loaded in {load_sec}s; evaluating view layer...", flush=True)
    bpy.context.view_layer.update()

    scene = bpy.context.scene

    # Collection visibility tree
    col_render_vis: dict[Any, bool] = {}
    col_view_vis: dict[Any, bool] = {}

    def walk_col(col: Any, parent_r: bool, parent_v: bool) -> None:
        r_vis = parent_r and not col.hide_render
        v_vis = parent_v and not col.hide_viewport
        col_render_vis[col] = col_render_vis.get(col, False) or r_vis
        col_view_vis[col] = col_view_vis.get(col, False) or v_vis
        for child in col.children:
            walk_col(child, r_vis, v_vis)

    walk_col(scene.collection, True, True)

    def is_render_visible(obj: Any) -> bool:
        if obj.hide_render:
            return False
        return any(col_render_vis.get(c, False) for c in obj.users_collection)

    def is_viewport_visible(obj: Any) -> bool:
        if obj.hide_viewport or obj.hide_get():
            return False
        return any(col_view_vis.get(c, False) for c in obj.users_collection)

    # Fast mesh stats cache per datablock
    mesh_stats_cache: dict[str, dict[str, int]] = {}

    def get_mesh_stats(mesh: Any) -> dict[str, int]:
        if mesh.name in mesh_stats_cache:
            return mesh_stats_cache[mesh.name]
        n_verts = len(mesh.vertices)
        n_edges = len(mesh.edges)
        n_polys = len(mesh.polygons)
        if n_polys > 0:
            lt = np.empty(n_polys, dtype=np.int32)
            mesh.polygons.foreach_get("loop_total", lt)
            n_tris = int(np.sum(np.maximum(lt - 2, 0)))
        else:
            n_tris = 0
        rec = {"verts": n_verts, "edges": n_edges, "polys": n_polys, "tris": n_tris}
        mesh_stats_cache[mesh.name] = rec
        return rec

    # World AABB helper (exact vertex transform for moderate meshes; bound_box fallback for huge)
    def world_aabb(obj: Any, exact_limit: int = 1_500_000) -> tuple[list[float], list[float], bool]:
        mesh = obj.data
        mw = obj.matrix_world
        if obj.type == "MESH" and len(mesh.vertices) > 0 and len(mesh.vertices) <= exact_limit:
            co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
            mesh.vertices.foreach_get("co", co)
            pts = co.reshape((-1, 3))
            m = np.array(mw, dtype=np.float32)
            wpts = pts @ m[:3, :3].T + m[:3, 3]
            mn = wpts.min(axis=0)
            mx = wpts.max(axis=0)
            return [round(float(x), 4) for x in mn], [round(float(x), 4) for x in mx], True
        corners = [mw @ Vector(c) for c in obj.bound_box]
        mn = [round(min(c[i] for c in corners), 4) for i in range(3)]
        mx = [round(max(c[i] for c in corners), 4) for i in range(3)]
        return mn, mx, False

    print("[INSPECT] Scanning scenes, collections, objects, meshes...", flush=True)

    # Scenes summary
    scenes_info = []
    for sc in bpy.data.scenes:
        ee = sc.eevee
        scenes_info.append({
            "name": sc.name,
            "is_active": sc == scene,
            "render_engine": sc.render.engine,
            "resolution": [sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage],
            "fps": sc.render.fps,
            "fps_base": sc.render.fps_base,
            "frame_range": [sc.frame_start, sc.frame_end, sc.frame_current],
            "active_camera": sc.camera.name if sc.camera else None,
            "world": sc.world.name if sc.world else None,
            "color_management": {
                "view_transform": sc.view_settings.view_transform,
                "look": sc.view_settings.look,
                "exposure": round(float(sc.view_settings.exposure), 4),
                "gamma": round(float(sc.view_settings.gamma), 4),
            },
            "eevee": {
                "taa_render_samples": ee.taa_render_samples,
                "taa_samples": ee.taa_samples,
                "use_shadows": ee.use_shadows,
                "shadow_pool_size": str(ee.shadow_pool_size),
                "shadow_ray_count": ee.shadow_ray_count,
                "shadow_step_count": ee.shadow_step_count,
                "shadow_resolution_scale": round(float(ee.shadow_resolution_scale), 4),
                "use_raytracing": ee.use_raytracing,
            },
            "cycles": {
                "device": sc.cycles.device,
                "samples": sc.cycles.samples,
                "use_denoising": sc.cycles.use_denoising,
            },
            "object_count": len(sc.objects),
        })

    # Object & Mesh accounting
    obj_type_counts_total: dict[str, int] = {}
    obj_type_counts_vis_render: dict[str, int] = {}
    obj_type_counts_hid_render: dict[str, int] = {}

    vis_meshes: list[dict[str, Any]] = []
    hid_mesh_totals = {"objects": 0, "verts": 0, "edges": 0, "polys": 0, "tris": 0}
    vis_mesh_totals = {"objects": 0, "verts": 0, "edges": 0, "polys": 0, "tris": 0}
    vis_mesh_datablocks: set[str] = set()
    hid_mesh_datablocks: set[str] = set()
    datablock_users_vis: dict[str, list[str]] = {}
    datablock_users_all: dict[str, list[str]] = {}

    modifiers_summary: dict[str, int] = {}
    objects_with_modifiers: list[dict[str, Any]] = []
    modifier_vp_render_mismatches: list[dict[str, Any]] = []
    shape_key_meshes: list[dict[str, Any]] = []
    physics_objects: list[dict[str, Any]] = []
    historical_markers: list[dict[str, Any]] = []

    hist_keywords = (
        "mirror", "withdraw", "old", "legacy", "stage", "epoch", "timeline",
        "ruin", "damage", "erosion", "present", "original", "provisional",
        "uncertain", "estimated", "interpretive", "construction", "moss",
    )

    for obj in scene.objects:
        t = obj.type
        rv = is_render_visible(obj)
        obj_type_counts_total[t] = obj_type_counts_total.get(t, 0) + 1
        if rv:
            obj_type_counts_vis_render[t] = obj_type_counts_vis_render.get(t, 0) + 1
        else:
            obj_type_counts_hid_render[t] = obj_type_counts_hid_render.get(t, 0) + 1

        # Modifiers & Physics
        if obj.modifiers:
            mlist = []
            for m in obj.modifiers:
                modifiers_summary[m.type] = modifiers_summary.get(m.type, 0) + 1
                mlist.append({
                    "name": m.name,
                    "type": m.type,
                    "show_viewport": m.show_viewport,
                    "show_render": m.show_render,
                })
                if m.show_viewport != m.show_render:
                    modifier_vp_render_mismatches.append({
                        "object": obj.name,
                        "modifier": m.name,
                        "type": m.type,
                        "show_viewport": m.show_viewport,
                        "show_render": m.show_render,
                        "obj_visible_render": rv,
                    })
                if m.type in ("CLOTH", "FLUID", "SOFT_BODY", "COLLISION", "DYNAMIC_PAINT", "PARTICLE_SYSTEM", "OCEAN"):
                    physics_objects.append({"object": obj.name, "modifier": m.name, "type": m.type, "visible_render": rv})
            objects_with_modifiers.append({"object": obj.name, "visible_render": rv, "modifiers": mlist})

        if getattr(obj, "particle_systems", None) and len(obj.particle_systems) > 0:
            physics_objects.append({"object": obj.name, "particle_systems": [ps.name for ps in obj.particle_systems]})
        if getattr(obj, "rigid_body", None) is not None:
            physics_objects.append({"object": obj.name, "rigid_body": obj.rigid_body.type})

        # Custom properties / historical tags (sample/summarize)
        custom_keys = [k for k in obj.keys() if not k.startswith("_")]
        low_name = obj.name.lower()
        if custom_keys or any(k in low_name for k in ("mirror", "withdraw", "epoch", "stage", "present", "damage", "moss")):
            if len(historical_markers) < 250:
                props = {}
                for k in custom_keys[:10]:
                    val = obj[k]
                    if isinstance(val, (str, int, float, bool)):
                        props[k] = val
                    else:
                        props[k] = str(val)[:120]
                historical_markers.append({
                    "object": obj.name,
                    "visible_render": rv,
                    "collections": [c.name for c in obj.users_collection],
                    "custom_props": props,
                })

        if t == "MESH" and obj.data is not None:
            ms = get_mesh_stats(obj.data)
            datablock_users_all.setdefault(obj.data.name, []).append(obj.name)
            if obj.data.shape_keys and len(obj.data.shape_keys.key_blocks) > 0:
                shape_key_meshes.append({
                    "object": obj.name,
                    "mesh": obj.data.name,
                    "keys": [kb.name for kb in obj.data.shape_keys.key_blocks],
                })
            if rv:
                vis_mesh_totals["objects"] += 1
                vis_mesh_totals["verts"] += ms["verts"]
                vis_mesh_totals["edges"] += ms["edges"]
                vis_mesh_totals["polys"] += ms["polys"]
                vis_mesh_totals["tris"] += ms["tris"]
                vis_mesh_datablocks.add(obj.data.name)
                datablock_users_vis.setdefault(obj.data.name, []).append(obj.name)
                mn, mx, exact = world_aabb(obj)
                vis_meshes.append({
                    "name": obj.name,
                    "mesh": obj.data.name,
                    "collections": [c.name for c in obj.users_collection],
                    "verts": ms["verts"],
                    "polys": ms["polys"],
                    "tris": ms["tris"],
                    "bbox_min": mn,
                    "bbox_max": mx,
                    "bbox_exact": exact,
                    "materials": [sl.material.name if sl.material else None for sl in obj.material_slots],
                    "location": [round(float(x), 4) for x in obj.matrix_world.translation],
                })
            else:
                hid_mesh_totals["objects"] += 1
                hid_mesh_totals["verts"] += ms["verts"]
                hid_mesh_totals["edges"] += ms["edges"]
                hid_mesh_totals["polys"] += ms["polys"]
                hid_mesh_totals["tris"] += ms["tris"]
                hid_mesh_datablocks.add(obj.data.name)

    # Unique mesh datablock totals (visible vs all in file)
    unique_vis_tris = sum(mesh_stats_cache[m]["tris"] for m in vis_mesh_datablocks)
    unique_vis_polys = sum(mesh_stats_cache[m]["polys"] for m in vis_mesh_datablocks)
    unique_vis_verts = sum(mesh_stats_cache[m]["verts"] for m in vis_mesh_datablocks)

    all_datablock_tris = 0
    orphan_mesh_count = 0
    for m in bpy.data.meshes:
        st = get_mesh_stats(m)
        all_datablock_tris += st["tris"]
        if m.users == 0:
            orphan_mesh_count += 1

    instanced_vis = [
        {
            "mesh": mname,
            "instance_count": len(objs),
            "tris_per_instance": mesh_stats_cache[mname]["tris"],
            "total_instanced_tris": mesh_stats_cache[mname]["tris"] * len(objs),
            "sample_objects": objs[:5],
        }
        for mname, objs in datablock_users_vis.items()
        if len(objs) > 1
    ]
    instanced_vis.sort(key=lambda x: x["total_instanced_tris"], reverse=True)

    # Collections hierarchy summary
    collections_summary = []

    def summarize_col(col: Any, depth: int = 0, parent_name: str | None = None) -> None:
        direct_objs = list(col.objects)
        all_objs = list(col.all_objects)
        vis_m = [o for o in all_objs if o.type == "MESH" and is_render_visible(o)]
        hid_m = [o for o in all_objs if o.type == "MESH" and not is_render_visible(o)]
        collections_summary.append({
            "name": col.name,
            "parent": parent_name,
            "depth": depth,
            "hide_viewport": col.hide_viewport,
            "hide_render": col.hide_render,
            "effective_render_visible": col_render_vis.get(col, False),
            "direct_objects": len(direct_objs),
            "recursive_objects": len(all_objs),
            "recursive_visible_meshes": len(vis_m),
            "recursive_hidden_meshes": len(hid_m),
            "recursive_visible_tris": sum(get_mesh_stats(o.data)["tris"] for o in vis_m if o.data),
            "recursive_hidden_tris": sum(get_mesh_stats(o.data)["tris"] for o in hid_m if o.data),
        })
        for ch in col.children:
            summarize_col(ch, depth + 1, col.name)

    summarize_col(scene.collection)

    # Materials & node complexity
    used_mat_names = {m for rec in vis_meshes for m in rec["materials"] if m}
    materials_report = []
    for mat in bpy.data.materials:
        n_nodes = 0
        n_links = 0
        node_types: dict[str, int] = {}
        img_refs: list[str] = []
        if mat.use_nodes and mat.node_tree:
            n_nodes = len(mat.node_tree.nodes)
            n_links = len(mat.node_tree.links)
            for nd in mat.node_tree.nodes:
                node_types[nd.type] = node_types.get(nd.type, 0) + 1
                if nd.type == "TEX_IMAGE" and nd.image:
                    img_refs.append(nd.image.name)
        materials_report.append({
            "name": mat.name,
            "used_by_visible_mesh": mat.name in used_mat_names,
            "users": mat.users,
            "use_nodes": mat.use_nodes,
            "node_count": n_nodes,
            "link_count": n_links,
            "node_types": node_types,
            "images": sorted(set(img_refs)),
        })
    materials_report.sort(key=lambda x: (not x["used_by_visible_mesh"], -x["node_count"], x["name"]))

    # Images / Textures
    images_report = []
    missing_images = []
    packed_count = 0
    external_count = 0
    total_est_rgba8_mb = 0.0
    used_img_names = {im for m in materials_report if m["used_by_visible_mesh"] for im in m["images"]}
    for im in bpy.data.images:
        w, h = int(im.size[0]), int(im.size[1])
        is_packed = im.packed_file is not None
        if is_packed:
            packed_count += 1
        elif im.source == "FILE":
            external_count += 1
        abspath = bpy.path.abspath(im.filepath) if im.filepath else ""
        exists = os.path.exists(abspath) if (abspath and not is_packed) else is_packed
        est_mb = round((w * h * 4) / (1024 ** 2), 2) if (w > 0 and h > 0) else 0.0
        if im.name in used_img_names:
            total_est_rgba8_mb += est_mb
        rec = {
            "name": im.name,
            "source": im.source,
            "filepath": im.filepath,
            "abspath": abspath,
            "is_packed": is_packed,
            "file_exists": exists,
            "size": [w, h],
            "channels": im.channels,
            "colorspace": im.colorspace_settings.name,
            "users": im.users,
            "used_by_visible_material": im.name in used_img_names,
            "est_uncompressed_rgba8_mb": est_mb,
        }
        images_report.append(rec)
        if not is_packed and im.source == "FILE" and not exists:
            missing_images.append(rec)

    # Cameras & Lights
    cameras_report = []
    for o in scene.objects:
        if o.type == "CAMERA":
            c = o.data
            cameras_report.append({
                "name": o.name,
                "is_active": o == scene.camera,
                "type": c.type,
                "lens_mm": round(float(c.lens), 3),
                "ortho_scale": round(float(c.ortho_scale), 3),
                "clip_start": round(float(c.clip_start), 4),
                "clip_end": round(float(c.clip_end), 2),
                "location": [round(float(x), 4) for x in o.matrix_world.translation],
                "rotation_deg": [round(math.degrees(float(a)), 2) for a in o.matrix_world.to_euler()],
                "collections": [col.name for col in o.users_collection],
            })

    lights_report = []
    for o in scene.objects:
        if o.type == "LIGHT":
            l = o.data
            lights_report.append({
                "name": o.name,
                "light_type": l.type,
                "energy": round(float(l.energy), 4),
                "color": [round(float(x), 4) for x in l.color],
                "use_shadow": bool(l.use_shadow),
                "hide_render": o.hide_render,
                "effective_render_visible": is_render_visible(o),
                "location": [round(float(x), 4) for x in o.matrix_world.translation],
                "rotation_deg": [round(math.degrees(float(a)), 2) for a in o.matrix_world.to_euler()],
                "collections": [col.name for col in o.users_collection],
            })

    # Animations / Actions / NLA / Drivers
    actions_report = [
        {"name": a.name, "users": a.users, "frame_range": [round(float(a.frame_range[0]), 2), round(float(a.frame_range[1]), 2)]}
        for a in bpy.data.actions
    ]
    animated_objects = []
    for o in bpy.data.objects:
        ad = o.animation_data
        if ad and (ad.action or len(ad.nla_tracks) > 0 or len(ad.drivers) > 0):
            animated_objects.append({
                "object": o.name,
                "action": ad.action.name if ad.action else None,
                "nla_tracks": len(ad.nla_tracks),
                "drivers": len(ad.drivers),
            })

    # -----------------------------------------------------------------------
    # Quantitative Geometry Diagnostics
    # -----------------------------------------------------------------------
    print("[INSPECT] Running quantitative geometry diagnostics...", flush=True)

    def classify_object(rec: dict[str, Any]) -> str:
        n = rec["name"].lower()
        cols = " ".join(rec["collections"]).lower()
        combo = n + " " + cols
        if any(k in combo for k in ("tree", "foliage", "canopy", "shrub", "bush", "leaf", "leaves", "branch", "vegetation", "grass")):
            return "vegetation"
        if any(k in combo for k in ("stair", "step", "tread", "approach", "ramp")):
            return "staircase_approach"
        if any(k in combo for k in ("terrain", "hillside", "courtyard", "terrace", "ground", "forecourt", "regional", "landscape", "slope", "valley", "earth")):
            return "terrain_ground"
        if any(k in combo for k in ("rock", "cliff", "bedrock", "boulder", "outcrop", "stone slope", "ledge")):
            return "cliff_rock"
        if any(k in combo for k in ("plinth", "jagati", "platform", "foundation", "podium", "retaining")):
            return "plinth_foundation"
        if any(k in combo for k in ("pillar", "column", "capital", "cushion", "collar", "baluster", "spindle", "balcony", "railing", "jali")):
            return "pillars_balconies"
        if any(k in combo for k in ("shikhara", "tower", "amalaka", "kalasha", "roof", "dome", "ceiling", "bhadra", "gavaksha", "crest", "pediment")):
            return "superstructure_roof"
        if any(k in combo for k in ("jina", "sculpt", "statue", "figure", "carv", "niche", "motif", "relief", "panel", "moulding", "architrave", "lintel", "door", "jamb")):
            return "carvings_sculpture_openings"
        if any(k in combo for k in ("wall", "sanctum", "hall", "porch", "mandapa", "ambulatory", "perimeter", "course", "ashlar")):
            return "walls_core_masonry"
        return "other_architecture"

    category_stats: dict[str, dict[str, Any]] = {}
    for rec in vis_meshes:
        cat = classify_object(rec)
        rec["category"] = cat
        cs = category_stats.setdefault(
            cat,
            {
                "object_count": 0,
                "total_tris": 0,
                "bbox_min": [1e9, 1e9, 1e9],
                "bbox_max": [-1e9, -1e9, -1e9],
                "sample_names": [],
            },
        )
        cs["object_count"] += 1
        cs["total_tris"] += rec["tris"]
        for i in range(3):
            cs["bbox_min"][i] = round(min(cs["bbox_min"][i], rec["bbox_min"][i]), 4)
            cs["bbox_max"][i] = round(max(cs["bbox_max"][i], rec["bbox_max"][i]), 4)
        if len(cs["sample_names"]) < 8:
            cs["sample_names"].append(rec["name"])

    # (a) Rear Structure, Foundation, Cliff/Rock Contact & Terrain Elevation
    print("[INSPECT] Diagnostic (a): Rear foundation, rock contact, and terrain elevation...", flush=True)
    # Build BVHs for terrain_ground and cliff_rock objects (excluding huge carving meshes)
    terrain_objs = [bpy.data.objects[r["name"]] for r in vis_meshes if r["category"] == "terrain_ground"]
    rock_objs = [bpy.data.objects[r["name"]] for r in vis_meshes if r["category"] == "cliff_rock"]
    plinth_objs = [bpy.data.objects[r["name"]] for r in vis_meshes if r["category"] == "plinth_foundation"]

    depsgraph = bpy.context.evaluated_depsgraph_get()

    def build_bvh_list(objs: list[Any], max_tris_each: int = 4_000_000) -> list[tuple[str, Any, Any, Any]]:
        built = []
        for o in objs:
            st = get_mesh_stats(o.data)
            if st["tris"] == 0 or st["tris"] > max_tris_each:
                continue
            bvh = BVHTree.FromObject(o, depsgraph)
            mw = o.matrix_world.copy()
            mw_inv = mw.inverted()
            built.append((o.name, bvh, mw, mw_inv))
        return built

    terrain_bvhs = build_bvh_list(terrain_objs)
    rock_bvhs = build_bvh_list(rock_objs)
    plinth_bvhs = build_bvh_list(plinth_objs)

    def raycast_down(bvh_list: list[tuple[str, Any, Any, Any]], x: float, y: float, z_start: float = 80.0) -> tuple[float | None, str | None]:
        best_z = None
        best_name = None
        origin_w = Vector((x, y, z_start))
        target_w = Vector((x, y, z_start - 200.0))
        for name, bvh, mw, mw_inv in bvh_list:
            o_l = mw_inv @ origin_w
            t_l = mw_inv @ target_w
            d_l = (t_l - o_l).normalized()
            hit_loc, _norm, _idx, _dist = bvh.ray_cast(o_l, d_l, 500.0)
            if hit_loc is not None:
                hw = mw @ hit_loc
                if hw.z <= z_start + 1e-3 and (best_z is None or hw.z > best_z):
                    best_z = float(hw.z)
                    best_name = name
        return best_z, best_name

    # Collect architectural core bounds (walls, plinth, superstructure, pillars, carvings)
    arch_cats = {"plinth_foundation", "walls_core_masonry", "superstructure_roof", "pillars_balconies", "carvings_sculpture_openings", "other_architecture"}
    arch_recs = [r for r in vis_meshes if r["category"] in arch_cats]

    # Perimeter & rear elevation profile (X from -16 to +16, Y from -12 to +14)
    # Also find actual rear/west wall & plinth bounds first
    plinth_list = [
        {"name": r["name"], "tris": r["tris"], "bbox_min": r["bbox_min"], "bbox_max": r["bbox_max"], "collections": r["collections"]}
        for r in vis_meshes
        if r["category"] == "plinth_foundation"
    ]
    rock_list = [
        {"name": r["name"], "tris": r["tris"], "bbox_min": r["bbox_min"], "bbox_max": r["bbox_max"], "collections": r["collections"]}
        for r in vis_meshes
        if r["category"] == "cliff_rock"
    ]
    terrain_list = [
        {"name": r["name"], "tris": r["tris"], "bbox_min": r["bbox_min"], "bbox_max": r["bbox_max"], "collections": r["collections"]}
        for r in vis_meshes
        if r["category"] == "terrain_ground"
    ]

    # Sample rear/west perimeter elevation grid (X in [-14..2], Y in [-10..10])
    rear_elevation_grid = []
    all_support_bvhs = terrain_bvhs + rock_bvhs
    for x in (-14.0, -12.0, -10.5, -9.0, -7.5, -6.0, -4.5, -3.0, 0.0, 4.0, 8.0, 12.0):
        for y in (-8.0, -5.0, -2.0, 0.0, 2.0, 5.0, 8.0):
            tz, tn = raycast_down(terrain_bvhs, x, y, 80.0)
            rz, rn = raycast_down(rock_bvhs, x, y, 80.0)
            pz, pn = raycast_down(plinth_bvhs, x, y, 80.0)
            # Also find lowest Z of any plinth or wall mesh covering (x, y)
            covering_arch = [
                r for r in arch_recs
                if r["bbox_min"][0] <= x <= r["bbox_max"][0] and r["bbox_min"][1] <= y <= r["bbox_max"][1]
            ]
            arch_z_min = min((r["bbox_min"][2] for r in covering_arch), default=None)
            support_z = max([z for z in (tz, rz) if z is not None], default=None)
            gap_m = round(arch_z_min - support_z, 4) if (arch_z_min is not None and support_z is not None) else None
            if covering_arch or x <= -6.0:
                rear_elevation_grid.append({
                    "x": x,
                    "y": y,
                    "terrain_z": round(tz, 4) if tz is not None else None,
                    "terrain_obj": tn,
                    "rock_z": round(rz, 4) if rz is not None else None,
                    "rock_obj": rn,
                    "plinth_top_z": round(pz, 4) if pz is not None else None,
                    "arch_bbox_z_min": round(arch_z_min, 4) if arch_z_min is not None else None,
                    "support_max_z": round(support_z, 4) if support_z is not None else None,
                    "arch_above_support_gap_m": gap_m,
                })

    # Detect floating / unsupported meshes across ALL architectural + plinth + stair meshes
    # Check each object's bottom center and 4 bottom corners against terrain + rock + plinth + other arch meshes
    floating_candidates = []
    # Also check rear architectural objects specifically (x_min < -2.0 and z_min < 4.0)
    rear_low_arch_objects = []
    for r in vis_meshes:
        if r["category"] in ("terrain_ground", "cliff_rock", "vegetation"):
            continue
        x0, y0, z0 = r["bbox_min"]
        x1, y1, z1 = r["bbox_max"]
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        # Cast downward from z0 + 0.05 to find terrain/rock/plinth immediately underneath
        sample_pts = [
            (cx, cy),
            (x0 + 0.1 * (x1 - x0), y0 + 0.1 * (y1 - y0)),
            (x1 - 0.1 * (x1 - x0), y0 + 0.1 * (y1 - y0)),
            (x0 + 0.1 * (x1 - x0), y1 - 0.1 * (y1 - y0)),
            (x1 - 0.1 * (x1 - x0), y1 - 0.1 * (y1 - y0)),
        ]
        # Only raycast base/low objects (z0 < 3.5) or rear objects (x0 < -2.0) against terrain+rock
        if z0 < 4.0 or x0 < -2.0:
            gaps_to_ground_rock = []
            ground_hits = []
            for sx, sy in sample_pts:
                sz, sn = raycast_down(all_support_bvhs, sx, sy, z0 + 0.25)
                if sz is not None:
                    gaps_to_ground_rock.append(z0 - sz)
                    ground_hits.append((round(sx, 2), round(sy, 2), round(sz, 3), sn))
                else:
                    # Try from higher up to see if mesh is embedded below ground/rock
                    sz_hi, sn_hi = raycast_down(all_support_bvhs, sx, sy, 80.0)
                    if sz_hi is not None:
                        gaps_to_ground_rock.append(z0 - sz_hi)
                        ground_hits.append((round(sx, 2), round(sy, 2), round(sz_hi, 3), sn_hi))
                    else:
                        gaps_to_ground_rock.append(None)

            valid_gaps = [g for g in gaps_to_ground_rock if g is not None]
            # Check if ANY other non-self visible architectural/plinth mesh bbox supports it vertically within 0.05m
            supported_by_arch = False
            for other in vis_meshes:
                if other["name"] == r["name"] or other["category"] in ("terrain_ground", "cliff_rock", "vegetation"):
                    continue
                ox0, oy0, oz0 = other["bbox_min"]
                ox1, oy1, oz1 = other["bbox_max"]
                if ox1 >= x0 - 0.05 and ox0 <= x1 + 0.05 and oy1 >= y0 - 0.05 and oy0 <= y1 + 0.05:
                    if oz0 <= z0 + 0.05 and oz1 >= z0 - 0.08:
                        supported_by_arch = True
                        break

            min_gap = round(min(valid_gaps), 4) if valid_gaps else None
            max_gap = round(max(valid_gaps), 4) if valid_gaps else None
            missing_ground_corners = sum(1 for g in gaps_to_ground_rock if g is None)

            if x0 < -2.0 and z0 < 3.5:
                rear_low_arch_objects.append({
                    "name": r["name"],
                    "category": r["category"],
                    "tris": r["tris"],
                    "bbox_min": r["bbox_min"],
                    "bbox_max": r["bbox_max"],
                    "min_gap_to_terrain_rock_m": min_gap,
                    "max_gap_to_terrain_rock_m": max_gap,
                    "missing_ground_corners": missing_ground_corners,
                    "supported_by_other_arch_bbox": supported_by_arch,
                })

            if (not supported_by_arch) and ((min_gap is not None and min_gap > 0.05) or missing_ground_corners == len(sample_pts)):
                floating_candidates.append({
                    "name": r["name"],
                    "category": r["category"],
                    "tris": r["tris"],
                    "bbox_min": r["bbox_min"],
                    "bbox_max": r["bbox_max"],
                    "min_gap_to_terrain_rock_m": min_gap,
                    "max_gap_to_terrain_rock_m": max_gap,
                    "missing_ground_corners": missing_ground_corners,
                    "ground_hits": ground_hits[:3],
                })

    rear_low_arch_objects.sort(key=lambda x: (x["bbox_min"][0], -(x["max_gap_to_terrain_rock_m"] or -999)))
    floating_candidates.sort(key=lambda x: -(x["min_gap_to_terrain_rock_m"] if x["min_gap_to_terrain_rock_m"] is not None else 999))

    # Detailed plinth underside perimeter check (sample every 1.0m around Temple plinth / foundation meshes!)
    plinth_perimeter_gaps = []
    for p_rec in plinth_list:
        p_obj = bpy.data.objects[p_rec["name"]]
        if len(p_obj.data.vertices) == 0 or len(p_obj.data.vertices) > 1_000_000:
            continue
        # Extract lowest vertices of this plinth/foundation mesh in world space
        co = np.empty(len(p_obj.data.vertices) * 3, dtype=np.float32)
        p_obj.data.vertices.foreach_get("co", co)
        pts = co.reshape((-1, 3))
        m = np.array(p_obj.matrix_world, dtype=np.float32)
        wpts = pts @ m[:3, :3].T + m[:3, 3]
        # Bin by 1m x 1m XY grid and find lowest Z in each cell
        ix = np.floor(wpts[:, 0]).astype(np.int32)
        iy = np.floor(wpts[:, 1]).astype(np.int32)
        cells: dict[tuple[int, int], tuple[float, float, float]] = {}
        for k in range(len(wpts)):
            key = (int(ix[k]), int(iy[k]))
            zval = float(wpts[k, 2])
            if key not in cells or zval < cells[key][2]:
                cells[key] = (float(wpts[k, 0]), float(wpts[k, 1]), zval)
        cell_gaps = []
        for (gx, gy), (px, py, pz) in sorted(cells.items()):
            tz, tn = raycast_down(terrain_bvhs, px, py, 80.0)
            rz, rn = raycast_down(rock_bvhs, px, py, 80.0)
            sup_z = max([z for z in (tz, rz) if z is not None], default=None)
            gap = round(pz - sup_z, 4) if sup_z is not None else None
            if gap is None or gap > 0.05:
                cell_gaps.append({
                    "x": round(px, 3),
                    "y": round(py, 3),
                    "plinth_z_min": round(pz, 4),
                    "terrain_z": round(tz, 4) if tz is not None else None,
                    "rock_z": round(rz, 4) if rz is not None else None,
                    "vertical_gap_m": gap,
                })
        cell_gaps.sort(key=lambda c: -(c["vertical_gap_m"] if c["vertical_gap_m"] is not None else 999))
        plinth_perimeter_gaps.append({
            "plinth_object": p_rec["name"],
            "bbox_min": p_rec["bbox_min"],
            "bbox_max": p_rec["bbox_max"],
            "total_1m_cells": len(cells),
            "cells_with_gap_over_5cm_or_no_support": len(cell_gaps),
            "max_gap_m": max((c["vertical_gap_m"] for c in cell_gaps if c["vertical_gap_m"] is not None), default=None),
            "worst_cells": cell_gaps[:30],
        })

    # (b) Front Staircase (+X East entrance) Diagnostic
    print("[INSPECT] Diagnostic (b): Front staircase (+X east entrance) analysis...", flush=True)
    stair_recs = [
        r for r in vis_meshes
        if r["category"] == "staircase_approach"
        or (
            r["bbox_max"][0] > 6.5
            and r["bbox_min"][2] < 4.5
            and any(k in r["name"].lower() for k in ("stair", "step", "tread", "approach", "porch", "entry", "entrance", "terrace", "courtyard", "balustrade", "parapet", "rail", "plinth"))
        )
    ]

    stair_object_details = []
    # Also analyze horizontal upward-facing tread surfaces across all staircase_approach objects
    tread_planes_all: list[dict[str, Any]] = []
    for r in stair_recs:
        o = bpy.data.objects[r["name"]]
        dims = [round(r["bbox_max"][i] - r["bbox_min"][i], 4) for i in range(3)]
        detail = {
            "name": r["name"],
            "category": r["category"],
            "collections": r["collections"],
            "tris": r["tris"],
            "bbox_min": r["bbox_min"],
            "bbox_max": r["bbox_max"],
            "dims_xyz": dims,
        }
        # Extract horizontal upward faces for staircase_approach meshes (reasonable poly count)
        if r["category"] == "staircase_approach" and len(o.data.polygons) <= 300_000:
            mw = o.matrix_world
            rot3 = mw.to_3x3()
            z_clusters: dict[int, list[tuple[float, float, float, float, float, float]]] = {}
            for p in o.data.polygons:
                wn = (rot3 @ p.normal).normalized()
                if wn.z > 0.85 and p.area > 0.002:
                    verts_w = [mw @ o.data.vertices[vi].co for vi in p.vertices]
                    xs = [v.x for v in verts_w]
                    ys = [v.y for v in verts_w]
                    zs = [v.z for v in verts_w]
                    z_mean = sum(zs) / len(zs)
                    # Cluster by 2cm vertical buckets
                    bucket = int(round(z_mean / 0.02))
                    z_clusters.setdefault(bucket, []).append(
                        (min(xs), max(xs), min(ys), max(ys), z_mean, float(p.area))
                    )
            levels = []
            for bucket in sorted(z_clusters.keys()):
                items = z_clusters[bucket]
                area_sum = sum(it[5] for it in items)
                if area_sum < 0.05:
                    continue
                x0 = min(it[0] for it in items)
                x1 = max(it[1] for it in items)
                y0 = min(it[2] for it in items)
                y1 = max(it[3] for it in items)
                zm = sum(it[4] * it[5] for it in items) / area_sum
                lv = {
                    "object": r["name"],
                    "z_m": round(zm, 4),
                    "x_min": round(x0, 4),
                    "x_max": round(x1, 4),
                    "y_min": round(y0, 4),
                    "y_max": round(y1, 4),
                    "dx_m": round(x1 - x0, 4),
                    "dy_m": round(y1 - y0, 4),
                    "area_m2": round(area_sum, 4),
                }
                levels.append(lv)
                tread_planes_all.append(lv)
            # Compute consecutive rises between levels in this object
            rises = [round(levels[i + 1]["z_m"] - levels[i]["z_m"], 4) for i in range(len(levels) - 1)]
            detail["horizontal_tread_levels_count"] = len(levels)
            detail["horizontal_tread_levels"] = levels
            detail["consecutive_rises_m"] = rises
            if rises:
                detail["rise_min_m"] = round(min(rises), 4)
                detail["rise_mean_m"] = round(statistics.mean(rises), 4)
                detail["rise_max_m"] = round(max(rises), 4)
        stair_object_details.append(detail)

    # Check top-of-stairs vs porch plinth / floor elevation & overlap
    porch_floor_candidates = [
        {
            "name": r["name"],
            "bbox_min": r["bbox_min"],
            "bbox_max": r["bbox_max"],
            "tris": r["tris"],
        }
        for r in vis_meshes
        if any(k in r["name"].lower() for k in ("porch", "plinth", "terrace", "courtyard", "floor", "tread", "step", "stair"))
        and r["bbox_max"][0] > 4.0
        and r["bbox_min"][2] < 4.0
    ]

    # (c) Overlapping / Duplicate / Disconnected Meshes & High-Poly Hotspots
    print("[INSPECT] Diagnostic (c): Duplicates, overlaps, and high-poly hotspots...", flush=True)
    by_tris = sorted(vis_meshes, key=lambda x: -x["tris"])
    total_vtris = max(vis_mesh_totals["tris"], 1)
    top30_hotspots = [
        {
            "rank": idx + 1,
            "name": r["name"],
            "mesh": r["mesh"],
            "category": r["category"],
            "collections": r["collections"],
            "tris": r["tris"],
            "share_pct": round(100.0 * r["tris"] / total_vtris, 3),
            "verts": r["verts"],
            "bbox_min": r["bbox_min"],
            "bbox_max": r["bbox_max"],
        }
        for idx, r in enumerate(by_tris[:30])
    ]
    hotspot_concentration = {
        "top_10_tris": sum(r["tris"] for r in by_tris[:10]),
        "top_10_share_pct": round(100.0 * sum(r["tris"] for r in by_tris[:10]) / total_vtris, 2),
        "top_50_tris": sum(r["tris"] for r in by_tris[:50]),
        "top_50_share_pct": round(100.0 * sum(r["tris"] for r in by_tris[:50]) / total_vtris, 2),
        "top_100_tris": sum(r["tris"] for r in by_tris[:100]),
        "top_100_share_pct": round(100.0 * sum(r["tris"] for r in by_tris[:100]) / total_vtris, 2),
    }

    # Exact coincident / duplicate visible meshes (same tri count & nearly identical world bbox within 5mm)
    exact_duplicates = []
    high_iou_overlaps = []
    # Bucket by rounded bbox center (0.5m cells) for fast O(N) check
    spatial_buckets: dict[tuple[int, int, int], list[int]] = {}
    for idx, r in enumerate(vis_meshes):
        cx = int(round(0.5 * (r["bbox_min"][0] + r["bbox_max"][0]) * 2))
        cy = int(round(0.5 * (r["bbox_min"][1] + r["bbox_max"][1]) * 2))
        cz = int(round(0.5 * (r["bbox_min"][2] + r["bbox_max"][2]) * 2))
        spatial_buckets.setdefault((cx, cy, cz), []).append(idx)

    seen_pairs: set[tuple[int, int]] = set()
    for idxs in spatial_buckets.values():
        if len(idxs) < 2 or len(idxs) > 80:
            continue
        for i in range(len(idxs)):
            a = vis_meshes[idxs[i]]
            av = max(
                (a["bbox_max"][0] - a["bbox_min"][0])
                * (a["bbox_max"][1] - a["bbox_min"][1])
                * (a["bbox_max"][2] - a["bbox_min"][2]),
                1e-9,
            )
            for j in range(i + 1, len(idxs)):
                pair = (min(idxs[i], idxs[j]), max(idxs[i], idxs[j]))
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                b = vis_meshes[idxs[j]]
                bv = max(
                    (b["bbox_max"][0] - b["bbox_min"][0])
                    * (b["bbox_max"][1] - b["bbox_min"][1])
                    * (b["bbox_max"][2] - b["bbox_min"][2]),
                    1e-9,
                )
                ix0 = max(a["bbox_min"][0], b["bbox_min"][0])
                iy0 = max(a["bbox_min"][1], b["bbox_min"][1])
                iz0 = max(a["bbox_min"][2], b["bbox_min"][2])
                ix1 = min(a["bbox_max"][0], b["bbox_max"][0])
                iy1 = min(a["bbox_max"][1], b["bbox_max"][1])
                iz1 = min(a["bbox_max"][2], b["bbox_max"][2])
                if ix1 <= ix0 or iy1 <= iy0 or iz1 <= iz0:
                    continue
                inter = (ix1 - ix0) * (iy1 - iy0) * (iz1 - iz0)
                union = av + bv - inter
                iou = inter / max(union, 1e-9)
                if iou > 0.98 and a["tris"] == b["tris"]:
                    exact_duplicates.append({
                        "obj_a": a["name"],
                        "obj_b": b["name"],
                        "tris": a["tris"],
                        "iou": round(iou, 4),
                        "bbox_min": a["bbox_min"],
                        "bbox_max": a["bbox_max"],
                    })
                elif iou > 0.80:
                    high_iou_overlaps.append({
                        "obj_a": a["name"],
                        "obj_b": b["name"],
                        "tris_a": a["tris"],
                        "tris_b": b["tris"],
                        "iou": round(iou, 4),
                    })

    # Overall scene bounding box (all visible meshes vs temple architecture only)
    def union_bbox(recs: list[dict[str, Any]]) -> dict[str, list[float]]:
        if not recs:
            return {"min": [0, 0, 0], "max": [0, 0, 0]}
        return {
            "min": [round(min(r["bbox_min"][i] for r in recs), 4) for i in range(3)],
            "max": [round(max(r["bbox_max"][i] for r in recs), 4) for i in range(3)],
        }

    report = {
        "blend_file": str(blend_path),
        "blender_version_used": bpy.app.version_string,
        "load_time_sec": load_sec,
        "scenes": scenes_info,
        "collections": collections_summary,
        "object_counts": {
            "total": len(scene.objects),
            "by_type_total": obj_type_counts_total,
            "by_type_visible_render": obj_type_counts_vis_render,
            "by_type_hidden_render": obj_type_counts_hid_render,
        },
        "mesh_summary": {
            "total_mesh_datablocks_in_file": len(bpy.data.meshes),
            "orphan_mesh_datablocks": orphan_mesh_count,
            "all_datablocks_total_tris": all_datablock_tris,
            "visible_in_render": {
                **vis_mesh_totals,
                "unique_mesh_datablocks": len(vis_mesh_datablocks),
                "unique_datablocks_verts": unique_vis_verts,
                "unique_datablocks_polys": unique_vis_polys,
                "unique_datablocks_tris": unique_vis_tris,
                "instanced_datablock_count": len(instanced_vis),
                "top_instanced_meshes": instanced_vis[:25],
            },
            "hidden_in_render": {
                **hid_mesh_totals,
                "unique_mesh_datablocks": len(hid_mesh_datablocks),
            },
        },
        "materials": {
            "total_count": len(bpy.data.materials),
            "used_by_visible_count": len(used_mat_names),
            "items": materials_report,
        },
        "textures_images": {
            "total_count": len(bpy.data.images),
            "packed_count": packed_count,
            "external_file_count": external_count,
            "missing_external_count": len(missing_images),
            "used_by_visible_materials_count": len(used_img_names),
            "est_visible_textures_uncompressed_rgba8_mb": round(total_est_rgba8_mb, 2),
            "missing_images": missing_images,
            "items": images_report,
        },
        "modifiers": {
            "counts_by_type": modifiers_summary,
            "objects_with_modifiers_count": len(objects_with_modifiers),
            "viewport_render_mismatches_count": len(modifier_vp_render_mismatches),
            "viewport_render_mismatches": modifier_vp_render_mismatches[:50],
            "objects_with_modifiers_sample": objects_with_modifiers[:50],
        },
        "shape_keys": {
            "count": len(shape_key_meshes),
            "items": shape_key_meshes[:50],
        },
        "animations_and_physics": {
            "actions_count": len(actions_report),
            "actions": actions_report,
            "animated_objects_count": len(animated_objects),
            "animated_objects": animated_objects[:50],
            "physics_objects_count": len(physics_objects),
            "physics_objects": physics_objects[:50],
            "has_rigidbody_world": scene.rigidbody_world is not None,
        },
        "cameras": {
            "count": len(cameras_report),
            "items": cameras_report,
        },
        "lights": {
            "count": len(lights_report),
            "items": lights_report,
        },
        "existing_historical_states_audit": {
            "note": "Only 1 canonical .blend file exists in workspace (v57 provisional fresh-sandstone reconstruction). Checked collections, hidden objects, and custom properties for alternate/historical states.",
            "hidden_collections": [c["name"] for c in collections_summary if not c["effective_render_visible"]],
            "marker_objects_count": len(historical_markers),
            "marker_objects_sample": historical_markers[:60],
        },
        "geometry_diagnostics": {
            "overall_visible_bbox": union_bbox(vis_meshes),
            "temple_architecture_bbox": union_bbox(arch_recs),
            "category_breakdown": category_stats,
            "rear_structure_and_foundation": {
                "plinth_foundation_objects": plinth_list,
                "cliff_rock_objects": rock_list,
                "terrain_ground_objects": terrain_list,
                "plinth_underside_gap_audit": plinth_perimeter_gaps,
                "rear_low_arch_objects_count": len(rear_low_arch_objects),
                "rear_low_arch_objects_sample": rear_low_arch_objects[:40],
                "floating_mesh_candidates_count": len(floating_candidates),
                "floating_mesh_candidates_top40": floating_candidates[:40],
                "rear_and_perimeter_elevation_grid": rear_elevation_grid,
            },
            "front_staircase_east_entrance": {
                "matched_objects_count": len(stair_object_details),
                "stair_objects": stair_object_details,
                "porch_plinth_floor_context": porch_floor_candidates[:40],
            },
            "overlaps_duplicates_and_hotspots": {
                "exact_coincident_duplicates_count": len(exact_duplicates),
                "exact_coincident_duplicates": exact_duplicates[:40],
                "high_iou_overlaps_count": len(high_iou_overlaps),
                "high_iou_overlaps": high_iou_overlaps[:40],
                "hotspot_concentration": hotspot_concentration,
                "top30_high_poly_objects": top30_hotspots,
            },
        },
    }

    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[INSPECT] Completed in {round(time.perf_counter() - t_start, 2)}s -> {out_path}", flush=True)


# ---------------------------------------------------------------------------
# Phase 3: Representative ~20-Frame Eevee GPU Benchmark + Cycles OptiX Probe
# ---------------------------------------------------------------------------

def _get_benchmark_camera_shots() -> list[dict[str, Any]]:
    """Canonical diagnostic and complexity benchmark shots across v57 geometry.

    Verified against v57 geometry bounds (+X East entrance, +Y North rock side, +Z Up):
    - Temple architecture bbox: X[-10.95, 11.32], Y[-6.25, 5.90], Z[0.05, 16.06]
    - Temple plinth: X[-10.63, 8.06], Y[-5.51, 5.64], Z[0.12, 1.28] (gap 6.8-16.0cm above terrace)
    - Rev22 doorway steps 1..4: X[7.68, 9.28], Y[-0.85, 0.85], Z[0.0525, 1.3025]
    - NE hillside approach stairs (27 steps): X[13.025, 24.855], Y[1.86, 10.14], Z[-0.13, 3.56]
    """
    return [
        # --- 8 frames @ 640x360 (Stage 1 preview: low Eevee samples=4, simplified daylight) ---
        {
            "id": "s1_01_full_overview_se",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "original_completed_temple_draft_overview",
            "pos": [32.0, -35.0, 21.0],
            "target": [0.5, 0.5, 6.0],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_02_rear_west_floating_diag",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "rear_structure_foundation_diagnostic",
            "pos": [-25.0, -16.0, 6.5],
            "target": [-6.5, -1.5, 3.8],
            "lens": 35.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_03_rear_nw_cliff_contact",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "rear_nw_cliff_rock_contact_diagnostic",
            "pos": [-19.0, 16.0, 11.5],
            "target": [-6.5, 2.5, 3.2],
            "lens": 36.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_04_front_staircase_diag",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "front_staircase_east_entrance_diagnostic",
            "pos": [27.5, -14.5, 9.5],
            "target": [14.5, 2.2, 2.0],
            "lens": 32.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_05_east_doorway_steps_closeup",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "east_porch_doorway_steps_plinth_junction",
            "pos": [17.5, -3.5, 2.5],
            "target": [8.8, 0.0, 1.3],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_06_pillar_carving_detail",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "detailed_geometry_pillars_carvings",
            "pos": [15.8, -4.2, 2.6],
            "target": [9.8, -0.3, 2.3],
            "lens": 45.0,
            "exposure": 0.45,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_07_site_vegetation_hillside",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "site_terrain_and_vegetation",
            "pos": [-32.0, 32.0, 26.0],
            "target": [0.0, 2.0, 5.0],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s1_08_interior_hall_pillars",
            "group": "stage1_640x360",
            "resolution": [640, 360],
            "samples": 4,
            "category": "detailed_interior_hall_pillars",
            "pos": [6.5, -0.3, 2.9],
            "target": [-3.0, 0.0, 3.1],
            "lens": 24.0,
            "exposure": 1.1,
            "lighting": "steady_daylight",
        },
        # --- 6 frames @ 854x480 (Stage 2 preview: medium Eevee samples=8) ---
        {
            "id": "s2_01_full_overview_se",
            "group": "stage2_854x480",
            "resolution": [854, 480],
            "samples": 8,
            "category": "original_completed_temple_draft_overview",
            "pos": [32.0, -35.0, 21.0],
            "target": [0.5, 0.5, 6.0],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s2_02_rear_west_floating_diag",
            "group": "stage2_854x480",
            "resolution": [854, 480],
            "samples": 8,
            "category": "rear_structure_foundation_diagnostic",
            "pos": [-25.0, -16.0, 6.5],
            "target": [-6.5, -1.5, 3.8],
            "lens": 35.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s2_03_front_staircase_diag",
            "group": "stage2_854x480",
            "resolution": [854, 480],
            "samples": 8,
            "category": "front_staircase_east_entrance_diagnostic",
            "pos": [27.5, -14.5, 9.5],
            "target": [14.5, 2.2, 2.0],
            "lens": 32.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s2_04_south_shikhara_carvings",
            "group": "stage2_854x480",
            "resolution": [854, 480],
            "samples": 8,
            "category": "detailed_geometry_shikhara_south_facade",
            "pos": [-2.0, -24.0, 9.0],
            "target": [-1.5, -1.0, 7.2],
            "lens": 42.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s2_05_site_vegetation_hillside",
            "group": "stage2_854x480",
            "resolution": [854, 480],
            "samples": 8,
            "category": "site_terrain_and_vegetation",
            "pos": [-32.0, 32.0, 26.0],
            "target": [0.0, 2.0, 5.0],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "steady_daylight",
        },
        {
            "id": "s2_06_interior_hall_pillars",
            "group": "stage2_854x480",
            "resolution": [854, 480],
            "samples": 8,
            "category": "detailed_interior_hall_pillars",
            "pos": [6.5, -0.3, 2.9],
            "target": [-3.0, 0.0, 3.1],
            "lens": 24.0,
            "exposure": 1.1,
            "lighting": "steady_daylight",
        },
        # --- 6 frames @ 1920x1080 (Stage 3/4 high-quality Eevee samples=16) ---
        {
            "id": "s3_01_full_overview_1080p",
            "group": "stage3_4_1920x1080",
            "resolution": [1920, 1080],
            "samples": 16,
            "category": "original_completed_temple_draft_overview",
            "pos": [32.0, -35.0, 21.0],
            "target": [0.5, 0.5, 6.0],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "high_quality_daylight",
        },
        {
            "id": "s3_02_rear_floating_diag_1080p",
            "group": "stage3_4_1920x1080",
            "resolution": [1920, 1080],
            "samples": 16,
            "category": "rear_structure_foundation_diagnostic",
            "pos": [-25.0, -16.0, 6.5],
            "target": [-6.5, -1.5, 3.8],
            "lens": 35.0,
            "exposure": 0.35,
            "lighting": "high_quality_daylight",
        },
        {
            "id": "s3_03_front_staircase_diag_1080p",
            "group": "stage3_4_1920x1080",
            "resolution": [1920, 1080],
            "samples": 16,
            "category": "front_staircase_east_entrance_diagnostic",
            "pos": [27.5, -14.5, 9.5],
            "target": [14.5, 2.2, 2.0],
            "lens": 32.0,
            "exposure": 0.35,
            "lighting": "high_quality_daylight",
        },
        {
            "id": "s3_04_carvings_pillars_closeup_1080p",
            "group": "stage3_4_1920x1080",
            "resolution": [1920, 1080],
            "samples": 16,
            "category": "detailed_geometry_pillars_carvings",
            "pos": [15.8, -4.2, 2.6],
            "target": [9.8, -0.3, 2.3],
            "lens": 45.0,
            "exposure": 0.45,
            "lighting": "high_quality_daylight",
        },
        {
            "id": "s3_05_site_vegetation_1080p",
            "group": "stage3_4_1920x1080",
            "resolution": [1920, 1080],
            "samples": 16,
            "category": "site_terrain_and_vegetation",
            "pos": [-32.0, 32.0, 26.0],
            "target": [0.0, 2.0, 5.0],
            "lens": 38.0,
            "exposure": 0.35,
            "lighting": "high_quality_daylight",
        },
        {
            "id": "s3_06_aerial_site_overview_1080p",
            "group": "stage3_4_1920x1080",
            "resolution": [1920, 1080],
            "samples": 16,
            "category": "aerial_complete_site_overview",
            "pos": [36.0, -40.0, 34.0],
            "target": [2.0, 1.0, 4.5],
            "lens": 36.0,
            "exposure": 0.35,
            "lighting": "high_quality_daylight",
        },
    ]


def run_benchmark_host(shots_override_json: Path | None = None) -> dict[str, Any]:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)

    blend_files = find_all_blend_files(WORKSPACE)
    if not blend_files:
        raise FileNotFoundError(f"No .blend files found under {WORKSPACE}")
    main_blend = blend_files[0]

    sha_before = sha256_file(main_blend)

    # 1) Run Eevee GPU benchmark in a single Blender process (using animation blocks per resolution
    # so GPU scene buffers stay warm exactly like production animation rendering!)
    eevee_tmp = LOGS_DIR / "_tmp_eevee_bench.json"
    cmd = [
        str(BLENDER_EXE),
        "--background",
        "--factory-startup",
        "--python-exit-code", "1",
        "--python", str(Path(__file__).resolve()),
        "--",
        "--blender-internal",
        "benchmark-eevee",
        "--blend", str(main_blend),
        "--out", str(eevee_tmp),
        "--renders-dir", str(RENDERS_DIR),
    ]
    if shots_override_json is not None:
        cmd.extend(["--shots-json", str(shots_override_json)])

    print(f"[benchmark] Launching Eevee GPU benchmark on {main_blend.name}...", flush=True)
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    poller = TelemetryPoller(target_pid=proc.pid, interval_sec=0.5)
    poller.start()
    eevee_logs: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        line_s = line.rstrip()
        eevee_logs.append(line_s)
        if line_s.startswith("[BENCH]") or "Error:" in line_s or "Saved:" in line_s:
            print(line_s, flush=True)
    rc = proc.wait()
    eevee_telem = poller.stop()
    eevee_wall = round(time.perf_counter() - t0, 3)

    sha_mid = sha256_file(main_blend)
    if sha_before != sha_mid:
        raise RuntimeError("CRITICAL: .blend SHA-256 changed during Eevee benchmark!")
    if rc != 0:
        raise RuntimeError(f"Eevee benchmark failed (rc={rc}):\n" + "\n".join(eevee_logs[-60:]))

    eevee_data = json.loads(eevee_tmp.read_text(encoding="utf-8"))
    eevee_tmp.unlink(missing_ok=True)

    # 2) Run 1 single Cycles OptiX probe (640x360, 8 samples + denoiser) to verify OptiX works on RTX 3050
    optix_tmp = LOGS_DIR / "_tmp_optix_probe.json"
    optix_cmd = [
        str(BLENDER_EXE),
        "--background",
        "--factory-startup",
        "--python-exit-code", "1",
        "--python", str(Path(__file__).resolve()),
        "--",
        "--blender-internal",
        "probe-optix",
        "--blend", str(main_blend),
        "--out", str(optix_tmp),
        "--renders-dir", str(RENDERS_DIR),
    ]
    print("[benchmark] Launching Cycles OptiX compatibility probe (180s guard)...", flush=True)
    t1 = time.perf_counter()
    optix_env = os.environ.copy()
    optix_env["OPTIX_CACHE_PATH"] = tempfile.gettempdir()
    oproc = subprocess.Popen(optix_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=optix_env)
    opoller = TelemetryPoller(target_pid=oproc.pid, interval_sec=0.5)
    opoller.start()
    optix_logs: list[str] = []

    def _read_optix_out() -> None:
        assert oproc.stdout is not None
        for line in oproc.stdout:
            ls = line.rstrip()
            optix_logs.append(ls)
            if ls.startswith("[OPTIX]") or "Error:" in ls or "Saved:" in ls or "Out of memory" in ls:
                print(ls, flush=True)

    reader_t = threading.Thread(target=_read_optix_out, daemon=True)
    reader_t.start()
    optix_timed_out = False
    try:
        orc = oproc.wait(timeout=180)
    except subprocess.TimeoutExpired:
        optix_timed_out = True
        print("[OPTIX] Exceeded 180s guard on full 211M-tri v57 scene; terminating probe cleanly.", flush=True)
        oproc.terminate()
        try:
            oproc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            oproc.kill()
        orc = -1
    reader_t.join(timeout=5.0)
    optix_telem = opoller.stop()
    optix_wall = round(time.perf_counter() - t1, 3)

    sha_after = sha256_file(main_blend)
    if sha_before != sha_after:
        raise RuntimeError("CRITICAL: .blend SHA-256 changed during OptiX probe!")

    if optix_tmp.exists():
        optix_data = json.loads(optix_tmp.read_text(encoding="utf-8"))
        optix_tmp.unlink(missing_ok=True)
        if optix_timed_out:
            optix_data["status"] = "FACTORY_OPTIX_OK_V57_TIMED_OUT_180S_EXCEEDS_4GB_VRAM"
            optix_data["v57_probe_ok"] = False
            optix_data["v57_probe_error"] = "Timed out at 180s building/tracing 211M-tri OptiX BVH on 4 GB VRAM"
            optix_data["tail_log"] = optix_logs[-20:]
    else:
        optix_data = {
            "status": "FAILED_OR_OOM_ON_FULL_V57",
            "returncode": orc,
            "timed_out": optix_timed_out,
            "tail_log": optix_logs[-30:],
        }
    optix_data["wall_time_sec"] = optix_wall
    optix_data["telemetry"] = optix_telem

    # Aggregate statistics per resolution group
    frames = eevee_data["frames"]
    by_group: dict[str, list[dict[str, Any]]] = {}
    for fr in frames:
        by_group.setdefault(fr["group"], []).append(fr)

    group_stats: dict[str, Any] = {}
    for gname, gframes in by_group.items():
        all_times = [f["render_sec"] for f in gframes]
        warm_times = [f["render_sec"] for f in gframes[1:]] if len(gframes) > 1 else all_times
        group_stats[gname] = {
            "frame_count": len(gframes),
            "resolution": gframes[0]["resolution"],
            "eevee_samples": gframes[0]["samples"],
            "first_frame_cold_sec": round(all_times[0], 3),
            "warm_frames_count": len(warm_times),
            "warm_mean_sec": round(statistics.mean(warm_times), 3),
            "warm_median_sec": round(statistics.median(warm_times), 3),
            "warm_min_sec": round(min(warm_times), 3),
            "warm_max_sec": round(max(warm_times), 3),
            "all_frames_mean_sec": round(statistics.mean(all_times), 3),
            "all_frames_total_sec": round(sum(all_times), 3),
            "all_pngs_verified": all(f["png_exists"] and f["png_bytes"] > 1000 for f in gframes),
        }

    # Compute realistic Stage 1-4 rendering time estimates
    # Include startup/load overhead per batch (e.g. 200 frames/batch for animations) AND
    # explicit complexity overhead multipliers for unimplemented weathering/moss/rain/physics stages
    load_plus_cold = eevee_data["blend_load_sec"] + (
        group_stats["stage1_640x360"]["first_frame_cold_sec"] if "stage1_640x360" in group_stats else 60.0
    )

    def est_stage(
        frames_n: int,
        warm_sec: float,
        batch_size: int,
        cold_startup_sec: float,
        complexity_low_mult: float,
        complexity_high_mult: float,
    ) -> dict[str, Any]:
        batches = max(1, math.ceil(frames_n / batch_size))
        baseline_sec = frames_n * warm_sec + batches * cold_startup_sec
        adj_low_sec = frames_n * warm_sec * complexity_low_mult + batches * cold_startup_sec
        adj_high_sec = frames_n * warm_sec * complexity_high_mult + batches * cold_startup_sec
        return {
            "target_frames": frames_n,
            "assumed_batch_size": batch_size,
            "batches": batches,
            "measured_warm_sec_per_frame": round(warm_sec, 3),
            "cold_startup_per_batch_sec": round(cold_startup_sec, 1),
            "baseline_current_scene_sec": round(baseline_sec, 1),
            "baseline_current_scene_min": round(baseline_sec / 60.0, 1),
            "baseline_current_scene_hr": round(baseline_sec / 3600.0, 2),
            "complexity_margin_range": [complexity_low_mult, complexity_high_mult],
            "adjusted_with_future_effects_min_range": [
                round(adj_low_sec / 60.0, 1),
                round(adj_high_sec / 60.0, 1),
            ],
            "adjusted_with_future_effects_hr_range": [
                round(adj_low_sec / 3600.0, 2),
                round(adj_high_sec / 3600.0, 2),
            ],
        }

    s1_warm = group_stats["stage1_640x360"]["warm_mean_sec"]
    s2_warm = group_stats["stage2_854x480"]["warm_mean_sec"]
    s3_warm = group_stats["stage3_4_1920x1080"]["warm_mean_sec"]
    s1_cold = eevee_data["blend_load_sec"] + group_stats["stage1_640x360"]["first_frame_cold_sec"]
    s2_cold = eevee_data["blend_load_sec"] + group_stats["stage2_854x480"]["first_frame_cold_sec"]
    s3_cold = eevee_data["blend_load_sec"] + group_stats["stage3_4_1920x1080"]["first_frame_cold_sec"]

    estimates = {
        "methodology_note": (
            "Estimates combine measured warm per-frame Eevee GPU render times with measured .blend load + "
            "cold GPU upload overhead amortized over batches, plus explicit complexity margins for not-yet-implemented "
            "historical stages (stone weathering shaders, moss/lichen biological growth, rainfall/wetness particles/ripples, "
            "and dynamic scaffolding/rubble construction/collapse geometry). Must be re-benchmarked once those systems exist."
        ),
        "stage_1_preview_1800f_640x360": est_stage(1800, s1_warm, 300, s1_cold, 1.15, 1.50),
        "stage_2_preview_3600f_854x480": est_stage(3600, s2_warm, 300, s2_cold, 1.35, 2.00),
        "stage_3_stills_30f_1920x1080_eevee": est_stage(30, s3_warm, 30, s3_cold, 1.50, 2.25),
        "stage_4_final_3600f_1920x1080_eevee": est_stage(3600, s3_warm, 200, s3_cold, 1.50, 2.50),
    }

    category_coverage = {
        "present_in_current_v57_blend": [
            "original_completed_temple_draft (Maladevi-Reconstruction-v57-middle-tier-PROVISIONAL.blend — fresh warm sandstone draft)",
            "detailed_geometry (211M triangles across pillars, balconies, carvings, niches, shikhara, interior hall)",
            "basic_site_terrain_and_sparse_vegetation (hillside terrain, Rock33 bedrock, provisional coarse trees)",
        ],
        "not_yet_implemented_in_blend_require_rebenchmark": [
            "present_day_temple_state_in_blender (exists only as web .mxr.gz timeline assets in output/timeline-evolution/, NOT as a .blend scene)",
            "moss_lichen_vegetation_overgrowth_shaders_and_scatter",
            "rainfall_particles_wet_stone_roughness_and_puddles",
            "construction_staging_scaffolding_cranes_course_by_course_assembly",
            "stone_deterioration_erosion_cracks_and_collapse_physics_debris",
        ],
    }

    report = {
        "timestamp_utc": utc_now_iso(),
        "blend_file": str(main_blend),
        "file_integrity": {
            "sha256_before": sha_before,
            "sha256_after": sha_after,
            "read_only_verified": sha_before == sha_after,
        },
        "eevee_benchmark": {
            "renderer": "BLENDER_EEVEE (GPU OpenGL on RTX 3050 Laptop GPU)",
            "blend_load_sec": eevee_data["blend_load_sec"],
            "scene_setup_sec": eevee_data["scene_setup_sec"],
            "in_memory_texture_mip_downscale_applied": eevee_data["resized_images"],
            "in_memory_hidden_objects_purged_for_ram": eevee_data["in_memory_hidden_purged"],
            "eevee_settings_by_group": eevee_data["eevee_settings_by_group"],
            "gpu_context": eevee_data["gpu_context"],
            "total_frames_rendered": len(frames),
            "total_wall_time_sec": eevee_wall,
            "velocity_buffer_fallback_warnings": sum(
                1 for ln in eevee_logs if "velocity geometry buffer" in ln.lower()
            ),
            "group_summary": group_stats,
            "frames": frames,
            "process_and_gpu_telemetry": eevee_telem,
        },
        "cycles_optix_probe": optix_data,
        "benchmark_category_coverage": category_coverage,
        "updated_stage_1_to_4_estimates": estimates,
    }

    out_path = LOGS_DIR / "stage_0_benchmark.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[benchmark] Wrote {out_path}")
    return report


# ---------------------------------------------------------------------------
# Inner Blender Benchmark Runners (Strictly Read-Only, Never Saves .blend)
# ---------------------------------------------------------------------------

def _setup_consistent_daylight(bpy: Any, scene: Any) -> tuple[Any, Any, Any, Any]:
    from mathutils import Vector

    for obj in scene.objects:
        if obj.type == "LIGHT":
            obj.hide_render = True

    world = bpy.data.worlds.new("STAGE0_BENCH_DAYLIGHT")
    world.use_nodes = True
    scene.world = world
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.38, 0.54, 0.74, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    sun_data = bpy.data.lights.new("STAGE0_SUN", "SUN")
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.94, 0.85)
    sun_data.angle = math.radians(0.6)
    sun = bpy.data.objects.new("STAGE0_SUN", sun_data)
    scene.collection.objects.link(sun)
    # Warm morning/mid-morning sun from ESE illuminating both East entrance & South facade
    sun_dir = Vector((0.55, -0.52, 0.65)).normalized()
    sun.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()

    def make_area(name: str, pos: tuple[float, float, float], tgt: tuple[float, float, float], energy: float, size: float, col: tuple[float, float, float]) -> Any:
        d = bpy.data.lights.new(name, "AREA")
        d.energy = energy
        d.shape = "DISK"
        d.size = size
        d.color = col
        d.use_shadow = False
        o = bpy.data.objects.new(name, d)
        scene.collection.objects.link(o)
        o.location = pos
        o.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        return o

    sky_fill = make_area("STAGE0_SKY_FILL", (0, -10, 32), (0, 0, 2), 4000.0, 45.0, (0.72, 0.84, 1.0))
    west_fill = make_area("STAGE0_WEST_READABILITY_FILL", (-26, -10, 14), (-4, 0, 3), 1800.0, 20.0, (0.85, 0.90, 0.96))
    int_fill = make_area("STAGE0_INTERIOR_FILL", (5.5, 0.0, 4.2), (-1.5, 0.0, 2.5), 70.0, 5.0, (1.0, 0.88, 0.74))
    return sun, sky_fill, west_fill, int_fill


def _cap_large_env_images_in_memory(bpy: Any, max_dim: int = 2048) -> list[dict[str, Any]]:
    """In-memory-only image mip cap for 8K generic environment textures so 4 GB VRAM stays safe."""
    resized = []
    for im in bpy.data.images:
        w, h = int(im.size[0]), int(im.size[1])
        if max(w, h) > max_dim and any(
            k in (im.name + " " + im.filepath).lower()
            for k in ("rock_face", "dry_ground_rocks", "sandstone", "ground", "cliff")
        ):
            ratio = max_dim / max(w, h)
            nw, nh = max(1, round(w * ratio)), max(1, round(h * ratio))
            im.scale(nw, nh)
            im.update()
            resized.append({"image": im.name, "original_size": [w, h], "in_memory_render_size": [nw, nh]})
    return resized


def _purge_hidden_in_memory_only(bpy: Any, scene: Any) -> dict[str, int]:
    """Drop hidden/withdrawn objects and unused packed reference images IN MEMORY ONLY.

    Never saves or alters the .blend file on disk. Preserves 100% of the 3,814 visible
    meshes (all 211,179,005 visible triangles) and all modifier/constraint/ID dependencies,
    preventing 194M dead hidden triangles from thrashing 16 GB system RAM during Eevee GPU upload.
    """
    col_vis: dict[Any, bool] = {}

    def walk(col: Any, parent_vis: bool = True) -> None:
        vis = parent_vis and not col.hide_render
        col_vis[col] = col_vis.get(col, False) or vis
        for ch in col.children:
            walk(ch, vis)

    walk(scene.collection, True)
    visible = {
        o for o in scene.objects
        if o.type == "MESH" and not o.hide_render and any(col_vis.get(c, False) for c in o.users_collection)
    }

    def refs(owner: Any) -> set[Any]:
        res = set()
        for prop in owner.bl_rna.properties:
            if prop.type != "POINTER" or prop.identifier == "rna_type":
                continue
            try:
                val = getattr(owner, prop.identifier)
            except (AttributeError, RuntimeError):
                continue
            if isinstance(val, bpy.types.Object):
                res.add(val)
            elif isinstance(val, bpy.types.Collection):
                res.update(val.all_objects)
        return res

    keep = set(visible) | {o for o in bpy.data.objects if o.type != "MESH"}
    q = list(keep)
    while q:
        o = q.pop()
        deps = set()
        if o.parent:
            deps.add(o.parent)
        for m in o.modifiers:
            deps.update(refs(m))
        for c in o.constraints:
            deps.update(refs(c))
        for d in deps:
            if d not in keep:
                keep.add(d)
                q.append(d)

    meshes_before = len(bpy.data.meshes)
    images_before = len(bpy.data.images)
    removed_objs = 0
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
            removed_objs += 1

    # Also release fake-user locks on unreferenced images/meshes IN MEMORY ONLY
    used_imgs = set()
    for o in visible:
        for sl in o.material_slots:
            mat = sl.material
            if mat and mat.use_nodes and mat.node_tree:
                for nd in mat.node_tree.nodes:
                    if nd.type == "TEX_IMAGE" and nd.image:
                        used_imgs.add(nd.image)
    for im in list(bpy.data.images):
        if im not in used_imgs:
            im.use_fake_user = False
            if im.users == 0:
                bpy.data.images.remove(im)

    for bucket in (bpy.data.meshes, bpy.data.materials, bpy.data.node_groups):
        for db in list(bucket):
            db.use_fake_user = False

    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    return {
        "visible_meshes_preserved": len(visible),
        "hidden_objects_purged_in_memory": removed_objs,
        "mesh_datablocks_before": meshes_before,
        "mesh_datablocks_after": len(bpy.data.meshes),
        "images_before": images_before,
        "images_after": len(bpy.data.images),
    }


def _blender_benchmark_eevee(blend_path: Path, out_path: Path, renders_dir: Path, shots_json: Path | None) -> None:
    import bpy
    from mathutils import Vector

    renders_dir.mkdir(parents=True, exist_ok=True)
    shots = json.loads(shots_json.read_text(encoding="utf-8")) if shots_json else _get_benchmark_camera_shots()

    t0 = time.perf_counter()
    print(f"[BENCH] Loading {blend_path.name} (read-only)...", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t0, 3)
    print(f"[BENCH] Loaded in {load_sec}s", flush=True)

    t_setup0 = time.perf_counter()
    scene = bpy.context.scene
    bpy.context.view_layer.update()

    # Strictly in-memory-only RAM hygiene (never saves .blend): drop hidden withdrawn objects
    # (194M hidden tris) & unused packed reference photos while keeping 100% of 3,814 visible meshes.
    purge_stats = _purge_hidden_in_memory_only(bpy, scene)
    print(f"[BENCH] In-memory RAM hygiene: {purge_stats}", flush=True)
    resized = _cap_large_env_images_in_memory(bpy, max_dim=2048)
    print(f"[BENCH] In-memory 8K->2K texture mips capped: {len(resized)} images", flush=True)

    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15
    scene.render.use_motion_blur = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    _setup_consistent_daylight(bpy, scene)

    cam_data = bpy.data.cameras.new("STAGE0_BENCH_CAMERA")
    cam_data.clip_start = 0.05
    cam_data.clip_end = 2000.0
    cam_obj = bpy.data.objects.new("STAGE0_BENCH_CAMERA", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    scene_setup_sec = round(time.perf_counter() - t_setup0, 3)

    # Group shots by resolution/quality block and render each block with animation=True
    # so Eevee keeps the 211M-triangle GPU geometry resident between frames of each block!
    groups_order: list[str] = []
    grouped: dict[str, list[dict[str, Any]]] = {}
    for sh in shots:
        g = sh["group"]
        if g not in grouped:
            groups_order.append(g)
            grouped[g] = []
        grouped[g].append(sh)

    eevee_settings_by_group: dict[str, Any] = {}
    all_frame_results: list[dict[str, Any]] = []
    gpu_context_info: dict[str, Any] = {}

    for gname in groups_order:
        gshots = grouped[gname]
        w, h = gshots[0]["resolution"]
        samples = gshots[0]["samples"]
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.eevee.taa_render_samples = samples
        scene.eevee.use_shadows = True
        if gname == "stage1_640x360":
            scene.eevee.shadow_pool_size = "128"
            scene.eevee.shadow_ray_count = 1
            scene.eevee.shadow_step_count = 4
            scene.eevee.shadow_resolution_scale = 0.6
            scene.eevee.use_raytracing = False
        elif gname == "stage2_854x480":
            scene.eevee.shadow_pool_size = "128"
            scene.eevee.shadow_ray_count = 1
            scene.eevee.shadow_step_count = 6
            scene.eevee.shadow_resolution_scale = 0.75
            scene.eevee.use_raytracing = False
        else:
            scene.eevee.shadow_pool_size = "256"
            scene.eevee.shadow_ray_count = 2
            scene.eevee.shadow_step_count = 6
            scene.eevee.shadow_resolution_scale = 0.85
            scene.eevee.use_raytracing = False

        eevee_settings_by_group[gname] = {
            "resolution": [w, h],
            "taa_render_samples": samples,
            "shadow_pool_size": str(scene.eevee.shadow_pool_size),
            "shadow_ray_count": scene.eevee.shadow_ray_count,
            "shadow_step_count": scene.eevee.shadow_step_count,
            "shadow_resolution_scale": round(float(scene.eevee.shadow_resolution_scale), 3),
            "use_raytracing": bool(scene.eevee.use_raytracing),
        }

        state = {"frame_start_t": 0.0, "active_shot": None}
        group_results: list[dict[str, Any]] = []

        def on_frame_change(sc: Any) -> None:
            idx = sc.frame_current - 1
            if 0 <= idx < len(gshots):
                sh = gshots[idx]
                state["active_shot"] = sh
                cam_obj.location = Vector(sh["pos"])
                cam_obj.rotation_euler = (Vector(sh["target"]) - Vector(sh["pos"])).to_track_quat("-Z", "Y").to_euler()
                cam_data.lens = float(sh["lens"])
                sc.view_settings.exposure = float(sh["exposure"])
                state["frame_start_t"] = time.perf_counter()

        def on_render_write(sc: Any) -> None:
            dt = round(time.perf_counter() - state["frame_start_t"], 3)
            sh = state["active_shot"]
            if sh is None:
                return
            src_png = renders_dir / f"_{gname}_{sc.frame_current:04d}.png"
            dst_png = renders_dir / f"{sh['id']}.png"
            if src_png.exists():
                if dst_png.exists():
                    dst_png.unlink()
                src_png.rename(dst_png)
            exists = dst_png.exists()
            nbytes = dst_png.stat().st_size if exists else 0
            rec = {
                "id": sh["id"],
                "group": gname,
                "category": sh["category"],
                "resolution": sh["resolution"],
                "samples": sh["samples"],
                "camera_pos": sh["pos"],
                "camera_target": sh["target"],
                "lens_mm": sh["lens"],
                "render_sec": dt,
                "output_png": str(dst_png),
                "png_exists": exists,
                "png_bytes": nbytes,
            }
            group_results.append(rec)
            print(f"[BENCH] {gname} | {sh['id']} ({w}x{h} @ {samples}spp) -> {dt:.3f}s ({nbytes} bytes)", flush=True)

        bpy.app.handlers.frame_change_pre.clear()
        bpy.app.handlers.render_write.clear()
        bpy.app.handlers.frame_change_pre.append(on_frame_change)
        bpy.app.handlers.render_write.append(on_render_write)

        scene.frame_start = 1
        scene.frame_end = len(gshots)
        scene.render.filepath = str(renders_dir / f"_{gname}_")
        scene.frame_set(0)

        print(f"[BENCH] Starting group {gname}: {len(gshots)} frames @ {w}x{h}, {samples} samples...", flush=True)
        bpy.ops.render.render(animation=True)
        all_frame_results.extend(group_results)

        if not gpu_context_info:
            import gpu
            gpu_context_info = {
                "vendor": gpu.platform.vendor_get(),
                "renderer": gpu.platform.renderer_get(),
                "version": gpu.platform.version_get(),
                "device_type": gpu.platform.device_type_get(),
                "backend_type": gpu.platform.backend_type_get(),
            }

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.render_write.clear()

    result = {
        "blend_load_sec": load_sec,
        "scene_setup_sec": scene_setup_sec,
        "resized_images": resized,
        "in_memory_hidden_purged": purge_stats,
        "gpu_context": gpu_context_info,
        "eevee_settings_by_group": eevee_settings_by_group,
        "frames": all_frame_results,
    }
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"[BENCH] All {len(all_frame_results)} Eevee frames finished.", flush=True)


def _blender_probe_optix(blend_path: Path, out_path: Path, renders_dir: Path) -> None:
    """Test 1 Cycles OptiX probe on RTX 3050 (first on minimal test, then on bounded v57 subset or full scene)."""
    import bpy
    from mathutils import Vector

    renders_dir.mkdir(parents=True, exist_ok=True)
    # Part A: Factory-scene OptiX verification (proves OptiX kernel compiles & executes on RTX 3050)
    t_a0 = time.perf_counter()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    optix_devs = []
    for d in prefs.devices:
        d.use = (d.type == "OPTIX")
        if d.type == "OPTIX":
            optix_devs.append({"name": d.name, "id": d.id, "use": d.use})
    s.cycles.device = "GPU"
    s.cycles.samples = 16
    s.cycles.use_denoising = True
    try:
        s.cycles.denoiser = "OPTIX"
    except Exception:
        pass
    s.render.resolution_x = 640
    s.render.resolution_y = 360
    s.render.resolution_percentage = 100
    tmp_cube = Path(tempfile.gettempdir()) / "stage0_optix_sanity.png"
    s.render.filepath = str(tmp_cube)
    bpy.ops.render.render(write_still=True)
    sanity_sec = round(time.perf_counter() - t_a0, 3)
    sanity_ok = tmp_cube.exists() and tmp_cube.stat().st_size > 500
    tmp_cube.unlink(missing_ok=True)
    print(f"[OPTIX] Factory OptiX sanity render: ok={sanity_ok} in {sanity_sec}s on {optix_devs}", flush=True)
    # Persist Part A result immediately in case Part B hits 4GB VRAM limit/timeout on 211M tris
    out_path.write_text(
        json.dumps(
            {
                "status": "FACTORY_OPTIX_OK_V57_IN_PROGRESS",
                "optix_devices": optix_devs,
                "factory_sanity_ok": sanity_ok,
                "factory_sanity_sec": sanity_sec,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Part B: Attempt Cycles OptiX on the actual v57 scene (640x360, 8 samples + OptiX denoiser)
    # Note: 211M triangles on 4 GB VRAM may exceed OptiX BVH memory and either spill to host RAM or OOM;
    # testing this directly gives us ground-truth feasibility for optional Stage 3 Cycles stills!
    t_load0 = time.perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    load_sec = round(time.perf_counter() - t_load0, 3)

    s = bpy.context.scene
    optix_purge = _purge_hidden_in_memory_only(bpy, s)
    print(f"[OPTIX] In-memory RAM hygiene: {optix_purge}", flush=True)
    _cap_large_env_images_in_memory(bpy, max_dim=1024)
    _setup_consistent_daylight(bpy, s)

    cam_data = bpy.data.cameras.new("STAGE0_OPTIX_CAM")
    cam_data.clip_start = 0.05
    cam_data.clip_end = 2000.0
    cam_obj = bpy.data.objects.new("STAGE0_OPTIX_CAM", cam_data)
    s.collection.objects.link(cam_obj)
    s.camera = cam_obj
    pos = Vector((30.0, -34.0, 20.0))
    tgt = Vector((0.0, 0.5, 6.2))
    cam_obj.location = pos
    cam_obj.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 38.0

    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "OPTIX")
    s.cycles.device = "GPU"
    s.cycles.samples = 8
    s.cycles.use_denoising = True
    try:
        s.cycles.denoiser = "OPTIX"
    except Exception:
        pass
    s.render.resolution_x = 640
    s.render.resolution_y = 360
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "AgX"
    s.view_settings.exposure = 0.35

    optix_png = renders_dir / "probe_cycles_optix_640x360.png"
    s.render.filepath = str(optix_png)
    t_r0 = time.perf_counter()
    v57_error = None
    try:
        bpy.ops.render.render(write_still=True)
    except Exception as exc:
        v57_error = str(exc)
    render_sec = round(time.perf_counter() - t_r0, 3)
    v57_ok = optix_png.exists() and optix_png.stat().st_size > 1000 and v57_error is None
    print(f"[OPTIX] v57 640x360@8spp OptiX result: ok={v57_ok}, render_sec={render_sec}s, err={v57_error}", flush=True)

    out_path.write_text(
        json.dumps(
            {
                "status": "PASS" if v57_ok else "FACTORY_OPTIX_OK_BUT_V57_EXCEEDS_4GB_VRAM",
                "optix_devices": optix_devs,
                "factory_sanity_ok": sanity_ok,
                "factory_sanity_sec": sanity_sec,
                "v57_blend_load_sec": load_sec,
                "v57_probe_resolution": [640, 360],
                "v57_probe_samples": 8,
                "v57_probe_ok": v57_ok,
                "v57_probe_render_sec": render_sec,
                "v57_probe_error": v57_error,
                "output_png": str(optix_png) if v57_ok else None,
                "png_bytes": optix_png.stat().st_size if optix_png.exists() else 0,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Entrypoint Dispatch (Host CLI vs Blender Internal CLI)
# ---------------------------------------------------------------------------

def main() -> None:
    if "--blender-internal" in sys.argv:
        idx = sys.argv.index("--blender-internal")
        bargs = sys.argv[idx + 1:]
        parser = argparse.ArgumentParser()
        parser.add_argument("subcmd", choices=["inspect", "benchmark-eevee", "probe-optix"])
        parser.add_argument("--blend", required=True)
        parser.add_argument("--out", required=True)
        parser.add_argument("--renders-dir", default=str(RENDERS_DIR))
        parser.add_argument("--shots-json", default=None)
        ns = parser.parse_args(bargs)
        if ns.subcmd == "inspect":
            _blender_inspect(Path(ns.blend), Path(ns.out))
        elif ns.subcmd == "benchmark-eevee":
            _blender_benchmark_eevee(
                Path(ns.blend),
                Path(ns.out),
                Path(ns.renders_dir),
                Path(ns.shots_json) if ns.shots_json else None,
            )
        elif ns.subcmd == "probe-optix":
            _blender_probe_optix(Path(ns.blend), Path(ns.out), Path(ns.renders_dir))
        return

    parser = argparse.ArgumentParser(description="Stage 0 Hardware, Blender Inspection & Eevee GPU Benchmark")
    parser.add_argument("command", choices=["verify-hardware", "inspect", "benchmark", "all"])
    parser.add_argument("--shots-json", default=None, help="Optional JSON override for benchmark shots")
    ns = parser.parse_args()

    if ns.command in ("verify-hardware", "all"):
        run_verify_hardware()
    if ns.command in ("inspect", "all"):
        run_inspect_host()
    if ns.command in ("benchmark", "all"):
        run_benchmark_host(Path(ns.shots_json) if ns.shots_json else None)


if __name__ == "__main__":
    main()
