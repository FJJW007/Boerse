"""Kursdaten laden.

Reihenfolge der Quellen:
1. Yahoo Finance über das Paket ``yfinance`` (Brent-Future "BZ=F")
2. Falls das nicht klappt: FRED (US-Notenbank St. Louis), Tageswerte ohne API-Schlüssel
3. Falls auch das nicht klappt: die zuletzt gespeicherte Kopie in ``daten/cache/``
"""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

CACHE_ORDNER = Path(__file__).resolve().parent.parent / "daten" / "cache"


def _von_yahoo(ticker: str, jahre: int) -> pd.Series:
    import yfinance as yf

    df = yf.download(ticker, period=f"{jahre}y", interval="1d", progress=False, auto_adjust=False)
    if df is None or df.empty:
        raise RuntimeError("Yahoo Finance hat keine Daten geliefert")
    schluss = df["Close"]
    if isinstance(schluss, pd.DataFrame):  # neuere yfinance-Versionen liefern mehrere Spalten
        schluss = schluss.iloc[:, 0]
    return schluss


def _von_fred(fred_id: str, jahre: int) -> pd.Series:
    import requests

    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fred_id}"
    antwort = requests.get(url, timeout=30)
    antwort.raise_for_status()
    df = pd.read_csv(io.StringIO(antwort.text))
    df.columns = ["Datum", "Preis"]
    df["Datum"] = pd.to_datetime(df["Datum"])
    df["Preis"] = pd.to_numeric(df["Preis"], errors="coerce")  # "." = kein Handelstag
    serie = df.dropna().set_index("Datum")["Preis"]
    start = serie.index.max() - pd.DateOffset(years=jahre)
    return serie[serie.index >= start]


def _aufraeumen(serie: pd.Series) -> pd.Series:
    serie = serie.dropna().astype(float)
    serie.index = pd.to_datetime(serie.index).tz_localize(None)
    serie = serie[serie > 0]  # Brent war nie negativ; schützt vor Datenfehlern
    serie.name = "Preis"
    serie.index.name = "Datum"
    return serie.sort_index()


def lade_preise(ticker: str = "BZ=F", fred_id: str = "DCOILBRENTEU", jahre: int = 10) -> tuple[pd.Series, str]:
    """Gibt (Schlusskurse, Name der Quelle) zurück."""
    fehler = []
    for name, lader in (
        ("Yahoo Finance", lambda: _von_yahoo(ticker, jahre)),
        ("FRED", lambda: _von_fred(fred_id, jahre)),
    ):
        try:
            serie = _aufraeumen(lader())
            if len(serie) > 50:
                CACHE_ORDNER.mkdir(parents=True, exist_ok=True)
                serie.to_csv(CACHE_ORDNER / f"{ticker.replace('=', '_')}.csv")
                return serie, name
            fehler.append(f"{name}: zu wenige Daten")
        except Exception as e:  # noqa: BLE001 - wir wollen einfach die nächste Quelle probieren
            fehler.append(f"{name}: {e}")

    cache = CACHE_ORDNER / f"{ticker.replace('=', '_')}.csv"
    if cache.exists():
        serie = pd.read_csv(cache, index_col=0, parse_dates=True).iloc[:, 0]
        return _aufraeumen(serie), "gespeicherte Kopie (offline)"

    raise RuntimeError("Konnte keine Kursdaten laden:\n  " + "\n  ".join(fehler))
