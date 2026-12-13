@echo off
REM Schaltet den Morgen-Agenten ein (startet agent_einrichten.py).
cd /d "%~dp0"
py agent_einrichten.py
pause
