@echo off
REM Erstellt den grossen Bericht (10 Jahre) und oeffnet ihn im Browser.
cd /d "%~dp0"
set PYTHONUTF8=1
py main.py
pause
