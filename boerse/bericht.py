"""Diagramme und einen lesbaren Bericht (Markdown) erzeugen."""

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


def _fmt(wert, nachkomma=1, prozent=True, vorzeichen=True):
    if wert is None or pd.isna(wert):
        return "–"
    text = f"{wert:+.{nachkomma}f}" if vorzeichen else f"{wert:.{nachkomma}f}"
    text = text.replace(".", ",")
    return text + (" %" if prozent else "")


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


def diagramm_ausblick(df, sz, datei: Path):
    hist = df["Preis"].iloc[-126:]
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(hist.index, hist, color=BLAU, lw=1.5, label="Tatsächlicher Preis")
    ax.fill_between(sz.index, sz["P5"], sz["P95"], color=BLAU, alpha=0.12, lw=0, label="90 % der Simulationen")
    ax.fill_between(sz.index, sz["P25"], sz["P75"], color=BLAU, alpha=0.25, lw=0, label="50 % der Simulationen")
    ax.plot(sz.index, sz["P50"], color=BLAU, lw=1.2, ls="--", label="Mitte der Simulationen")
    ax.set_title("SIMULIERTE Spanne für die nächsten ~3 Monate (keine Vorhersage!)")
    ax.set_ylabel("USD pro Barrel")
    ax.legend(frameon=False, loc="upper left")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.text(0.01, 0.01, "Simuliert aus den Schwankungen des letzten Jahres. Politische Schocks sind nicht vorhersehbar.",
             color=TEXT_HELL, fontsize=8)
    fig.tight_layout()
    fig.savefig(datei, dpi=130)
    plt.close(fig)


def _tabelle_md(df: pd.DataFrame) -> str:
    """Einfache Markdown-Tabelle (ohne zusätzliches Paket)."""
    spalten = [str(c) for c in df.columns]
    zeilen = ["| " + " | ".join(spalten) + " |", "|" + "---|" * len(spalten)]
    for z in df.itertuples(index=False):  # itertuples behält die Datentypen (Jahr bleibt 2020, nicht 2020.0)
        zeilen.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in z) + " |")
    return "\n".join(zeilen)


def schreibe_bericht(ordner: Path, markt: dict, quelle: str, k: dict, jahre_tab: pd.DataFrame,
                     bewegungen: pd.DataFrame, reaktionen: pd.DataFrame, ereignisse_im_bild: pd.DataFrame,
                     ausblick: list[dict]) -> Path:
    L = []
    L.append(f"# {markt['name']}: Analyse vom {k['datum']}\n")
    L.append("> **Hinweis:** Lernprojekt. Keine Anlageberatung, keine Kauf- oder Verkaufsempfehlung.\n")
    L.append(f"Datenquelle: {quelle} (Ticker `{markt['ticker']}`), Einheit: {markt['einheit']}.\n")

    L.append("## 1. Auf einen Blick\n")
    L.append(f"- **Letzter Preis:** {_fmt(k['preis'], 2, False, False)} USD")
    L.append(f"- **Veränderung:** Tag {_fmt(k['tag_prozent'])} · Woche {_fmt(k['woche_prozent'])} · "
             f"Monat {_fmt(k['monat_prozent'])} · Jahr {_fmt(k['jahr_prozent'])}")
    L.append(f"- **Trend:** {k['trend']}")
    L.append(f"- **Schwankung (Volatilität):** {_fmt(k['volatilitaet'], 0, True, False)} pro Jahr "
             f"(langjähriger Schnitt: {_fmt(k['volatilitaet_schnitt'], 0, True, False)})")
    L.append(f"- **RSI (14 Tage):** {_fmt(k['rsi'], 0, False, False)} (über 70 = 'überkauft', unter 30 = 'überverkauft')")
    L.append(f"- **Höchster / tiefster Preis im Zeitraum:** {_fmt(k['hoch'], 2, False, False)} USD "
             f"({k['hoch_datum']}) / {_fmt(k['tief'], 2, False, False)} USD ({k['tief_datum']})\n")
    L.append("![Preisverlauf](preis_und_ereignisse.png)\n")

    L.append("## 2. Tägliche Veränderungen\n")
    L.append("![Tägliche Veränderung](taegliche_veraenderung.png)\n")

    L.append("## 3. Jahresübersicht\n")
    L.append(_tabelle_md(jahre_tab.reset_index()) + "\n")

    L.append("## 4. Politik und Ölpreis: Wie hat der Markt auf Ereignisse reagiert?\n")
    L.append("Vergleich: letzter Kurs vor dem Ereignis → erster Handelstag danach bzw. 5 Handelstage später.\n")
    if not reaktionen.empty:
        r = reaktionen.copy()
        nummern = {(e["Datum"].date(), e["Ereignis"]): i + 1 for i, e in ereignisse_im_bild.iterrows()}
        r.insert(0, "Nr", [nummern.get((d, t), "") for d, t in zip(r["Datum"], r["Ereignis"])])
        L.append(_tabelle_md(r) + "\n")
    else:
        L.append("_Keine Ereignisse im geladenen Zeitraum._\n")

    L.append("## 5. Die größten Ausreißer-Tage und mögliche Auslöser\n")
    L.append("Tage mit mindestens 4 % Veränderung, die mindestens 3-mal so groß war wie eine typische Tagesschwankung. "
             "Die Spalte *Mögliches Ereignis* zeigt Einträge aus der Ereignisliste in den 3 Tagen davor. "
             "Ein Zusammenhang ist ein Hinweis, kein Beweis.\n")
    if not bewegungen.empty:
        b = bewegungen.copy()
        b.index = b.index.date
        b = b.reset_index().rename(columns={"index": "Datum"})
        b["Preis"] = b["Preis"].round(2)
        b["Veraenderung_Prozent"] = b["Veraenderung_Prozent"].round(1)
        L.append(_tabelle_md(b.sort_values("Veraenderung_Prozent", key=abs, ascending=False).head(25)) + "\n")
    else:
        L.append("_Keine solchen Tage gefunden._\n")

    L.append("## 6. Vorsichtiger Ausblick (Simulation, KEINE Vorhersage)\n")
    L.append("Wir haben 5.000 mögliche Preisverläufe simuliert, die so stark schwanken wie im letzten Jahr, "
             "aber ohne Richtung. Das zeigt, **wie groß die Unsicherheit ist**, nicht wohin der Preis geht.\n")
    for a in ausblick:
        lo50, hi50 = a["spanne_50"]
        lo90, hi90 = a["spanne_90"]
        L.append(f"- **{a['zeitraum']}** (bis {a['datum']}): in der Hälfte der Simulationen zwischen "
                 f"{_fmt(lo50, 0, False, False)} und {_fmt(hi50, 0, False, False)} USD, "
                 f"in 9 von 10 Simulationen zwischen {_fmt(lo90, 0, False, False)} und {_fmt(hi90, 0, False, False)} USD.")
    L.append("\n![Ausblick](ausblick.png)\n")
    L.append("Was den Preis tatsächlich bewegen kann: OPEC+-Beschlüsse, Kriege und Konflikte in Förderregionen, "
             "Sanktionen, die Weltkonjunktur (vor allem China und USA), der US-Dollar und Lagerbestände.\n")

    datei = ordner / "bericht.md"
    datei.write_text("\n".join(L), encoding="utf-8")
    return datei
