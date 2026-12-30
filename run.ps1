$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Package install failed." }
Write-Host "Open http://localhost:8000"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --port 8000
