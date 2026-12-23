# Claude Deck auf dem Corsair Xeneon Edge

Das Widget zeigt Limits, laufende Sessions, die Zahlen von heute und die Serverlast. Es aktualisiert sich alle 5 Sekunden.

## Voraussetzungen

- Windows-PC mit angeschlossenem Xeneon Edge
- iCUE 5.54 oder neuer (in iCUE unter Einstellungen nach Updates suchen)
- Zugang zum Claude Deck im Browser

## Installieren

1. Am Windows-PC das Claude Deck öffnen und zu **Konto → Xeneon Edge** gehen.
2. **Herunterladen** klicken. Du bekommst `claude-deck.icuewidget`.
3. Die Datei doppelklicken. Alternativ in iCUE den Bereich **Widgets** öffnen und über der Liste auf **+** klicken.
4. iCUE fragt nach dem Zugriff auf deine Deck-Adresse. Erlauben. Mehr darf das Widget nicht erreichen.
5. **Claude Deck** auf eine Seite des Xeneon Edge ziehen. Größe wählen: S, M, L oder XL, quer oder hochkant.
6. Im Claude Deck unter **Xeneon Edge** bei „Widget-Schlüssel“ auf **Neu erzeugen** klicken und den Schlüssel kopieren.
7. In iCUE das Widget anklicken und den Schlüssel bei **Widget-Schlüssel** einfügen. Nach wenigen Sekunden steht oben rechts **Live**.

## Bedienen

- Session antippen: Der Chat öffnet sich im Browser des PCs.
- Liste wischen: weitere Sessions.
- Größe S zeigt eine Ansicht zur Zeit, umschalten über die Reiter oben.
- Status oben rechts antippen: sofort neu verbinden.

- Kosten sind eine Schätzung aus dem Kostenlog des Servers, der Tag wechselt um Mitternacht UTC. Größe M zeigt die Zahlen von heute nicht.

## Aktualisieren

Eine neue Version des Widgets kommt nicht von selbst auf den PC: Paket neu herunterladen und wie oben importieren. Verlangt iCUE danach den Schlüssel, einen neuen erzeugen.

## Wenn etwas klemmt

| Anzeige | Bedeutung und Abhilfe |
|---|---|
| Offline | Deck nicht erreichbar oder Zugriff in iCUE verweigert. Die letzten Werte bleiben blass stehen, das Widget verbindet sich von selbst neu. Bleibt es dabei: in den iCUE-Einstellungen des Widgets die Berechtigung prüfen. |
| Schlüssel fehlt | Schritt 6 und 7 ausführen. |
| Schlüssel ungültig | Der Schlüssel wurde widerrufen oder unvollständig kopiert. Neuen erzeugen und einfügen. |
| Claude Code meldet dem Deck gerade keine Limits | Dem Server fehlen die Limit-Daten. Der Rest des Widgets läuft normal. |

## Sicherheit

- Der Schlüssel liest nur die Daten dieses Widgets. Er kann nichts ändern und öffnet keine andere Seite des Decks.
- Er liegt in den iCUE-Einstellungen auf deinem PC. Verlierst du den PC, im Deck unter **Konto → Kurzbefehl-Schlüssel** auf **Alle widerrufen** klicken. Das widerruft auch Schlüssel für Siri-Kurzbefehle.
- Es bleiben höchstens fünf Schlüssel aktiv, der älteste fällt weg.
