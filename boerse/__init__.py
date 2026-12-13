"""Boerse: kleine Werkzeuge zur Analyse von Marktpreisen (Start: Brent-Rohöl).

Wichtig: Dies ist ein Lernprojekt und KEINE Anlageberatung.
"""

# Alle Märkte, die das Programm kennt. Später können hier weitere Märkte
# ergänzt werden (z. B. für automatische "Screening-Agenten").
MAERKTE = {
    "brent": {"ticker": "BZ=F", "fred_id": "DCOILBRENTEU", "name": "Brent-Rohöl", "einheit": "USD/Barrel"},
    "wti": {"ticker": "CL=F", "fred_id": "DCOILWTICO", "name": "WTI-Rohöl", "einheit": "USD/Barrel"},
}
