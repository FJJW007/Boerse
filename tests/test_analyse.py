"""Tests mit KÜNSTLICHEN Daten (kein Internet nötig). Starten mit: python -m pytest"""

import numpy as np
import pandas as pd

from boerse import analyse, ausblick, ereignisse


def kuenstliche_preise(tage=600):
    rng = np.random.default_rng(0)
    index = pd.bdate_range("2022-01-03", periods=tage)
    werte = 80 * np.exp(np.cumsum(rng.normal(0, 0.02, tage)))
    werte[300] = werte[299] * 1.12  # ein eingebauter Sprung um +12 %
    werte[301:] = werte[301:] * 1.12
    return pd.Series(werte, index=index, name="Preis")


def test_tabelle_und_kennzahlen():
    df = analyse.tabelle(kuenstliche_preise())
    assert {"Veraenderung_Prozent", "SMA50", "SMA200", "Volatilitaet_20T"} <= set(df.columns)
    k = analyse.kennzahlen(df)
    assert k["preis"] > 0 and 0 <= k["rsi"] <= 100


def test_grosse_bewegung_wird_gefunden():
    p = kuenstliche_preise()
    df = analyse.tabelle(p)
    b = analyse.grosse_bewegungen(df)
    assert p.index[300] in b.index


def test_ereignis_reaktion():
    p = kuenstliche_preise()
    df = analyse.tabelle(p)
    ev = pd.DataFrame({"Datum": [p.index[300]], "Kategorie": ["Test"], "Ereignis": ["Testereignis"]})
    r = ereignisse.reaktion_auf_ereignisse(df, ev)
    assert abs(r.iloc[0]["Erster_Tag_Prozent"] - 12.0) < 0.2
    e = ereignisse.erklaere_bewegungen(analyse.grosse_bewegungen(df), ev)
    assert e.loc[p.index[300], "Moegliches_Ereignis"] == "Testereignis"


def test_ereignis_datei_ist_lesbar():
    ev = ereignisse.lade_ereignisse()
    assert len(ev) > 10 and ev["Datum"].is_monotonic_increasing


def test_ausblick_spanne_ist_geordnet():
    sz = ausblick.szenarien(kuenstliche_preise(), tage=63, anzahl=500)
    z = sz.iloc[-1]
    assert z["P5"] < z["P25"] < z["P50"] < z["P75"] < z["P95"]
