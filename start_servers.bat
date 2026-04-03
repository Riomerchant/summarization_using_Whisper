@echo off
REM ============================================================
REM  start_servers.bat
REM  Launches Django (port 8000) and FastAPI/Uvicorn (port 8001)
REM  simultaneously in separate terminal windows.
REM ============================================================

SET ROOT=%~dp0
SET VENV_PYTHON=%ROOT%.venv\Scripts\python.exe
SET VENV_PYTHON_REL=..\.venv\Scripts\python.exe

echo ===========================================
echo  Starting Django + FastAPI servers...
echo ===========================================

REM ── Django ──────────────────────────────────────────────────
start "Django Server (port 8000)" cmd /k ^
    "cd /d "%ROOT%django_backend" && "%ROOT%.venv\Scripts\python.exe" manage.py runserver 8000"

REM ── FastAPI ─────────────────────────────────────────────────
start "FastAPI Server (port 8001)" cmd /k ^
    "cd /d "%ROOT%fastapi_service" && "%ROOT%.venv\Scripts\python.exe" -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload"

echo.
echo  Both servers are starting in separate windows:
echo    Django  --^> http://127.0.0.1:8000
echo    FastAPI --^> http://127.0.0.1:8001
echo    FastAPI docs --^> http://127.0.0.1:8001/docs
echo.
echo  Close those windows (or press Ctrl+C inside them) to stop each server.
pause
