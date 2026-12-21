# Styling-Konzept

Zwei gleichwertige Varianten. Die Entscheidung trifft der Nutzer, wenn beide als Entwurf vorliegen.
Beide teilen Basis und Predictions-Liste; sie unterscheiden sich nur im oberen Teil (der „Bühne“).
Regeln gegen KI-Look: [vendor/](vendor/README.md), Begründung in [ADR 0004](../adr/0004-design-regeln-als-text.md).
Dieses Konzept geht vor, wo die Regeln widersprechen.

## Gemeinsame Basis

### Farben
| Rolle | Wert | Einsatz |
|---|---|---|
| Papier | `#ffffff` | Hintergrund. Kein Creme, keine Verläufe |
| Tinte | `#15171a` | Text, Linien, Konturen |
| Tinte sekundär | `#464b52` | Nebentext (AA-Kontrast auf Weiß) |
| Haarlinie | Tinte mit 12 % | Trennlinien |
| **Pip** | Petrol `#0e6574` | Alles, was Pip gehört |
| **Glöckler** | Signalorange `#d4581f` | Alles, was Glöckler gehört |

Petrol gegen Orange bleibt bei Rot-Grün-Schwäche unterscheidbar. Status nie nur über Farbe:
● eingetroffen, × falsch, ◐ teilweise, ○ offen, jeweils mit Wort. Keine grünen Häkchen, keine roten Kreuze.

### Schrift
- Zahlen und Endstand: **Barlow Condensed** 700, `tabular-nums`.
- Text und Tabellen: **IBM Plex Sans** 400/600, 17 px, Zeilenhöhe 1,55.
- Beide OFL, **selbst gehostet** (kein Google-Fonts-CDN, keine Besucher-IPs bei Google).
- Satzanfang groß, keine Versal-Labels, keine Gedankenstriche als Stilmittel.

### Komponenten
- Radius einheitlich 4 px, keine Schatten, Trennung über Linien und Abstand.
- Icons sparsam aus Lucide, einfarbig, in Textgröße.
- Jede Komponente einmal definiert (CSS-Klasse), überall gleich: gleiche Hover-, Fokus- und Aktiv-Zustände.
- Fokusrahmen in Tinte, 2 px, gut sichtbar.

### Predictions-Liste (beide Varianten)
- Filter: Jahr, Person, Thema, Status. Zeile: Status-Symbol, Person (Farbpunkt + Name), Aussage, kurzes Zitat, Frist, Link zur Stelle im Podcast.
- Umschalter **Dummy / Experte** oben rechts. Experte ergänzt Kalibrierung, Brier-Score, Themen, Direktduell; gleiche Daten, gleiche Komponenten.
- Ab 375 px Breite nutzbar, Tippflächen mindestens 44 px.

---

## Variante A: Sprint (kreativ)

**Idee:** Ein Comic-Sprint im Stadion. Wer besser vorhergesagt hat, läuft weiter; am Ende steht einer auf dem Treppchen.

### Bühne
- Seitenansicht einer Tartanbahn (`#b8452f`) mit zwei Bahnen, weiße Bahnlinien, schmaler Rasenstreifen (`#4d7c50`) als Abschluss.
  Diese Farben gibt es nur auf der Bühne, nie für Informationen.
- Jahresmarken als Schilder am Bahnrand („2022“ … „2026“). Die Strecke zwischen zwei Marken entspricht den Punkten dieses Jahres.
- Über der Bahn eine Anzeigetafel in Barlow Condensed: „Pip 23 : 19 Glöckler“ (Tinte auf Weiß, Personenfarben für die Zahlen).
- Ziel: Treppchen mit Pokal; der Sieger steht oben, der andere daneben.

### Figuren
- Flache Comic-Illustration: 2 px Kontur in Tinte, Flächen ohne Verlauf, Kopf leicht vergrößert (Proportion etwa 1:4).
- **Pip:** graue Haare, kurzer Stoppelbart, Laptop unter dem Arm, Trikot Petrol.
- **Glöckler:** schwarze Cappy, Brille mit schwarzem Gestell, Golfschläger in der Hand, Trikot Orange.
- Keine Fotos. Echte Gesichter nur mit Einwilligung der beiden.
- Herkunft der Zeichnung (offen, vom Nutzer zu entscheiden): selbst gezeichnet / von Hand beauftragt, oder eine
  frei lizenzierte Illustrations-Bibliothek (z. B. Open Peeps; Lizenz vor Nutzung prüfen). Vom Modell erzeugte SVG-Figuren
  wirken laut den Anti-KI-Look-Regeln schnell generiert; nur als Platzhalter.

### Bewegung
- Einmaliger Lauf beim Laden, 5 bis 6 Sekunden. Laufzyklus mit 2 bis 3 Bildern, stufig (`steps()`), kein weiches Gleiten.
- Überholmomente bleiben sichtbar, weil jede Figur Jahr für Jahr läuft. Am Ziel kurzes Konfetti in den Personenfarben, einmal.
- Knopf „Nochmal laufen“. Bei „weniger Bewegung“ sofort das Endbild.
- Ohne JavaScript: statisches Endbild mit Text-Endstand.

### Mobil
- Bahn bleibt horizontal, Figuren und Schilder skaliert; Anzeigetafel steht über der Bahn statt daneben.

---

## Variante B: Ergebnistafel (modern-neutral)

**Idee:** Die Ergebnistafel aus dem Sportteil einer Zeitung. Ruhig, präzise, Zahlen im Vordergrund.

### Bühne
- Ganz oben der Endstand, groß in Barlow Condensed: „Pip 23 : 19 Glöckler“, Zahlen in den Personenfarben, Namen in Tinte.
  Darunter eine Zeile Kontext (Trefferquote je Person, Zahl der bewerteten Predictions). Kein Hero, kein Slogan.
- **Bahnen** als Leitmotiv: Pro Person eine Zeile, die wie eine Laufbahn mit Haarlinien gegliedert ist.
  Die Jahre sind Abschnittsmarken, in jedem Abschnitt ein schmaler Balken in Personenfarbe für die Punkte des Jahres.
  So sieht man auf einen Blick, wer wann vorne lag.
- Bei gleicher Punktzahl erscheinen beide Zahlen in Tinte und ein Satz „Gleichstand nach N Jahren“.

### Formsprache
- Viel Weißraum, linksbündig, ein asymmetrisches Raster (Endstand breit, Kontext schmal daneben).
- Keine Karten-Kacheln, keine Badges, keine Icons im Kasten. Struktur entsteht aus Linien, Abstand und Schriftgröße.

### Bewegung
- Fast keine. Die Jahresbalken wachsen einmal beim Laden (0,4 s), bei „weniger Bewegung“ gar nicht.

### Mobil
- Endstand oben, Kontext darunter. Die Bahnen bleiben horizontal, Jahresbeschriftung kürzt auf „22“ … „26“.

---

## Entscheidungshilfe
| | A: Sprint | B: Ergebnistafel |
|---|---|---|
| Wirkung | Spaß, teilbar, Discord-tauglich | Seriös, schnell lesbar |
| Aufwand | Höher (Figuren, Animation) | Gering |
| Offene Frage | Herkunft der Figuren-Zeichnung | keine |
| Risiko KI-Look | Mittel (Illustration) | Gering |
