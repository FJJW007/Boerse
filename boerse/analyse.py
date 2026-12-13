"""Kennzahlen aus einer Preisreihe berechnen."""

from __future__ import annotations

import numpy as np
import pandas as pd

HANDELSTAGE_PRO_JAHR = 252


def tabelle(preise: pd.Series) -> pd.DataFrame:
    """Baut eine Tabelle mit Preis, täglicher Veränderung, Durchschnitten und Volatilität."""
    df = pd.DataFrame({"Preis": preise})
    df["Veraenderung_USD"] = df["Preis"].diff()
    df["Veraenderung_Prozent"] = df["Preis"].pct_change() * 100
    df["SMA50"] = df["Preis"].rolling(50).mean()    # Durchschnitt der letzten 50 Handelstage
    df["SMA200"] = df["Preis"].rolling(200).mean()  # Durchschnitt der letzten 200 Handelstage
    log_rendite = np.log(df["Preis"]).diff()
    # Volatilität = wie stark der Preis schwankt, hochgerechnet auf ein Jahr, in Prozent
    df["Volatilitaet_20T"] = log_rendite.rolling(20).std() * np.sqrt(HANDELSTAGE_PRO_JAHR) * 100
    df["Hoch_bisher"] = df["Preis"].cummax()
    df["Abstand_vom_Hoch_Prozent"] = (df["Preis"] / df["Hoch_bisher"] - 1) * 100
    return df


def rsi(preise: pd.Series, tage: int = 14) -> pd.Series:
    """Relative-Stärke-Index (0-100). Über 70 gilt als 'überkauft', unter 30 als 'überverkauft'."""
    diff = preise.diff()
    gewinn = diff.clip(lower=0).ewm(alpha=1 / tage, adjust=False).mean()
    verlust = (-diff.clip(upper=0)).ewm(alpha=1 / tage, adjust=False).mean()
    rs = gewinn / verlust.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def trend(df: pd.DataFrame) -> str:
    """Einfache Trendbeschreibung anhand der gleitenden Durchschnitte."""
    letzte = df.dropna(subset=["SMA50", "SMA200"])
    if letzte.empty:
        return "zu wenig Daten für eine Trendaussage"
    z = letzte.iloc[-1]
    if z["Preis"] > z["SMA50"] > z["SMA200"]:
        return "Aufwärtstrend (Preis über 50-Tage- und 200-Tage-Durchschnitt)"
    if z["Preis"] < z["SMA50"] < z["SMA200"]:
        return "Abwärtstrend (Preis unter 50-Tage- und 200-Tage-Durchschnitt)"
    return "Seitwärts / uneinheitlich (die Durchschnitte geben kein klares Signal)"


def grosse_bewegungen(df: pd.DataFrame, schwelle_sigma: float = 3.0, min_prozent: float = 4.0) -> pd.DataFrame:
    """Tage mit ungewöhnlich großer Veränderung.

    Ein Tag zählt als 'groß', wenn die Veränderung mindestens ``min_prozent`` beträgt
    UND mindestens ``schwelle_sigma`` mal so groß ist wie eine typische Tagesschwankung
    der vorherigen 60 Tage.
    """
    r = df["Veraenderung_Prozent"]
    typisch = r.rolling(60).std().shift(1)
    maske = (r.abs() >= min_prozent) & (r.abs() >= schwelle_sigma * typisch)
    ergebnis = df.loc[maske, ["Preis", "Veraenderung_Prozent"]].copy()
    ergebnis["Sigma"] = (r[maske] / typisch[maske]).round(1)
    return ergebnis


def jahresuebersicht(df: pd.DataFrame) -> pd.DataFrame:
    """Pro Jahr: Start, Ende, Hoch, Tief, Veränderung und Schwankung."""
    g = df.groupby(df.index.year)
    tab = pd.DataFrame({
        "Start": g["Preis"].first(),
        "Ende": g["Preis"].last(),
        "Hoch": g["Preis"].max(),
        "Tief": g["Preis"].min(),
    })
    tab["Veraenderung_Prozent"] = (tab["Ende"] / tab["Start"] - 1) * 100
    tab["Volatilitaet_Prozent"] = g["Veraenderung_Prozent"].std() * np.sqrt(HANDELSTAGE_PRO_JAHR)
    tab.index.name = "Jahr"
    return tab.round(1)


def kennzahlen(df: pd.DataFrame) -> dict:
    """Die wichtigsten aktuellen Zahlen für den Bericht."""
    z = df.iloc[-1]

    def veraenderung(tage: int) -> float | None:
        if len(df) <= tage:
            return None
        return float((z["Preis"] / df["Preis"].iloc[-1 - tage] - 1) * 100)

    return {
        "datum": df.index[-1].date().isoformat(),
        "preis": float(z["Preis"]),
        "tag_prozent": float(z["Veraenderung_Prozent"]),
        "woche_prozent": veraenderung(5),
        "monat_prozent": veraenderung(21),
        "jahr_prozent": veraenderung(252),
        "volatilitaet": float(z["Volatilitaet_20T"]),
        "volatilitaet_schnitt": float(df["Volatilitaet_20T"].mean()),
        "rsi": float(rsi(df["Preis"]).iloc[-1]),
        "trend": trend(df),
        "hoch": float(df["Preis"].max()),
        "hoch_datum": df["Preis"].idxmax().date().isoformat(),
        "tief": float(df["Preis"].min()),
        "tief_datum": df["Preis"].idxmin().date().isoformat(),
    }
