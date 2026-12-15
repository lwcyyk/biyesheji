@echo off
setlocal
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
python -B system.py
if errorlevel 1 pause
endlocal
