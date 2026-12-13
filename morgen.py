"""Morgen-Agent: jeden Morgen einen kurzen Bericht erstellen und im Browser öffnen.

Starten:  py morgen.py          (Windows)
          python3 morgen.py     (Mac/Linux)

Optionen:
    --kein-browser   Bericht nur speichern, nicht automatisch öffnen
    --protokoll      alle Meldungen in ausgabe/morgen/protokoll.txt schreiben
                     (so startet ihn der Morgen-Agent)
    --markt wti      anderer Markt (siehe boerse/__init__.py)
"""

import argparse
import shutil
import sys
import traceback
import webbrowser
from datetime import datetime
from pathlib import Path

from boerse import MAERKTE
from boerse import analyse, ausblick, bericht, daten, morgen, nachrichten

ORDNER = Path(__file__).resolve().parent / "ausgabe" / "morgen"


def main() -> int:
    parser = argparse.ArgumentParser(description="Morgenbericht (Lernprojekt, keine Anlageberatung)")
    parser.add_argument("--markt", choices=sorted(MAERKTE), default="brent")
    parser.add_argument("--kein-browser", action="store_true", help="Bericht nicht automatisch öffnen")
    parser.add_argument("--protokoll", action="store_true", help="Meldungen in ausgabe/morgen/protokoll.txt schreiben")
    args = parser.parse_args()
    markt = MAERKTE[args.markt]
    ORDNER.mkdir(parents=True, exist_ok=True)
    if args.protokoll:
        protokoll = open(ORDNER / "protokoll.txt", "a", encoding="utf-8")  # noqa: SIM115 - bleibt bis Programmende offen
        sys.stdout = sys.stderr = protokoll
        print("\n=====")

    print(f"Morgenbericht {markt['name']}, {datetime.now():%d.%m.%Y %H:%M}")
    print("1/4 Lade Preise ...")
    try:
        preise, quelle = daten.lade_preise(markt["ticker"], markt["fred_id"], jahre=15)
    except RuntimeError as e:
        print(f"FEHLER: {e}")
        return 1
    df = analyse.tabelle(preise)
    k = analyse.kennzahlen(df)
    woche = morgen.wochenrueckblick(df)

    print("2/4 Hole Nachrichten der letzten 24 Stunden ...")
    news, fehler = nachrichten.hole_nachrichten(24)
    stimmung = nachrichten.nachrichten_stimmung(news)
    print(f"    {len(news)} Schlagzeilen, Stimmung: {stimmung['text']}")
    if not news.empty:
        news.to_csv(ORDNER / f"nachrichten_{datetime.now():%Y-%m-%d}.csv", index=False, encoding="utf-8-sig")

    print("3/4 Berechne Entwicklungsfenster ...")
    sz = ausblick.szenarien(preise, tage=21)
    fenster = [morgen.entwicklungsfenster(df, sz, stimmung, 5, "Nächste Woche (5 Handelstage)"),
               morgen.entwicklungsfenster(df, sz, stimmung, 21, "Nächster Monat (21 Handelstage)")]
    bild = ORDNER / "fenster.png"
    bericht.diagramm_ausblick(df, sz, bild, tage_zurueck=63,
                              titel="Letzte 3 Monate und SIMULIERTE Spanne für den nächsten Monat")

    print("4/4 Schreibe Bericht ...")
    datei = morgen.schreibe_morgenbericht(ORDNER, markt, quelle, df, k, woche, news, fehler, stimmung, fenster, bild)
    aktuell = ORDNER.parent / "morgenbericht_aktuell.html"
    shutil.copyfile(datei, aktuell)

    for f in fenster:
        print(f"    {f['name']}: {round(f['p_hoch'] * 100)} % hoch / {round(f['p_runter'] * 100)} % runter -> {f['richtung']}")
    print(f"\nFertig: {aktuell}")
    if not args.kein_browser:
        webbrowser.open(aktuell.resolve().as_uri())
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # noqa: BLE001 - Fehler in eine Datei schreiben, damit man sie später findet
        ORDNER.mkdir(parents=True, exist_ok=True)
        (ORDNER / "fehler.txt").write_text(traceback.format_exc(), encoding="utf-8")
        traceback.print_exc()
        sys.exit(1)
