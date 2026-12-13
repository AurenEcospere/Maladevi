@echo off
setlocal
title Maladevi Temple v57 · Public HTTPS Internet Tunnel
cd /d "%~dp0\..\.."

echo ============================================================================
echo   AUREN HERITAGE LAB · MALADEVI TEMPLE v57 PUBLIC INTERNET TUNNEL
echo ============================================================================
echo.

REM 1. Ensure local Node.js server is running on http://127.0.0.1:8788
powershell -NoProfile -Command "try { $tcp = New-Object System.Net.Sockets.TcpClient('127.0.0.1', 8788); $tcp.Close(); exit 0 } catch { exit 1 }"
if errorlevel 1 (
    echo [1/2] Starting local Maladevi Research XR server on http://127.0.0.1:8788 ...
    start "Maladevi Server (Port 8788)" cmd /c "node sites\maladevi-research-xr\server\server.mjs"
    timeout /t 2 /nobreak >nul
) else (
    echo [1/2] Local Maladevi server is already running on http://127.0.0.1:8788
)

echo [2/2] Opening free HTTPS + WebSocket Cloudflare Tunnel ...
echo       Copy the https://*.trycloudflare.com link printed below to share!
echo       (Press Ctrl+C anytime to stop public internet sharing.)
echo.

"sites\maladevi-research-xr\bin\cloudflared.exe" tunnel --url http://127.0.0.1:8788 --no-autoupdate
pause
