$ErrorActionPreference = 'Stop'
$stopFile = Join-Path $PSScriptRoot 'output\download-records\STOP-ORIGINAL-DOWNLOADS'
Set-Content -LiteralPath $stopFile -Value 'Stop requested locally.'
Write-Host 'The original-image queue will stop safely at its next check. Saved files are retained.'
