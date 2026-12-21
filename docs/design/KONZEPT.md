# Styling-Konzept: „Ergebnistafel“

Idee: Die Seite ist eine Ergebnistafel aus dem Sportteil, keine Tech-Landingpage. Zwei Läufer, eine Bahn, ein Endstand.
Regeln gegen KI-Look: [vendor/](vendor/README.md) (taste-skill, no-ai-slop). Dieses Konzept geht vor, wo sie sich widersprechen.

## Farben
| Rolle | Wert | Einsatz |
|---|---|---|
| Papier | `#ffffff` | Hintergrund. Kein Creme, keine Verläufe |
| Tinte | `#15171a` | Text, Linien |
| Tinte sekundär | `#464b52` | Nebentext (AA-Kontrast auf Weiß) |
| Haarlinie | Tinte mit 12 % | Bahnlinien, Tabellenzeilen |
| **Pip** | Petrol `#0e6574` | Alles, was Pip gehört |
| **Glöckler** | Signalorange `#d4581f` | Alles, was Glöckler gehört |
| Tartanbahn | `#b8452f` | Nur in der Sprint-Variante, nur die Bahn |

Petrol gegen Orange bleibt bei Rot-Grün-Schwäche unterscheidbar. Ergebnis-Status wird nie nur über Farbe gezeigt:
● eingetroffen, × falsch, ○ offen, ◐ teilweise, jeweils mit Wort daneben. Keine grünen Häkchen, keine roten Kreuze.

## Schrift
- Zahlen und Endstand: **Barlow Condensed** 700, groß, `tabular-nums`. Wirkt wie eine Anzeigetafel.
- Text und Tabellen: **IBM Plex Sans** 400/600, 17 px, Zeilenhöhe 1,55.
- Beide OFL-lizenziert, **selbst gehostet** (woff2 im Repo). Kein Google-Fonts-CDN: dann landen keine Besucher-IPs bei Google.
- Satzanfang groß, keine Versal-Labels, keine Gedankenstriche als Stilmittel.

## Formsprache
- **Bahnen** sind das Leitmotiv: Jede Zeile im Leaderboard ist eine Bahn mit Haarlinie, die Jahre sind Abschnittsmarken wie auf der Laufbahn.
- Radius einheitlich 4 px, keine Schatten. Trennung durch Linien und Abstand.
- Icons sparsam aus einer Bibliothek (Lucide), einfarbig, in Textgröße.

## Aufbau
- Oben direkt der Endstand (Pip X : Y Glöckler), daneben der Umschalter Dummy / Experte. Kein Hero, kein Slogan.
- Darunter die Predictions als filterbare Liste (Jahr, Person, Thema, Status), mit Zitat und Sprung zur Stelle im Podcast.
- Expertenmodus ergänzt Kalibrierung, Brier-Score, Themen und Direktduell. Gleiche Daten, gleiche Komponenten.
- Funktioniert ab 375 px Breite; Bewegung nur im Sprint, bei „weniger Bewegung“ direkt der Endstand.

## Sprint-Variante (kreativ)
Comic-Figuren ohne Fotos: Pip mit grauen Haaren, Stoppelbart, Laptop; Glöckler mit schwarzer Cappy, schwarzer Brille, Golfschläger.
Tartanbahn, weiße Bahnlinien, Figuren in ihren Farben (Trikot). Sieger auf dem Treppchen mit Pokal.
