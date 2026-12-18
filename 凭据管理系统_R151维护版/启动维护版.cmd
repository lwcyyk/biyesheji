@echo off
setlocal
cd /d "%~dp0" || exit /b 1
python -B verify.py && python -B base\maintenance.py
if errorlevel 1 pause
