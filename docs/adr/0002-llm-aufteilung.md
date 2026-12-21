# ADR 0002: DeepSeek extrahiert, Claude bewertet

Status: angenommen, 2026-12-21

## Kontext
Zwei Aufgaben: (1) Predictions aus Transkripten ziehen, unbeaufsichtigt; (2) bewerten, ob sie eingetroffen sind.
(2) braucht Wissen über Ereignisse bis heute, also Websuche.

## Entscheidung
- Extraktion: DeepSeek API (`deepseek-chat`, JSON-Modus, temperature 0) in der Pipeline. Günstig, läuft nachts/tagsüber allein.
- Bewertung: Claude-Code-Agenten mit Websuche, mit Quellenangabe je Bewertung, beaufsichtigt.

## Konsequenzen
- Transkripte (öffentlicher Podcast-Inhalt) gehen an DeepSeek-Server in China; als unkritisch eingestuft.
- Ergebnis jeder Stufe liegt als JSON vor und kann einzeln nachgeprüft oder neu erzeugt werden (Datei löschen → neu).
