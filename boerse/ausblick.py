"""Vorsichtiger Ausblick: Wie weit KÖNNTE sich der Preis bewegen?

ACHTUNG: Das ist KEINE Vorhersage und KEINE Anlageberatung!
Niemand kann Ölpreise zuverlässig vorhersagen. Wir simulieren nur viele
zufällige Pfade, die so stark schwanken wie der Preis im letzten Jahr.
Daraus ergibt sich eine Spanne, in der der Preis mit einer gewissen
Wahrscheinlichkeit landen würde, WENN die Zukunft der Vergangenheit ähnelt.
Politische Schocks (Kriege, OPEC-Beschlüsse ...) sind darin nicht vorhersehbar.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def szenarien(preise: pd.Series, tage: int = 63, anzahl: int = 5000,
              lookback: int = 252, seed: int | None = 42) -> pd.DataFrame:
    """Simuliert Preispfade für die nächsten ``tage`` Handelstage.

    Methode: Wir ziehen zufällig echte Tagesrenditen aus dem letzten Jahr
    ("Bootstrap") und setzen sie aneinander. Den Durchschnitt der Renditen
    setzen wir auf 0, damit die Simulation keine Richtung "erfindet".

    Rückgabe: Tabelle mit den Perzentilen 5 %, 25 %, 50 %, 75 %, 95 % je Tag.
    """
    renditen = np.log(preise).diff().dropna().iloc[-lookback:].to_numpy()
    renditen = renditen - renditen.mean()
    rng = np.random.default_rng(seed)
    gezogen = rng.choice(renditen, size=(anzahl, tage), replace=True)
    pfade = preise.iloc[-1] * np.exp(np.cumsum(gezogen, axis=1))

    tage_index = pd.bdate_range(preise.index[-1] + pd.Timedelta(days=1), periods=tage)
    perz = np.percentile(pfade, [5, 25, 50, 75, 95], axis=0).T
    return pd.DataFrame(perz, index=tage_index, columns=["P5", "P25", "P50", "P75", "P95"])


def zusammenfassung(sz: pd.DataFrame, preis_heute: float) -> list[dict]:
    """Spannen nach ca. 1 Monat (21 Handelstage) und ca. 3 Monaten (63 Handelstage)."""
    ergebnis = []
    for tage, name in ((21, "ca. 1 Monat"), (63, "ca. 3 Monate")):
        if len(sz) >= tage:
            z = sz.iloc[tage - 1]
            ergebnis.append({
                "zeitraum": name,
                "datum": sz.index[tage - 1].date().isoformat(),
                "mitte": z["P50"],
                "spanne_50": (z["P25"], z["P75"]),
                "spanne_90": (z["P5"], z["P95"]),
            })
    return ergebnis
