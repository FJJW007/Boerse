@echo off
REM Schaltet den Morgen-Agenten aus (startet agent_einrichten.py --aus).
cd /d "%~dp0"
py agent_einrichten.py --aus
pause
