"""Diagramme und einen Bericht als Webseite (HTML) erzeugen."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Diagramme als Bilder speichern, ohne Fenster zu öffnen
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

# Farben (gut unterscheidbar, auch bei Farbsehschwäche)
BLAU, ORANGE, TUERKIS = "#257de0", "#f47230", "#00b894"
TEXT, TEXT_HELL, RASTER = "#191919", "#666666", "#e6e6e6"
ROT, GRUEN = "#dc3c3d", "#0aac23"

plt.rcParams.update({
    "axes.edgecolor": RASTER, "axes.labelcolor": TEXT_HELL, "xtick.color": TEXT_HELL,
    "ytick.color": TEXT_HELL, "axes.grid": True, "grid.color": RASTER, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "font.size": 10,
    "axes.titlesize": 13, "axes.titlecolor": TEXT, "axes.titlelocation": "left",
})


def diagramm_preis(df, ereignisse, datei: Path, titel: str):
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df.index, df["Preis"], color=BLAU, lw=1.5, label="Schlusskurs")
    ax.plot(df.index, df["SMA50"], color=ORANGE, lw=1.5, label="50-Tage-Durchschnitt")
    ax.plot(df.index, df["SMA200"], color=TUERKIS, lw=1.5, label="200-Tage-Durchschnitt")
    sichtbar = ereignisse[(ereignisse["Datum"] >= df.index[0]) & (ereignisse["Datum"] <= df.index[-1])]
    for i, (_, e) in enumerate(sichtbar.iterrows()):
        ax.axvline(e["Datum"], color=TEXT_HELL, lw=0.6, ls=":", zorder=0)
        # Nummern in drei Reihen versetzt, damit sie sich nicht überdecken
        ax.annotate(str(i + 1), (e["Datum"], 1.0 + 0.035 * (i % 3)), xycoords=("data", "axes fraction"),
                    ha="center", va="bottom", fontsize=7, color=TEXT_HELL, annotation_clip=False)
    ax.set_title(titel, pad=48)
    ax.set_ylabel("USD pro Barrel")
    ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.text(0.01, 0.01, "Gepunktete Linien = Ereignisse (Nummern siehe Bericht)", color=TEXT_HELL, fontsize=8)
    fig.tight_layout()
    fig.savefig(datei, dpi=130)
    plt.close(fig)
    return sichtbar.reset_index(drop=True)


def diagramm_veraenderung(df, datei: Path):
    letzte = df.iloc[-250:]
    farben = [GRUEN if v >= 0 else ROT for v in letzte["Veraenderung_Prozent"].fillna(0)]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6.5), sharex=True)
    ax1.bar(letzte.index, letzte["Veraenderung_Prozent"], color=farben, width=1.0)
    ax1.axhline(0, color=TEXT_HELL, lw=0.8)
    ax1.set_title("Tägliche Veränderung in % (letzte ~12 Monate; grün = gestiegen, rot = gefallen)")
    ax1.set_ylabel("%")
    ax2.plot(letzte.index, letzte["Volatilitaet_20T"], color=BLAU, lw=1.5)
    ax2.axhline(df["Volatilitaet_20T"].mean(), color=TEXT_HELL, lw=1, ls="--")
    ax2.set_title("Schwankung (Volatilität, 20 Tage, aufs Jahr gerechnet); gestrichelt = langjähriger Schnitt")
    ax2.set_ylabel("% pro Jahr")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.tight_layout()
    fig.savefig(datei, dpi=130)
    plt.close(fig)


def diagramm_ausblick(df, sz, datei: Path, tage_zurueck: int = 126,
                      titel: str = "SIMULIERTE Spanne für die nächsten ~3 Monate (keine Vorhersage!)"):
    hist = df["Preis"].iloc[-tage_zurueck:]
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(hist.index, hist, color=BLAU, lw=1.5, label="Tatsächlicher Preis")
    ax.fill_between(sz.index, sz["P5"], sz["P95"], color=BLAU, alpha=0.12, lw=0, label="90 % der Simulationen")
    ax.fill_between(sz.index, sz["P25"], sz["P75"], color=BLAU, alpha=0.25, lw=0, label="50 % der Simulationen")
    ax.plot(sz.index, sz["P50"], color=BLAU, lw=1.2, ls="--", label="Mitte der Simulationen")
    ax.set_title(titel)
    ax.set_ylabel("USD pro Barrel")
    ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.text(0.01, 0.01, "Simuliert aus den Schwankungen des letzten Jahres. Politische Schocks sind nicht vorhersehbar.",
             color=TEXT_HELL, fontsize=8)
    fig.tight_layout()
    fig.savefig(datei, dpi=130)
    plt.close(fig)


def schreibe_bericht(ordner: Path, markt: dict, quelle: str, k: dict, jahre_tab: pd.DataFrame,
                     bewegungen: pd.DataFrame, reaktionen: pd.DataFrame, ereignisse_im_bild: pd.DataFrame,
                     ausblick: list[dict]) -> Path:
    """Schreibt den Bericht als Webseite ``bericht.html`` (Bilder sind eingebettet)."""
    from . import webseite as w

    T = []
    T.append(f"<h1>{w.esc(markt['name'])}: Analyse</h1>")
    T.append(f'<p class="unter">Stand: {k["datum"]} · Quelle: {w.esc(quelle)} (Ticker {w.esc(markt["ticker"])}) · '
             f'{w.esc(markt["einheit"])}</p>')
    T.append('<div class="hinweis"><b>Hinweis:</b> Lernprojekt. Keine Anlageberatung, '
             'keine Kauf- oder Verkaufsempfehlung.</div>')

    T.append("<h2>1. Auf einen Blick</h2><div class='kacheln'>")
    T.append(w.kachel("Letzter Preis", w.zahl(k["preis"], 2) + " $", k["datum"]))
    for label, schluessel in (("Heute", "tag_prozent"), ("1 Woche", "woche_prozent"),
                              ("1 Monat", "monat_prozent"), ("1 Jahr", "jahr_prozent")):
        T.append(w.kachel(label, w.zahl(k[schluessel], 1, True, True), "Veränderung", w.farbe(k[schluessel])))
    T.append(w.kachel("Schwankung", w.zahl(k["volatilitaet"], 0, True), f"Schnitt: {w.zahl(k['volatilitaet_schnitt'], 0, True)}"))
    T.append(w.kachel("RSI (14 Tage)", w.zahl(k["rsi"], 0), "über 70 überkauft, unter 30 überverkauft"))
    T.append("</div>")
    T.append(f"<p><b>Trend:</b> {w.esc(k['trend'])}<br>"
             f"<b>Höchster Preis:</b> {w.zahl(k['hoch'], 2)} $ am {k['hoch_datum']} · "
             f"<b>Tiefster Preis:</b> {w.zahl(k['tief'], 2)} $ am {k['tief_datum']}</p>")
    T.append(w.bild(ordner / "preis_und_ereignisse.png", "Preisverlauf mit Ereignissen"))

    T.append("<h2>2. Tägliche Veränderungen</h2>")
    T.append(w.bild(ordner / "taegliche_veraenderung.png", "Tägliche Veränderung und Schwankung"))

    T.append("<h2>3. Jahresübersicht</h2>")
    j = jahre_tab.reset_index().rename(columns={"Veraenderung_Prozent": "Veränderung", "Volatilitaet_Prozent": "Schwankung %"})
    T.append(w.tabelle(j, prozent_spalten=["Veränderung"], zahl_spalten=["Start", "Ende", "Hoch", "Tief", "Schwankung %"]))

    T.append("<h2>4. Politik und Ölpreis: Wie hat der Markt reagiert?</h2>")
    T.append("<p>Vergleich: letzter Kurs vor dem Ereignis → erster Handelstag danach bzw. 5 Handelstage später. "
             "Die Nummern findest du als gepunktete Linien im Diagramm oben.</p>")
    if not reaktionen.empty:
        r = reaktionen.copy()
        nummern = {(e["Datum"].date(), e["Ereignis"]): i + 1 for i, e in ereignisse_im_bild.iterrows()}
        r.insert(0, "Nr", [nummern.get((d, t), "") for d, t in zip(r["Datum"], r["Ereignis"])])
        r = r.rename(columns={"Preis_vorher": "Preis vorher", "Erster_Tag_Prozent": "Erster Tag",
                              "Nach_5_Tagen_Prozent": "Nach 5 Tagen"})
        T.append(w.tabelle(r, prozent_spalten=["Erster Tag", "Nach 5 Tagen"], zahl_spalten=["Preis vorher"]))
    else:
        T.append("<p><i>Keine Ereignisse im geladenen Zeitraum.</i></p>")

    T.append("<h2>5. Die größten Ausreißer-Tage und mögliche Auslöser</h2>")
    T.append("<p>Tage mit mindestens 4 % Veränderung, die mindestens 3-mal so groß war wie eine typische "
             "Tagesschwankung. <i>Mögliches Ereignis</i> zeigt Einträge aus der Ereignisliste in den 3 Tagen davor. "
             "Ein Zusammenhang ist ein Hinweis, kein Beweis.</p>")
    if not bewegungen.empty:
        b = bewegungen.copy()
        b.index = b.index.date
        b = b.reset_index().rename(columns={"index": "Datum", "Veraenderung_Prozent": "Veränderung",
                                            "Sigma": "x typisch", "Moegliches_Ereignis": "Mögliches Ereignis"})
        b = b.sort_values("Veränderung", key=abs, ascending=False).head(25)
        T.append(w.tabelle(b, prozent_spalten=["Veränderung"], zahl_spalten=["Preis"]))
    else:
        T.append("<p><i>Keine solchen Tage gefunden.</i></p>")

    T.append("<h2>6. Vorsichtiger Ausblick (Simulation, KEINE Vorhersage)</h2>")
    T.append("<p>5.000 mögliche Preisverläufe, die so stark schwanken wie im letzten Jahr, aber ohne Richtung. "
             "Das zeigt, <b>wie groß die Unsicherheit ist</b>, nicht wohin der Preis geht.</p><ul>")
    for a in ausblick:
        lo50, hi50 = a["spanne_50"]
        lo90, hi90 = a["spanne_90"]
        T.append(f"<li><b>{w.esc(a['zeitraum'])}</b> (bis {a['datum']}): in der Hälfte der Simulationen zwischen "
                 f"{w.zahl(lo50, 0)} und {w.zahl(hi50, 0)} $, in 9 von 10 zwischen "
                 f"{w.zahl(lo90, 0)} und {w.zahl(hi90, 0)} $.</li>")
    T.append("</ul>")
    T.append(w.bild(ordner / "ausblick.png", "Simulierte Spanne"))
    T.append("<p>Was den Preis tatsächlich bewegen kann: OPEC+-Beschlüsse, Kriege und Konflikte in Förderregionen, "
             "Sanktionen, die Weltkonjunktur (vor allem China und USA), der US-Dollar und Lagerbestände.</p>")

    datei = ordner / "bericht.html"
    datei.write_text(w.seite(f"{markt['name']}: Analyse {k['datum']}", "\n".join(T)), encoding="utf-8")
    return datei
