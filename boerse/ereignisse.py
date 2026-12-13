"""Politische und wirtschaftliche Ereignisse mit Preisbewegungen verknüpfen.

Die Ereignisse stehen in ``daten/ereignisse.csv``. Du kannst dort jederzeit
eigene Zeilen ergänzen (Datum, Kategorie, Ereignis).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

EREIGNIS_DATEI = Path(__file__).resolve().parent.parent / "daten" / "ereignisse.csv"


def lade_ereignisse(datei: Path = EREIGNIS_DATEI) -> pd.DataFrame:
    df = pd.read_csv(datei, comment="#")
    df["Datum"] = pd.to_datetime(df["Datum"])
    return df.sort_values("Datum").reset_index(drop=True)


def reaktion_auf_ereignisse(df: pd.DataFrame, ereignisse: pd.DataFrame, tage_danach: int = 5) -> pd.DataFrame:
    """Wie hat sich der Preis rund um jedes Ereignis verändert?

    Vergleicht den letzten Schlusskurs VOR dem Ereignis mit dem Kurs am ersten
    Handelstag ab dem Ereignis und ``tage_danach`` Handelstage später.
    """
    preise = df["Preis"]
    zeilen = []
    for _, e in ereignisse.iterrows():
        vorher = preise[preise.index < e["Datum"]]
        ab = preise[preise.index >= e["Datum"]]
        if vorher.empty or ab.empty:
            continue  # Ereignis liegt außerhalb der geladenen Daten
        basis = vorher.iloc[-1]
        tag1 = ab.iloc[0]
        spaeter = ab.iloc[min(tage_danach, len(ab) - 1)]
        zeilen.append({
            "Datum": e["Datum"].date(),
            "Kategorie": e["Kategorie"],
            "Ereignis": e["Ereignis"],
            "Preis_vorher": round(basis, 2),
            "Erster_Tag_Prozent": round((tag1 / basis - 1) * 100, 1),
            f"Nach_{tage_danach}_Tagen_Prozent": round((spaeter / basis - 1) * 100, 1),
        })
    return pd.DataFrame(zeilen)


def erklaere_bewegungen(bewegungen: pd.DataFrame, ereignisse: pd.DataFrame, fenster_tage: int = 3) -> pd.DataFrame:
    """Sucht zu jeder großen Bewegung ein Ereignis in den Tagen davor (oder am selben Tag)."""
    ergebnis = bewegungen.copy()
    passend = []
    for datum in ergebnis.index:
        treffer = ereignisse[(ereignisse["Datum"] <= datum)
                             & (ereignisse["Datum"] >= datum - pd.Timedelta(days=fenster_tage))]
        passend.append("; ".join(treffer["Ereignis"]) if not treffer.empty else "")
    ergebnis["Moegliches_Ereignis"] = passend
    return ergebnis
