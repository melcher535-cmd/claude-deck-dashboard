# Claude Deck auf dem Corsair Xeneon Edge

Das Widget zeigt das komplette Claude Deck mit Menüleiste, Chats und allen Seiten. Nur in Größe S bleibt es bei einer Kurzübersicht, dort ist zu wenig Platz.

## Voraussetzungen

- Windows-PC mit angeschlossenem Xeneon Edge
- iCUE 5.54 oder neuer (in iCUE unter Einstellungen nach Updates suchen)
- Zugang zum Claude Deck im Browser

## Installieren

1. Am Windows-PC das Claude Deck öffnen und zu **Konto → Xeneon Edge** gehen.
2. **Herunterladen** klicken. Du bekommst `claude-deck.icuewidget`.
3. Die Datei doppelklicken. Alternativ in iCUE den Bereich **Widgets** öffnen und über der Liste auf **+** klicken.
4. iCUE fragt nach dem Zugriff auf deine Deck-Adresse. Erlauben. Mehr darf das Widget nicht erreichen.
5. **Claude Deck** auf eine Seite des Xeneon Edge ziehen. Empfohlen ist **XL** oder **L** quer: Dort steht die Menüleiste fest links. In M und hochkant öffnet sie der Knopf oben links.
6. Im Claude Deck unter **Xeneon Edge** bei „Widget-Schlüssel“ auf **Neu erzeugen** klicken, mit Passwort (und Code) bestätigen und den Schlüssel kopieren.
7. In iCUE das Widget anklicken und den Schlüssel bei **Widget-Schlüssel** einfügen. Nach wenigen Sekunden erscheint das Deck.

## Bedienen

- Bedienung wie im Browser: Menü links, antippen, wischen.
- Kritische Aktionen fragen auch hier nach Passwort und Code. Zum Tippen brauchst du die Tastatur des PCs.
- Passwort, Anmeldecode, Schlüssel und Mitteilungen lassen sich nur im Browser ändern.
- Abmelden wirkt nur kurz: Das Widget meldet sich mit seinem Schlüssel wieder an.
- Rotes Feld „Keine Verbindung“ antippen: sofort neu verbinden. Sonst geschieht das von selbst.
- Größe S: umschalten über die Reiter oben, eine Session antippen öffnet den Chat im Browser des PCs. Kosten sind eine Schätzung aus dem Kostenlog des Servers, der Tag wechselt um Mitternacht UTC.

## Aktualisieren

Eine neue Version des Widgets kommt nicht von selbst auf den PC: Paket neu herunterladen und wie oben importieren. Kommst du von Version 1, brauchst du zusätzlich einen neuen Schlüssel: Der alte zeigt weiter nur die Übersicht.

## Wenn etwas klemmt

| Anzeige | Bedeutung und Abhilfe |
|---|---|
| Nur die Übersicht statt des ganzen Decks | Alter Schlüssel oder Größe S. Neuen Schlüssel erzeugen und einfügen, Größe M oder größer wählen. |
| Keine Verbindung, Offline | Deck nicht erreichbar oder Zugriff in iCUE verweigert. Die letzten Werte bleiben blass stehen, das Widget verbindet sich von selbst neu. Bleibt es dabei: in den iCUE-Einstellungen des Widgets die Berechtigung prüfen. |
| Schlüssel fehlt | Schritt 6 und 7 ausführen. |
| Schlüssel ungültig | Der Schlüssel wurde widerrufen oder unvollständig kopiert. Neuen erzeugen und einfügen. |
| Claude Code meldet dem Deck gerade keine Limits | Dem Server fehlen die Limit-Daten. Der Rest des Widgets läuft normal. |

## Sicherheit

- **Behandle den Schlüssel wie dein Passwort.** Er öffnet das ganze Deck ohne Passwort und Code, also auch Chats und das Schreiben an Sessions. Kritische Aktionen verlangen weiterhin beides.
- Wer den Xeneon Edge berühren kann, bedient dein Deck. Steht der PC nicht nur dir offen, nimm Größe S oder kein Widget.
- Ein neues Passwort macht den Schlüssel ungültig.
- Er liegt in den iCUE-Einstellungen auf deinem PC. Verlierst du den PC, im Deck unter **Konto → Kurzbefehl-Schlüssel** auf **Alle widerrufen** klicken. Das widerruft auch Schlüssel für Siri-Kurzbefehle.
- Es bleiben höchstens fünf Schlüssel aktiv, der älteste fällt weg.
