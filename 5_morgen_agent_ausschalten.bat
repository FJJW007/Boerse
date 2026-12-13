@echo off
REM Schaltet den Morgen-Agenten wieder aus.
powershell -NoProfile -ExecutionPolicy Bypass -Command "Unregister-ScheduledTask -TaskName 'Boerse Morgenbericht' -Confirm:$false"
if errorlevel 1 (echo Es war kein Morgen-Agent eingerichtet.) else (echo Der Morgen-Agent ist ausgeschaltet.)
pause
