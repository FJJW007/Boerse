"""Der Morgen-Agent: Wochenrückblick, Nachrichten der letzten 24 Stunden
und ein "Entwicklungsfenster" mit einer Wahrscheinlichkeit für steigend/fallend.

So wird die Wahrscheinlichkeit berechnet (einfach erklärt):
1. STATISTIK: Wir schauen in die Vergangenheit (bis zu 15 Jahre) und suchen alle
   Tage, an denen die Lage ähnlich war wie heute (Preis über oder unter dem
   50-Tage-Durchschnitt UND die letzte Woche gestiegen oder gefallen).
   Dann zählen wir: Wie oft war der Preis danach höher?
2. NACHRICHTEN: Überwiegen in den Schlagzeilen der letzten 24 Stunden eher
   preistreibende oder preisdrückende Meldungen? Das verschiebt die Zahl um
   höchstens 5 Prozentpunkte.

ACHTUNG: Das ist eine statistische Schätzung, KEINE Vorhersage und KEINE
Anlageberatung. Auch 60 % heißt: In 4 von 10 ähnlichen Fällen kam es anders.
"""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd

MAX_NACHRICHTEN_EINFLUSS = 0.05  # höchstens ±5 Prozentpunkte


def wochenrueckblick(df: pd.DataFrame) -> dict:
    woche = df.iloc[-5:]
    vorher = df["Preis"].iloc[-6] if len(df) > 5 else woche["Preis"].iloc[0]
    return {
        "tage": woche[["Preis", "Veraenderung_Prozent"]].copy(),
        "veraenderung": (woche["Preis"].iloc[-1] / vorher - 1) * 100,
        "hoch": woche["Preis"].max(),
        "tief": woche["Preis"].min(),
        "groesster_tag": woche["Veraenderung_Prozent"].abs().idxmax(),
        "volatilitaet": df["Volatilitaet_20T"].iloc[-1],
        "volatilitaet_schnitt": df["Volatilitaet_20T"].mean(),
    }


def _zustand(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "ueber_sma50": df["Preis"] > df["SMA50"],
        "woche_hoch": df["Preis"].pct_change(5) > 0,
    }, index=df.index)


def statistische_wahrscheinlichkeit(df: pd.DataFrame, tage: int) -> dict:
    """Wie oft lag der Preis ``tage`` Handelstage später höher, in ähnlicher Lage wie heute?"""
    z = _zustand(df)
    zukunft = df["Preis"].shift(-tage) / df["Preis"] - 1
    gueltig = df["SMA50"].notna() & zukunft.notna()
    heute = z.iloc[-1]
    gleich = gueltig & (z["ueber_sma50"] == heute["ueber_sma50"]) & (z["woche_hoch"] == heute["woche_hoch"])
    alle = zukunft[gueltig]
    aehnlich = zukunft[gleich]
    return {
        "tage": tage,
        "p_hoch": float((aehnlich > 0).mean()) if len(aehnlich) else 0.5,
        "p_hoch_alle": float((alle > 0).mean()) if len(alle) else 0.5,
        "anzahl": int(len(aehnlich)),
        "beschreibung": ("Preis " + ("über" if heute["ueber_sma50"] else "unter") + " dem 50-Tage-Durchschnitt, "
                         "letzte Woche " + ("gestiegen" if heute["woche_hoch"] else "gefallen")),
        "typische_bewegung": float(aehnlich.abs().median() * 100) if len(aehnlich) else float("nan"),
    }


def entwicklungsfenster(df: pd.DataFrame, sz: pd.DataFrame, stimmung: dict, tage: int, name: str) -> dict:
    stat = statistische_wahrscheinlichkeit(df, tage)
    nachrichten_anteil = MAX_NACHRICHTEN_EINFLUSS * stimmung["wert"] if stimmung["preistreibend"] + stimmung["preisdrueckend"] >= 3 else 0.0
    p = float(np.clip(stat["p_hoch"] + nachrichten_anteil, 0.05, 0.95))
    zeile = sz.iloc[min(tage, len(sz)) - 1]
    if p >= 0.55:
        richtung = "leicht eher nach OBEN" if p < 0.6 else "eher nach OBEN"
    elif p <= 0.45:
        richtung = "leicht eher nach UNTEN" if p > 0.4 else "eher nach UNTEN"
    else:
        richtung = "offen (etwa 50 : 50)"
    return {
        "name": name, "tage": tage, "bis": sz.index[min(tage, len(sz)) - 1].date().isoformat(),
        "p_hoch": p, "p_runter": 1 - p, "richtung": richtung, "statistik": stat,
        "nachrichten_anteil": nachrichten_anteil,
        "spanne_50": (float(zeile["P25"]), float(zeile["P75"])),
        "spanne_90": (float(zeile["P5"]), float(zeile["P95"])),
    }


