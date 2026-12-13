@echo off
REM Richtet den Morgen-Agenten ein: Windows startet den Morgenbericht jeden Tag automatisch.
cd /d "%~dp0"
echo.
echo Um wie viel Uhr soll der Morgenbericht jeden Tag erstellt werden?
set ZEIT=07:30
set /p ZEIT=Uhrzeit eingeben (z.B. 07:30) oder einfach Enter fuer 07:30: 
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ordner = '%~dp0'; $a = New-ScheduledTaskAction -Execute ($ordner + 'morgenbericht_automatisch.bat') -WorkingDirectory $ordner; $t = New-ScheduledTaskTrigger -Daily -At '%ZEIT%'; $s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries; Register-ScheduledTask -TaskName 'Boerse Morgenbericht' -Action $a -Trigger $t -Settings $s -Description 'Taeglicher Brent-Morgenbericht (Lernprojekt Boerse)' -Force | Out-Null"
if errorlevel 1 (
  echo FEHLER: Der Morgen-Agent konnte nicht eingerichtet werden.
) else (
  echo Fertig! Der Morgenbericht wird ab jetzt jeden Tag um %ZEIT% Uhr erstellt und im Browser geoeffnet.
  echo War der Computer um diese Zeit aus, passiert es, sobald er wieder an ist.
  echo Den neuesten Bericht findest du immer hier: ausgabe\morgenbericht_aktuell.html
)
echo.
pause
