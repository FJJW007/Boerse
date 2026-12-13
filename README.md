# Boerse: Brent-Ölpreis-Analyse

> **Wichtig:** Das ist ein Lernprojekt. Es ist **keine Anlageberatung** und gibt keine Kauf- oder Verkaufsempfehlungen.

Dieses Programm lädt die Ölpreise für **Brent** (die wichtigste Ölsorte für Europa). Es gibt zwei Berichte, beide als Webseite: einen **Morgenbericht**, den ein „Morgen-Agent“ jeden Tag automatisch erstellt (siehe unten), und einen großen Bericht mit:

1. **Vergangenheit:** Preisverlauf der letzten Jahre mit 50- und 200-Tage-Durchschnitt und eine Jahresübersicht
2. **Tägliche Veränderungen:** um wie viel Prozent sich der Preis jeden Tag verändert hat, und wie stark er schwankt (Volatilität)
3. **Politik:** eine Liste wichtiger Ereignisse (OPEC-Beschlüsse, Kriege, Sanktionen ...) und wie der Ölpreis darauf reagiert hat
4. **Ausreißer:** die Tage mit den größten Preissprüngen und welches Ereignis kurz davor stattfand
5. **Zukunft:** ein *vorsichtiger* Ausblick: eine Simulation, wie weit sich der Preis in 1 bis 3 Monaten bewegen *könnte*. Das ist **keine Vorhersage**, sondern zeigt nur, wie groß die Unsicherheit ist.

Warum heißt das Repo „Boerse“ und nicht „Börse“? Umlaute wie ö machen in Repo-Namen und Internetadressen Probleme, deshalb „oe“.

---

## Ganz einfach unter Windows: Doppelklick-Dateien

Im Projektordner liegen nummerierte Dateien. Du musst sie nur **doppelt anklicken**:

| Datei | Was passiert |
|---|---|
| `1_installieren.bat` | installiert die nötigen Pakete. **Einmal** am Anfang und nach jedem Update. |
| `2_bericht_erstellen.bat` | erstellt den großen Bericht (10 Jahre) und öffnet ihn im Browser |
| `3_morgenbericht_jetzt.bat` | erstellt den Morgenbericht sofort, zum Ausprobieren |
| `4_morgen_agent_einrichten.bat` | **Morgen-Agent einschalten:** Windows erstellt den Morgenbericht jeden Tag automatisch zu deiner Wunschzeit (Standard 07:30) und öffnet ihn im Browser |
| `5_morgen_agent_ausschalten.bat` | schaltet den Morgen-Agenten wieder aus |

Falls Windows beim ersten Doppelklick „Der Computer wurde durch Windows geschützt“ anzeigt: auf **Weitere Informationen** und dann **Trotzdem ausführen** klicken.

Die `.bat`-Dateien enthalten nur eine Zeile, die das passende Python-Programm startet (`py main.py`, `py morgen.py`, `py agent_einrichten.py`). Du kannst sie mit Rechtsklick → *Bearbeiten* ansehen.

**Morgen-Agent lieber von Hand einrichten?** Startmenü → **Aufgabenplanung** → rechts **Einfache Aufgabe erstellen** → Name „Boerse Morgenbericht“ → **Täglich**, Uhrzeit wählen → **Programm starten** → bei *Programm* `py` eintragen, bei *Argumente* `morgen.py --protokoll`, bei *Starten in* den Projektordner (z. B. `C:\Users\DeinName\...\Boerse-main`).

War der Computer zur eingestellten Zeit aus, wird der Bericht erstellt, sobald er wieder läuft.
Den neuesten Morgenbericht findest du immer unter **`ausgabe/morgenbericht_aktuell.html`**, ältere unter `ausgabe/morgen/`.
Wenn etwas nicht klappt, steht die Meldung in `ausgabe/morgen/protokoll.txt`.

## Der Morgenbericht

Der Morgen-Agent zeigt dir jeden Tag auf einer Webseite:

