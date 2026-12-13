@echo off
REM Erstellt den Morgenbericht sofort und oeffnet ihn im Browser.
cd /d "%~dp0"
set PYTHONUTF8=1
py morgen.py
pause
