# ============================================================
#  start_servers.ps1
#  Launches Django (port 8000) and FastAPI/Uvicorn (port 8001)
#  simultaneously in separate PowerShell windows.
#  Usage: Right-click -> "Run with PowerShell"
#         OR from terminal: .\start_servers.ps1
# ============================================================

$Root        = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython  = Join-Path $Root ".venv\Scripts\python.exe"
$DjangoDir   = Join-Path $Root "django_backend"
$FastApiDir  = Join-Path $Root "fastapi_service"

# -- Validate venv exists ---------------------------------------------------
if (-not (Test-Path $VenvPython)) {
    Write-Host "[ERROR] Virtual environment not found at: $VenvPython" -ForegroundColor Red
    Write-Host "        Create it with:  python -m venv .venv" -ForegroundColor Yellow
    Write-Host "        Then install:    .venv\Scripts\pip install -r requirements.txt" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Starting Django + FastAPI servers..."    -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# -- Django ------------------------------------------------------------------
$djangoArgs = "-NoExit", "-Command",
    "Set-Location '$DjangoDir'; " +
    "Write-Host 'Django Server starting on http://127.0.0.1:8000' -ForegroundColor Green; " +
    "& '$VenvPython' manage.py runserver 8000"

Start-Process powershell -ArgumentList $djangoArgs `
    -WindowStyle Normal

Start-Sleep -Milliseconds 800   # small delay so Django window opens first

# -- FastAPI -----------------------------------------------------------------
$fastapiArgs = "-NoExit", "-Command",
    "Set-Location '$FastApiDir'; " +
    "Write-Host 'FastAPI Server starting on http://127.0.0.1:8001' -ForegroundColor Magenta; " +
    "Write-Host 'Interactive docs -> http://127.0.0.1:8001/docs' -ForegroundColor Magenta; " +
    "& '$VenvPython' -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload"

Start-Process powershell -ArgumentList $fastapiArgs `
    -WindowStyle Normal

Write-Host " Django  --> http://127.0.0.1:8000"       -ForegroundColor Green
Write-Host " FastAPI --> http://127.0.0.1:8001"        -ForegroundColor Magenta
Write-Host " Docs    --> http://127.0.0.1:8001/docs"   -ForegroundColor Magenta
Write-Host ""
Write-Host " Both servers launched in separate windows." -ForegroundColor Cyan
Write-Host " Close those windows or press Ctrl+C inside them to stop." -ForegroundColor Yellow
Write-Host ""
