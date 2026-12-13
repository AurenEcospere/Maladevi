@echo off
REM Launch Chrome or Edge explicitly bound to the discrete NVIDIA GeForce RTX 3050 GPU
REM for WebGL2 High-Performance 3D Streaming + WebGPU WGSL Compute Acceleration.
set URL=http://localhost:8788
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" --force_high_performance_gpu --enable-unsafe-webgpu --use-angle=d3d11 "%URL%"
  exit /b 0
)
if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" (
  start "" "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" --force_high_performance_gpu --enable-unsafe-webgpu --use-angle=d3d11 "%URL%"
  exit /b 0
)
start "" "%URL%"
