@echo off
REM Wird jeden Morgen automatisch von Windows gestartet (siehe 4_morgen_agent_einrichten.bat).
REM Alles, was das Programm schreibt, landet in ausgabe\morgen\protokoll.txt
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist "ausgabe\morgen" mkdir "ausgabe\morgen"
echo ===== %date% %time% ===== >> "ausgabe\morgen\protokoll.txt"
py morgen.py >> "ausgabe\morgen\protokoll.txt" 2>&1
