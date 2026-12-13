"""Startpunkt: Ölpreis-Analyse ausführen.

Beispiele:
    python main.py                 # Brent, letzte 10 Jahre
    python main.py --jahre 20      # Brent, letzte 20 Jahre
    python main.py --markt wti     # WTI statt Brent
"""

import argparse
import sys
import webbrowser
from pathlib import Path

from boerse import MAERKTE
from boerse import analyse, ausblick, bericht, daten, ereignisse


def main() -> int:
    parser = argparse.ArgumentParser(description="Ölpreis-Analyse (Lernprojekt, keine Anlageberatung)")
    parser.add_argument("--markt", choices=sorted(MAERKTE), default="brent", help="Welcher Markt (Standard: brent)")
    parser.add_argument("--jahre", type=int, default=10, help="Wie viele Jahre zurück (Standard: 10)")
    parser.add_argument("--kein-browser", action="store_true", help="Bericht nicht automatisch öffnen")
    parser.add_argument("--ausgabe", default="ausgabe", help="Ordner für Bericht und Bilder (Standard: ausgabe)")
    args = parser.parse_args()

    markt = MAERKTE[args.markt]
    ordner = Path(args.ausgabe)
    ordner.mkdir(parents=True, exist_ok=True)

    print(f"Lade Preise für {markt['name']} ...")
    try:
        preise, quelle = daten.lade_preise(markt["ticker"], markt["fred_id"], args.jahre)
    except RuntimeError as e:
        print(f"FEHLER: {e}\nBitte Internetverbindung prüfen und erneut versuchen.")
        return 1
    print(f"  {len(preise)} Handelstage von {preise.index[0].date()} bis {preise.index[-1].date()} (Quelle: {quelle})")

    print("Berechne Kennzahlen ...")
    df = analyse.tabelle(preise)
    k = analyse.kennzahlen(df)
    jahre_tab = analyse.jahresuebersicht(df)
    ev = ereignisse.lade_ereignisse()
    reaktionen = ereignisse.reaktion_auf_ereignisse(df, ev)
    bewegungen = ereignisse.erklaere_bewegungen(analyse.grosse_bewegungen(df), ev)

    print("Simuliere Ausblick ...")
    sz = ausblick.szenarien(preise)
    ausblick_text = ausblick.zusammenfassung(sz, k["preis"])

    print("Erstelle Diagramme und Bericht ...")
    im_bild = bericht.diagramm_preis(df, ev, ordner / "preis_und_ereignisse.png",
                                     f"{markt['name']}: Preis und Durchschnitte")
    bericht.diagramm_veraenderung(df, ordner / "taegliche_veraenderung.png")
    bericht.diagramm_ausblick(df, sz, ordner / "ausblick.png")
    df.round(2).to_csv(ordner / "daten_mit_kennzahlen.csv")
    datei = bericht.schreibe_bericht(ordner, markt, quelle, k, jahre_tab, bewegungen, reaktionen, im_bild, ausblick_text)

    print()
    print(f"  Letzter Preis ({k['datum']}): {k['preis']:.2f} USD  |  Tag: {k['tag_prozent']:+.1f} %")
    print(f"  Trend: {k['trend']}")
    print(f"\nFertig! Der Bericht: {datei.resolve()}")
    if not args.kein_browser:
        webbrowser.open(datei.resolve().as_uri())
    print("Hinweis: Lernprojekt, keine Anlageberatung.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