1. **Entwicklungsfenster:** Wie wahrscheinlich ist es, dass der Preis in einer Woche bzw. in einem Monat **höher oder tiefer** steht? Dazu eine Preisspanne.
   So wird gerechnet: Wir suchen in den letzten 15 Jahren alle Tage, an denen die Lage ähnlich war wie heute (Preis über/unter dem 50-Tage-Durchschnitt und letzte Woche gestiegen/gefallen), und zählen, wie oft der Preis danach höher war. Die Nachrichtenlage verschiebt diese Zahl um höchstens 5 Prozentpunkte.
   **Das ist eine statistische Schätzung, keine Vorhersage.** Auch 60 % heißt: In 4 von 10 ähnlichen Fällen kam es anders.
2. **Rückblick auf die letzte Woche:** jeden Tag mit Preis und Veränderung, Trend, Schwankung.
3. **Politik und Nachrichten der letzten 24 Stunden:** Schlagzeilen aus Google News (deutsch und englisch) und OilPrice.com, sortiert nach Thema (OPEC, Naher Osten, Russland, Sanktionen, Zölle …) und mit einer groben Einschätzung „eher preistreibend“ oder „eher preisdrückend“. Die Einschätzung erfolgt über Stichwörter und kann sich irren.

## Ein Update holen

Wenn es eine neue Version gibt:
1. Auf der GitHub-Seite **Code → Download ZIP** klicken.
2. Die ZIP-Datei **in denselben Ordner wie bisher** entpacken und vorhandene Dateien ersetzen lassen. (Dann findet der Morgen-Agent das Programm weiterhin.)
3. Einmal `1_installieren.bat` doppelklicken.

## Von Hand starten (alle Systeme)

1. Python von [python.org/downloads](https://www.python.org/downloads/) installieren (3.10 oder neuer).
2. Projekt herunterladen: **Code → Download ZIP** und entpacken (oder `git clone https://github.com/FJJW007/Boerse.git`).
3. Im Projektordner ein Terminal öffnen und einmal `pip install -r requirements.txt` ausführen.
4. `python main.py` (großer Bericht) oder `python morgen.py` (Morgenbericht). Unter Windows heißt der Befehl `py`, auf dem Mac `python3`.

Danach liegt alles im Ordner **`ausgabe/`**:

| Datei | Inhalt |
|---|---|
| `bericht.html` | der große Bericht als Webseite (öffnet sich automatisch, sonst doppelklicken) |
| `morgenbericht_aktuell.html` | der neueste Morgenbericht |
| `*.png` | die Diagramme einzeln |
| `daten_mit_kennzahlen.csv` | alle Zahlen, lässt sich mit Excel öffnen |

### Weitere Möglichkeiten
```
python main.py --jahre 20      # 20 Jahre statt 10
python main.py --markt wti     # amerikanisches WTI-Öl statt Brent
python main.py --kein-browser  # Bericht nicht automatisch öffnen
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
main.py              großer Bericht
morgen.py            Morgen-Agent
*.bat                Doppelklick-Dateien für Windows
boerse/
  __init__.py        Liste der Märkte (hier können später weitere dazukommen)
  daten.py           Kurse laden (Yahoo, FRED, Kopie)
  analyse.py         Kennzahlen: Veränderungen, Trend, Volatilität, Ausreißer
  ereignisse.py      Ereignisse mit Preisbewegungen verknüpfen
  ausblick.py        Simulation der möglichen Spanne
  bericht.py         Diagramme und großen Bericht erstellen
  webseite.py        Aussehen der Webseiten
  nachrichten.py     Schlagzeilen aus RSS-Feeds holen und einordnen
  morgen.py          Wochenrückblick und Entwicklungsfenster
daten/ereignisse.csv politische Ereignisse
tests/               automatische Tests (starten mit: python -m pytest)
```

## Wie geht es weiter?

Das Projekt ist so gebaut, dass es wachsen kann. Ideen für die nächsten Schritte:
- weitere Märkte in `boerse/__init__.py` eintragen (z. B. Gold, Erdgas, DAX)
- den Morgen-Agenten auf mehrere Märkte erweitern und nur melden, wenn etwas Ungewöhnliches passiert (z. B. ein Ausreißer-Tag)
- prüfen, wie oft das Entwicklungsfenster in der Vergangenheit richtig lag
