"""Tests für den Morgen-Agenten (künstliche Daten, kein Internet nötig)."""

from datetime import datetime, timezone
from email.utils import format_datetime

import pandas as pd

from boerse import analyse, ausblick, morgen, nachrichten
from test_analyse import kuenstliche_preise


def test_rss_lesen_und_bewerten():
    jetzt = format_datetime(datetime.now(timezone.utc))
    rss = f"""<?xml version="1.0"?><rss><channel>
      <item><title>OPEC+ agrees to cut output</title><pubDate>{jetzt}</pubDate><link>https://example.org/1</link></item>
      <item><title>Ölpreis fällt nach Waffenruhe</title><pubDate>{jetzt}</pubDate><link>https://example.org/2</link></item>
      <item><title>Kaputter Eintrag ohne Datum</title></item>
    </channel></rss>""".encode()
    eintraege = nachrichten.lese_rss(rss, "Test")
    assert len(eintraege) == 2
    assert nachrichten.tendenz(eintraege[0]["Schlagzeile"]) == 1
    assert nachrichten.tendenz(eintraege[1]["Schlagzeile"]) == -1


def test_stimmung():
    df = pd.DataFrame({"Thema": ["OPEC"] * 4, "Tendenz": [1, 1, 1, -1]})
    s = nachrichten.nachrichten_stimmung(df)
    assert s["text"] == "eher preistreibend" and s["wert"] == 0.5


def test_entwicklungsfenster():
    p = kuenstliche_preise(1500)
    df = analyse.tabelle(p)
    sz = ausblick.szenarien(p, tage=21, anzahl=500)
    neutral = {"preistreibend": 0, "preisdrueckend": 0, "wert": 0.0}
    f = morgen.entwicklungsfenster(df, sz, neutral, 5, "Test")
    assert 0.05 <= f["p_hoch"] <= 0.95 and abs(f["p_hoch"] + f["p_runter"] - 1) < 1e-9
    assert f["statistik"]["anzahl"] > 50
    positiv = {"preistreibend": 10, "preisdrueckend": 0, "wert": 1.0}
    g = morgen.entwicklungsfenster(df, sz, positiv, 5, "Test")
    assert abs((g["p_hoch"] - f["p_hoch"]) - morgen.MAX_NACHRICHTEN_EINFLUSS) < 1e-9
