$ErrorActionPreference = 'Stop'
$mediaWorkspace = $PSScriptRoot
$recordFolder = Join-Path $mediaWorkspace 'output\download-records'
$queueScript = Join-Path $mediaWorkspace 'download_original_queue.py'
$lockFile = Join-Path $recordFolder 'original-download-queue.lock'
$stopFile = Join-Path $recordFolder 'STOP-ORIGINAL-DOWNLOADS'
$runtimePython = 'C:\Users\sriva\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
if (Test-Path -LiteralPath $lockFile) {
    $queuePid = [int](Get-Content -LiteralPath $lockFile -Raw)
    $queueProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $queuePid" -ErrorAction SilentlyContinue
    if ($queueProcess -and $queueProcess.CommandLine -like "*$queueScript*") {
        Write-Host "The original-image queue is already running (PID $queuePid)."
        exit 0
    }
    Remove-Item -LiteralPath $lockFile
}
if (Test-Path -LiteralPath $stopFile) { Remove-Item -LiteralPath $stopFile }
$queueWorker = Start-Process -FilePath $runtimePython -ArgumentList @('-X', 'utf8', ('"' + $queueScript + '"')) -WorkingDirectory $mediaWorkspace -WindowStyle Hidden -RedirectStandardOutput (Join-Path $recordFolder 'queue.stdout.log') -RedirectStandardError (Join-Path $recordFolder 'queue.stderr.log') -PassThru
Write-Host "Original-image queue started (PID $($queueWorker.Id))."
Write-Host (Join-Path $mediaWorkspace 'output\original-download-progress.html')
