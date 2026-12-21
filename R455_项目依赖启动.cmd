@echo off
setlocal
cd /d "%~dp0" || exit /b 1
py -3.14 -B -X utf8 "%~dp0r455_local.py" %*
if errorlevel 1 pause
