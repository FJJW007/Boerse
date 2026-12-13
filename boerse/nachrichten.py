"""Aktuelle Nachrichten zum Ölmarkt aus kostenlosen RSS-Feeds holen.

RSS ist ein einfaches Format, in dem Nachrichtenseiten ihre Schlagzeilen
anbieten. Wir brauchen dafür keinen Zugang und keinen Schlüssel.

Jede Schlagzeile bekommt:
- ein THEMA (z. B. OPEC, Naher Osten, Russland/Ukraine) und
- eine grobe TENDENZ: "eher preistreibend", "eher preisdrückend" oder "neutral".

ACHTUNG: Die Tendenz wird nur über Stichwörter erkannt. Das ist eine grobe
Faustregel und kann sich irren (z. B. bei Ironie oder Verneinung).
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote_plus

import pandas as pd


def _google_news(suche: str, sprache: str) -> str:
    if sprache == "de":
        return f"https://news.google.com/rss/search?q={quote_plus(suche)}&hl=de&gl=DE&ceid=DE:de"
    return f"https://news.google.com/rss/search?q={quote_plus(suche)}&hl=en-US&gl=US&ceid=US:en"


# Hier kannst du weitere RSS-Feeds ergänzen.
FEEDS = {
    "Google News (deutsch)": _google_news("Ölpreis OR Brent OR OPEC OR Rohöl when:1d", "de"),
    "Google News (englisch)": _google_news("oil price OR Brent crude OR OPEC when:1d", "en"),
    "OilPrice.com": "https://oilprice.com/rss/main",
}

THEMEN = {
    "OPEC": ["opec", "förderquote", "fördermenge", "production cut", "output cut", "saudi aramco"],
    "Naher Osten / Iran": ["iran", "israel", "gaza", "huthi", "houthi", "rotes meer", "red sea", "hormus",
                           "hormuz", "saudi", "irak", "iraq", "libyen", "libya", "jemen", "yemen", "nahost", "middle east"],
    "Russland / Ukraine": ["russland", "russia", "russisch", "russian", "ukraine", "kreml", "kremlin", "putin",
                           "preisdeckel", "price cap"],
    "Krieg / Konflikte": ["krieg", " war ", "waffenruhe", "waffenstillstand", "ceasefire", "angriff", "attack",
                          "militär", "military", "rakete", "missile", "drohne", "drone"],
    "Sanktionen": ["sanktion", "sanction", "embargo"],
    "USA / Zölle": ["trump", "zoll", "zölle", "tariff", "weißes haus", "white house"],
    "Konjunktur / Nachfrage": ["china", "nachfrage", "demand", "rezession", "recession", "konjunktur", "fed ",
                               "zinsen", "interest rate", "dollar", "inflation"],
    "Lager / Angebot": ["lagerbest", "inventor", "stockpile", "eia", "schiefer", "shale", "rig count", "reserve",
                        "angebot", "supply", "raffinerie", "refinery", "pipeline", "tanker"],
}

# Stichwörter, die eher auf STEIGENDE Preise hindeuten (Angebot knapper / Risiko höher)
PREISTREIBEND = [r"kürz", r"\bcut", r"angriff", r"\battack", r"\bstrike", r"drohne", r"\bdrone", r"sanktion",
                 r"sanction", r"embargo", r"ausfall", r"outage", r"disrupt", r"eskal", r"escalat", r"blockade",
                 r"spannung", r"tension", r"steig", r"\brise", r"\brises", r"\bjump", r"\bsurge", r"\brall",
                 r"klettert", r"\bsoar", r"\bgain", r"\bdraw\b", r"knapp", r"shortage", r"verteuer"]
# Stichwörter, die eher auf FALLENDE Preise hindeuten (mehr Angebot / weniger Nachfrage / Entspannung)
PREISDRUECKEND = [r"förderung erhöh", r"erhöht.{0,20}förder", r"boost.{0,15}output", r"raise.{0,15}output",
                  r"increase.{0,15}(output|production)", r"waffenruhe", r"waffenstillstand", r"ceasefire",
                  r"frieden", r"\bpeace", r"überangebot", r"surplus", r"\bglut", r"rezession", r"recession",
                  r"\bfäll", r"\bfall", r"sinkt", r"\bsink", r"\bdrop", r"\bslump", r"\bplunge", r"\btumble",
                  r"\bslide", r"\bloss", r"verbillig", r"schwache nachfrage", r"weak demand", r"\bbuild\b"]


def _thema(text: str) -> str:
    t = text.lower()
    gefunden = [name for name, woerter in THEMEN.items() if any(w in t for w in woerter)]
    return ", ".join(gefunden) if gefunden else "Allgemein"


def tendenz(text: str) -> int:
    """+1 = eher preistreibend, -1 = eher preisdrückend, 0 = neutral/unklar."""
    t = text.lower()
    hoch = sum(bool(re.search(m, t)) for m in PREISTREIBEND)
    runter = sum(bool(re.search(m, t)) for m in PREISDRUECKEND)
    return (hoch > runter) - (runter > hoch)


def lese_feed(name: str, url: str, timeout: int = 20) -> list[dict]:
    import requests

    antwort = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0 (Boerse-Lernprojekt)"})
    antwort.raise_for_status()
    return lese_rss(antwort.content, name)


def lese_rss(inhalt: bytes, name: str) -> list[dict]:
    """Liest die Schlagzeilen aus einem RSS-Text."""
    wurzel = ET.fromstring(inhalt)
    eintraege = []
    for item in wurzel.iter("item"):
        titel = (item.findtext("title") or "").strip()
        datum = item.findtext("pubDate")
        if not titel or not datum:
            continue
        try:
            zeit = parsedate_to_datetime(datum)
        except (TypeError, ValueError):
            continue
        if zeit.tzinfo is None:
            zeit = zeit.replace(tzinfo=timezone.utc)
        quelle = item.findtext("source") or name
        eintraege.append({"Zeit": zeit, "Schlagzeile": titel, "Quelle": quelle.strip(),
                          "Link": (item.findtext("link") or "").strip()})
    return eintraege


def hole_nachrichten(stunden: int = 24, feeds: dict | None = None) -> tuple[pd.DataFrame, list[str]]:
    """Gibt (Tabelle der Schlagzeilen, Liste von Fehlermeldungen) zurück."""
    feeds = feeds or FEEDS
    grenze = datetime.now(timezone.utc) - timedelta(hours=stunden)
    alle, fehler = [], []
    for name, url in feeds.items():
        try:
            alle.extend(e for e in lese_feed(name, url) if e["Zeit"] >= grenze)
        except Exception as e:  # noqa: BLE001 - ein kaputter Feed soll den Bericht nicht verhindern
            fehler.append(f"{name}: {e}")
    spalten = ["Zeit", "Schlagzeile", "Quelle", "Link", "Thema", "Tendenz"]
    if not alle:
        return pd.DataFrame(columns=spalten), fehler
    df = pd.DataFrame(alle)
    df["Zeit"] = pd.to_datetime(df["Zeit"], utc=True)
    df["_schluessel"] = df["Schlagzeile"].str.lower().str.replace(r"\W+", " ", regex=True).str.strip().str[:70]
    df = df.drop_duplicates("_schluessel").drop(columns="_schluessel")
    # Google News hängt " - Quelle" an den Titel; für die Stichwortsuche entfernen wir das nicht, schadet nicht.
    df["Thema"] = df["Schlagzeile"].map(_thema)
    df["Tendenz"] = df["Schlagzeile"].map(tendenz)
    return df.sort_values("Zeit", ascending=False).reset_index(drop=True)[spalten], fehler


def nachrichten_stimmung(df: pd.DataFrame) -> dict:
    """Zählt die Tendenzen der Schlagzeilen (alle stammen aus Öl-Suchen)."""
    relevant = df
    hoch = int((relevant["Tendenz"] > 0).sum()) if not relevant.empty else 0
    runter = int((relevant["Tendenz"] < 0).sum()) if not relevant.empty else 0
    gesamt = hoch + runter
    wert = (hoch - runter) / gesamt if gesamt else 0.0  # zwischen -1 und +1
    if gesamt < 3:
        text = "zu wenige eindeutige Schlagzeilen für eine Aussage"
    elif wert > 0.2:
        text = "eher preistreibend"
    elif wert < -0.2:
        text = "eher preisdrückend"
    else:
        text = "gemischt"
    return {"preistreibend": hoch, "preisdrueckend": runter, "anzahl": len(df), "wert": wert, "text": text}