def schreibe_morgenbericht(ordner, markt, quelle, df, k, woche, nachrichten, fehler, stimmung, fenster, bild_pfad):
    from . import webseite as w

    jetzt = datetime.now()
    T = [f"<h1>Morgenbericht {w.esc(markt['name'])}</h1>",
         f'<p class="unter">Erstellt am {jetzt:%d.%m.%Y um %H:%M} Uhr · letzter Kurs vom {k["datum"]} · Quelle: {w.esc(quelle)}</p>',
         '<div class="hinweis"><b>Hinweis:</b> Statistische Schätzung zum Lernen. '
         'Keine Vorhersage, keine Anlageberatung.</div>']

    # --- Entwicklungsfenster zuerst: das Wichtigste oben ---
    T.append("<h2>Entwicklungsfenster</h2>")
    for f in fenster:
        hoch, runter = round(f["p_hoch"] * 100), round(f["p_runter"] * 100)
        lo50, hi50 = f["spanne_50"]
        lo90, hi90 = f["spanne_90"]
        st = f["statistik"]
        T.append(f'<div class="fenster"><b>{w.esc(f["name"])}</b> (bis ca. {f["bis"]}): Tendenz <b>{w.esc(f["richtung"])}</b>'
                 f'<div class="balken"><div style="flex:{hoch};background:var(--gruen)">▲ {hoch} %</div>'
                 f'<div style="flex:{runter};background:var(--rot)">▼ {runter} %</div></div>'
                 f'<div class="klein">Wahrscheinliche Spanne: {w.zahl(lo50, 0)} bis {w.zahl(hi50, 0)} $ (in 5 von 10 Fällen), '
                 f'{w.zahl(lo90, 0)} bis {w.zahl(hi90, 0)} $ (in 9 von 10 Fällen). Heute: {w.zahl(k["preis"], 2)} $.</div>'
                 f'<details><summary>Wie kommt die Zahl zustande?</summary><ul>'
                 f'<li>Heutige Lage: {w.esc(st["beschreibung"])}.</li>'
                 f'<li>In {st["anzahl"]} ähnlichen Fällen der Vergangenheit lag der Preis {f["tage"]} Handelstage später '
                 f'in {round(st["p_hoch"] * 100)} % der Fälle höher (über alle Tage: {round(st["p_hoch_alle"] * 100)} %). '
                 f'Typische Bewegung: ±{w.zahl(st["typische_bewegung"], 1)} %.</li>'
                 f'<li>Nachrichten der letzten 24 Stunden: {w.zahl(f["nachrichten_anteil"] * 100, 1, vorzeichen=True)} Prozentpunkte '
                 f'(höchstens ±{round(MAX_NACHRICHTEN_EINFLUSS * 100)}).</li>'
                 f'<li>Spanne: Simulation mit den Schwankungen des letzten Jahres.</li></ul></details></div>')
    T.append(w.bild(bild_pfad, "Letzte 3 Monate und Entwicklungsfenster"))

    # --- Wochenrückblick ---
    T.append("<h2>Rückblick: die letzte Woche</h2><div class='kacheln'>")
    T.append(w.kachel("Preis", w.zahl(k["preis"], 2) + " $", k["datum"]))
    T.append(w.kachel("Woche", w.zahl(woche["veraenderung"], 1, True, True), "Veränderung", w.farbe(woche["veraenderung"])))
    T.append(w.kachel("Hoch / Tief der Woche", f"{w.zahl(woche['hoch'], 1)} / {w.zahl(woche['tief'], 1)}", "$"))
    T.append(w.kachel("Schwankung", w.zahl(woche["volatilitaet"], 0, True), f"Schnitt: {w.zahl(woche['volatilitaet_schnitt'], 0, True)}"))
    T.append(w.kachel("RSI", w.zahl(k["rsi"], 0), "über 70 überkauft, unter 30 überverkauft"))
    T.append("</div>")
    T.append(f"<p><b>Trend:</b> {w.esc(k['trend'])}</p>")
    tage = woche["tage"].copy()
    tage.index = [d.strftime("%a %d.%m.%Y").replace("Mon", "Mo").replace("Tue", "Di").replace("Wed", "Mi")
                  .replace("Thu", "Do").replace("Fri", "Fr").replace("Sat", "Sa").replace("Sun", "So") for d in tage.index]
    tage = tage.reset_index().rename(columns={"index": "Tag", "Veraenderung_Prozent": "Veränderung"})
    T.append(w.tabelle(tage, prozent_spalten=["Veränderung"], zahl_spalten=["Preis"]))

    # --- Nachrichten ---
    T.append("<h2>Politik und Nachrichten der letzten 24 Stunden</h2>")
    T.append(f"<p><b>Stimmung der Schlagzeilen:</b> {w.esc(stimmung['text'])} "
             f"({stimmung['preistreibend']} eher preistreibend, {stimmung['preisdrueckend']} eher preisdrückend, "
             f"{stimmung['anzahl']} Schlagzeilen insgesamt). Erkannt über Stichwörter, also nur eine grobe Faustregel.</p>")
    if not nachrichten.empty:
        n = nachrichten.copy()
        n["Zeit"] = pd.to_datetime(n["Zeit"], utc=True).dt.tz_convert("Europe/Berlin").dt.strftime("%d.%m. %H:%M")
        n["Tendenz"] = n["Tendenz"].map({1: "▲ eher preistreibend", -1: "▼ eher preisdrückend", 0: "–"})
        n = n[["Schlagzeile", "Zeit", "Thema", "Tendenz", "Quelle", "Link"]].head(40)
        T.append(w.tabelle(n, link_spalte="Link"))
    else:
        T.append("<p><i>Keine Schlagzeilen gefunden.</i></p>")
    if fehler:
        T.append("<p class='klein'>Nicht erreichbar: " + w.esc("; ".join(fehler)) + "</p>")

    datei = ordner / f"morgenbericht_{jetzt:%Y-%m-%d}.html"
    inhalt = w.seite(f"Morgenbericht {markt['name']} {jetzt:%d.%m.%Y}", "\n".join(T))
    datei.write_text(inhalt, encoding="utf-8")
    return datei
