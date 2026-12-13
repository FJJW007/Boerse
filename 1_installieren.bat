@echo off
REM Installiert die benoetigten Python-Pakete. Nur einmal noetig (und nach einem Update).
cd /d "%~dp0"
echo Installiere benoetigte Pakete ...
py -m pip install -r requirements.txt
echo.
echo Fertig. Du kannst dieses Fenster schliessen.
pause
