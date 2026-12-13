"""Morgen-Agent ein- oder ausschalten (nur Windows).

    py agent_einrichten.py            einschalten (fragt nach der Uhrzeit)
    py agent_einrichten.py --aus      ausschalten

Was passiert: In der Windows-"Aufgabenplanung" wird eine Aufgabe namens
"Boerse Morgenbericht" angelegt. Sie startet jeden Tag zur gewählten Uhrzeit
das Programm morgen.py. Du kannst sie dir jederzeit ansehen:
Startmenü -> "Aufgabenplanung" -> "Aufgabenplanungsbibliothek".
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

AUFGABE = "Boerse Morgenbericht"
ORDNER = Path(__file__).resolve().parent


def python_ohne_fenster() -> Path:
    """pythonw.exe startet Python ohne schwarzes Konsolenfenster."""
    exe = Path(sys.executable)
    pyw = exe.with_name("pythonw.exe")
    return pyw if pyw.exists() else exe


def aufgabe_xml(uhrzeit: str) -> str:
    """Beschreibung der Aufgabe im Format, das Windows erwartet."""
    befehl = escape(str(python_ohne_fenster()))
    argumente = escape(f'"{ORDNER / "morgen.py"}" --protokoll')
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Taeglicher Brent-Morgenbericht (Lernprojekt Boerse)</Description></RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{date.today().isoformat()}T{uhrzeit}:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <StartWhenAvailable>true</StartWhenAvailable>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT30M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{befehl}</Command>
      <Arguments>{argumente}</Arguments>
      <WorkingDirectory>{escape(str(ORDNER))}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""


def frage_uhrzeit() -> str:
    while True:
        eingabe = input("Um wie viel Uhr soll der Morgenbericht jeden Tag erstellt werden?\n"
                        "Uhrzeit eingeben (z. B. 07:30) oder einfach Enter für 07:30: ").strip() or "07:30"
        treffer = re.fullmatch(r"(\d{1,2})[:.](\d{2})", eingabe)
        if treffer and int(treffer[1]) < 24 and int(treffer[2]) < 60:
            return f"{int(treffer[1]):02d}:{treffer[2]}"
        print("Das habe ich nicht verstanden. Bitte so eingeben: 07:30\n")


def einschalten(uhrzeit: str) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        xml_datei = Path(tmp) / "aufgabe.xml"
        xml_datei.write_text(aufgabe_xml(uhrzeit), encoding="utf-16")
        ergebnis = subprocess.run(["schtasks", "/Create", "/TN", AUFGABE, "/XML", str(xml_datei), "/F"],
                                  capture_output=True, text=True)
    if ergebnis.returncode != 0:
        print("FEHLER: Der Morgen-Agent konnte nicht eingerichtet werden.")
        print(ergebnis.stdout, ergebnis.stderr)
        return 1
    print(f"\nFertig! Der Morgenbericht wird ab jetzt jeden Tag um {uhrzeit} Uhr erstellt und im Browser geöffnet.")
    print("War der Computer um diese Zeit aus, passiert es, sobald er wieder an ist.")
    print(f"Den neuesten Bericht findest du immer hier: {ORDNER / 'ausgabe' / 'morgenbericht_aktuell.html'}")
    return 0


def ausschalten() -> int:
    ergebnis = subprocess.run(["schtasks", "/Delete", "/TN", AUFGABE, "/F"], capture_output=True, text=True)
    print("Der Morgen-Agent ist ausgeschaltet." if ergebnis.returncode == 0 else "Es war kein Morgen-Agent eingerichtet.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Morgen-Agent ein- oder ausschalten (Windows)")
    parser.add_argument("--aus", action="store_true", help="Morgen-Agent ausschalten")
    parser.add_argument("--uhrzeit", help="z. B. 07:30 (sonst wird gefragt)")
    args = parser.parse_args()
    if sys.platform != "win32":
        print("Dieses Skript ist nur für Windows. Auf Mac/Linux kannst du morgen.py z. B. mit 'cron' planen.")
        return 1
    if args.aus:
        return ausschalten()
    return einschalten(args.uhrzeit or frage_uhrzeit())


if __name__ == "__main__":
    sys.exit(main())
