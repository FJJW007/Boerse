"""Hilfsfunktionen, um Berichte als Webseite (HTML) zu bauen.

Die Bilder werden direkt in die HTML-Datei eingebettet. So ist der Bericht
EINE Datei, die man per Doppelklick im Browser öffnen (und z. B. per E-Mail
weitergeben) kann.
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

import pandas as pd

CSS = """
:root { --text:#191919; --hell:#666; --linie:#e6e6e6; --flaeche:#f9f9f9; --blau:#257de0;
        --gruen:#0a8a1f; --rot:#c62f30; --gelb:#fbb315; }
* { box-sizing: border-box; }
body { margin:0; background:var(--flaeche); color:var(--text);
       font: 16px/1.5 "Segoe UI", system-ui, -apple-system, sans-serif; }
main { max-width: 1100px; margin: 0 auto; padding: 24px 20px 60px; }
h1 { font-size: 28px; margin: 0 0 4px; }
h2 { font-size: 21px; margin: 36px 0 10px; padding-top: 12px; border-top: 1px solid var(--linie); }
.unter { color: var(--hell); margin: 0 0 16px; }
.hinweis { background:#fff7e0; border-left:4px solid var(--gelb); padding:10px 14px; margin:14px 0; border-radius:4px; }
.kacheln { display:grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap:12px; margin:16px 0; }
.kachel { background:#fff; border:1px solid var(--linie); border-radius:8px; padding:12px 14px; }
.kachel .label { color:var(--hell); font-size:13px; }
.kachel .wert { font-size:24px; font-weight:600; }
.kachel .klein { color:var(--hell); font-size:13px; }
.plus { color: var(--gruen); } .minus { color: var(--rot); }
img { max-width:100%; height:auto; background:#fff; border:1px solid var(--linie); border-radius:8px; }
.tabelle { overflow-x:auto; }
table { border-collapse: collapse; width:100%; background:#fff; font-size:14px; }
th, td { padding:6px 10px; border-bottom:1px solid var(--linie); text-align:left; vertical-align:top; }
th { background:#f1f1f1; font-weight:600; }
td.zahl, th.zahl { text-align:right; white-space:nowrap; font-variant-numeric: tabular-nums; }
a { color: var(--blau); }
.balken { display:flex; height:34px; border-radius:6px; overflow:hidden; margin:8px 0 4px; font-weight:600; color:#fff; }
.balken div { display:flex; align-items:center; justify-content:center; min-width:40px; }
.fenster { background:#fff; border:1px solid var(--linie); border-radius:8px; padding:14px 18px; margin:12px 0; }
.fuss { color: var(--hell); font-size: 13px; margin-top: 40px; }
"""


def esc(text) -> str:
    return html.escape("" if text is None else str(text))


def zahl(wert, nachkomma=1, prozent=False, vorzeichen=False) -> str:
    """Zahl im deutschen Format (Komma statt Punkt)."""
    if wert is None or pd.isna(wert):
        return "–"
    text = f"{wert:+,.{nachkomma}f}" if vorzeichen else f"{wert:,.{nachkomma}f}"
    text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    return text + (" %" if prozent else "")


def farbe(wert) -> str:
    if wert is None or pd.isna(wert) or wert == 0:
        return ""
    return "plus" if wert > 0 else "minus"


def bild(pfad: Path, alt: str) -> str:
    daten = base64.b64encode(Path(pfad).read_bytes()).decode("ascii")
    return f'<img src="data:image/png;base64,{daten}" alt="{esc(alt)}">'


def kachel(label: str, wert: str, klein: str = "", klasse: str = "") -> str:
    return (f'<div class="kachel"><div class="label">{esc(label)}</div>'
            f'<div class="wert {klasse}">{esc(wert)}</div><div class="klein">{esc(klein)}</div></div>')


def tabelle(df: pd.DataFrame, prozent_spalten=(), zahl_spalten=(), link_spalte=None) -> str:
    """HTML-Tabelle. Prozent-Spalten werden grün/rot eingefärbt."""
    kopf = "".join(
        f'<th class="{"zahl" if c in prozent_spalten or c in zahl_spalten else ""}">{esc(c)}</th>'
        for c in df.columns if c != link_spalte)
    zeilen = []
    for _, z in df.astype(object).iterrows():  # astype(object): Jahr bleibt 2020 statt 2020.0
        zellen = []
        for c in df.columns:
            if c == link_spalte:
                continue
            v = z[c]
            if c in prozent_spalten:
                zellen.append(f'<td class="zahl {farbe(v)}">{zahl(v, 1, True, True)}</td>')
            elif c in zahl_spalten:
                zellen.append(f'<td class="zahl">{zahl(v, 2)}</td>')
            elif link_spalte and c == df.columns[0] and isinstance(z.get(link_spalte), str) and z[link_spalte]:
                zellen.append(f'<td><a href="{esc(z[link_spalte])}" target="_blank" rel="noopener">{esc(v)}</a></td>')
            else:
                zellen.append(f"<td>{esc(v)}</td>")
        zeilen.append("<tr>" + "".join(zellen) + "</tr>")
    return f'<div class="tabelle"><table><thead><tr>{kopf}</tr></thead><tbody>{"".join(zeilen)}</tbody></table></div>'


def seite(titel: str, inhalt: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titel)}</title><style>{CSS}</style></head>
<body><main>
{inhalt}
<p class="fuss">Lernprojekt „Boerse“. Keine Anlageberatung, keine Kauf- oder Verkaufsempfehlung.</p>
</main></body></html>"""
