# Boerse: Brent-Ölpreis-Analyse

> **Wichtig:** Das ist ein Lernprojekt. Es ist **keine Anlageberatung** und gibt keine Kauf- oder Verkaufsempfehlungen.

Dieses Programm lädt die Ölpreise für **Brent** (die wichtigste Ölsorte für Europa) und erstellt einen Bericht mit:

1. **Vergangenheit:** Preisverlauf der letzten Jahre mit 50- und 200-Tage-Durchschnitt und eine Jahresübersicht
2. **Tägliche Veränderungen:** um wie viel Prozent sich der Preis jeden Tag verändert hat, und wie stark er schwankt (Volatilität)
3. **Politik:** eine Liste wichtiger Ereignisse (OPEC-Beschlüsse, Kriege, Sanktionen ...) und wie der Ölpreis darauf reagiert hat
4. **Ausreißer:** die Tage mit den größten Preissprüngen und welches Ereignis kurz davor stattfand
5. **Zukunft:** ein *vorsichtiger* Ausblick: eine Simulation, wie weit sich der Preis in 1 bis 3 Monaten bewegen *könnte*. Das ist **keine Vorhersage**, sondern zeigt nur, wie groß die Unsicherheit ist.

Warum heißt das Repo „Boerse“ und nicht „Börse“? Umlaute wie ö machen in Repo-Namen und Internetadressen Probleme, deshalb „oe“.

---

## So startest du das Programm (Schritt für Schritt)

### 1. Python installieren (nur einmal)
Lade Python von [python.org/downloads](https://www.python.org/downloads/) herunter (Version 3.10 oder neuer).
Unter **Windows** beim Installieren unbedingt **„Add Python to PATH“** anhaken.

### 2. Projekt herunterladen
Auf der GitHub-Seite dieses Projekts auf den grünen Knopf **Code** klicken und **Download ZIP** wählen. Die ZIP-Datei entpacken.
(Wer Git kennt: `git clone https://github.com/FJJW007/Boerse.git`)

### 3. Ein Terminal im Projektordner öffnen
- **Windows:** den Ordner im Explorer öffnen, oben in die Adresszeile `cmd` tippen und Enter drücken.
- **Mac:** Rechtsklick auf den Ordner → *Dienste* → *Neues Terminal beim Ordner*.

### 4. Benötigte Pakete installieren (nur einmal)
```
pip install -r requirements.txt
```
(Auf dem Mac heißt der Befehl manchmal `pip3`.)

### 5. Analyse starten
```
python main.py
```
(Auf dem Mac ggf. `python3 main.py`.)

Danach liegt alles im Ordner **`ausgabe/`**:

| Datei | Inhalt |
|---|---|
| `bericht.md` | der ganze Bericht zum Lesen (z. B. in VS Code mit der Vorschau öffnen) |
| `preis_und_ereignisse.png` | Preisverlauf mit markierten Ereignissen |
| `taegliche_veraenderung.png` | tägliche Veränderungen und Schwankung |
| `ausblick.png` | die simulierte Spanne für die nächsten Monate |
| `daten_mit_kennzahlen.csv` | alle Zahlen, lässt sich mit Excel öffnen |

### Weitere Möglichkeiten
```
python main.py --jahre 20      # 20 Jahre statt 10
python main.py --markt wti     # amerikanisches WTI-Öl statt Brent
```

---

## Woher kommen die Daten?

- **Yahoo Finance** (Brent-Future, Kürzel `BZ=F`), kostenlos über das Paket `yfinance`
- Falls das nicht klappt, automatisch **FRED** (Datenbank der US-Notenbank St. Louis, Kürzel `DCOILBRENTEU`)
- Ohne Internet wird die zuletzt geladene Kopie aus `daten/cache/` verwendet

Die **politischen Ereignisse** stehen in [`daten/ereignisse.csv`](daten/ereignisse.csv). Die Liste ist von Hand zusammengestellt (Stand Mitte 2025). Du kannst einfach neue Zeilen hinzufügen, z. B.:
```
2026-03-01,OPEC,OPEC+ beschließt ...
```

## Wichtige Begriffe einfach erklärt

- **Gleitender Durchschnitt (SMA50 / SMA200):** der Durchschnittspreis der letzten 50 bzw. 200 Handelstage. Liegt der Preis darüber, spricht man oft von einem Aufwärtstrend.
- **Volatilität:** wie stark der Preis schwankt. 30 % heißt grob: Innerhalb eines Jahres sind Bewegungen von ±30 % nichts Ungewöhnliches.
- **RSI:** eine Zahl von 0 bis 100. Über 70 ist der Preis zuletzt sehr stark gestiegen, unter 30 sehr stark gefallen.
- **Simulation:** Der Computer spielt 5.000 mögliche Zukunfts-Verläufe durch, die so stark schwanken wie im letzten Jahr. Er weiß aber nichts über kommende Kriege oder OPEC-Beschlüsse.

## Aufbau des Projekts

```
main.py              Startpunkt
boerse/
  __init__.py        Liste der Märkte (hier können später weitere dazukommen)
  daten.py           Kurse laden (Yahoo, FRED, Kopie)
  analyse.py         Kennzahlen: Veränderungen, Trend, Volatilität, Ausreißer
  ereignisse.py      Ereignisse mit Preisbewegungen verknüpfen
  ausblick.py        Simulation der möglichen Spanne
  bericht.py         Diagramme und Bericht erstellen
daten/ereignisse.csv politische Ereignisse
tests/               automatische Tests (starten mit: python -m pytest)
```

## Wie geht es weiter?

Das Projekt ist so gebaut, dass es wachsen kann. Ideen für die nächsten Schritte:
- weitere Märkte in `boerse/__init__.py` eintragen (z. B. Gold, Erdgas, DAX)
- **automatische „Agenten“**, die täglich alle Märkte prüfen und melden, wenn etwas Ungewöhnliches passiert (z. B. ein Ausreißer-Tag)
- aktuelle Nachrichten automatisch einlesen statt einer festen Ereignisliste
