# ADR 0004: Fremde Design-Regeln nur als kopierter Text, nicht als Skill oder Plugin

Status: angenommen, 2026-12-21

## Kontext
Das Dashboard soll nicht nach typischem KI-Look aussehen. Dafür gibt es fertige Agenten-Skills:
Leonxlnx/taste-skill (MIT), pbakaus/impeccable (Apache-2.0), claudiusararu/unslop-ui-skill (MIT).
Die übliche Einbindung ist ein Claude-Code-Plugin oder ein Skill-Ordner unter `.claude/skills/`.

Geprüft am 2026-12-21:
- taste-skill bringt Node-Skripte, ein `install.sh` und im Frontmatter von `SKILL.md` einen **Stop-Hook**, der Node startet.
- impeccable bringt CLI, ein nachgeladenes Rust-Binary, Hooks und Browser-Extensions.
- unslop-ui-skill ist reines Markdown.

## Entscheidung
- Wir kopieren **nur die Regeltexte** (taste-skill `SKILL.md`; unslop `SKILL.md` und `TELLS.md`) unverändert nach
  `docs/design/vendor/`, festgelegt auf einen Commit (`SOURCE`), mit Lizenztext und Herkunft (`vendor/README.md`).
- Kein Plugin, kein Skill-Ordner, kein Klonen, nichts davon wird ausgeführt. Die Texte sind Lese-Kontext beim Gestalten.
- Unser eigenes Konzept (`docs/design/KONZEPT.md`) hat Vorrang, wo die Regeln sich widersprechen oder nicht passen.
- impeccable wird nicht genutzt: zu viel ausführbarer Code für eine statische Seite.

## Gründe
- **Sicherheit:** Skills und Hooks laufen mit den Rechten des Agenten auf diesem Rechner. Der Stop-Hook von taste-skill
  würde nach jeder Antwort Code starten. Für ein paar Gestaltungsregeln ist das ein unnötiges Lieferketten-Risiko.
- **Aufwand:** Der Nutzen steckt im Text (welche Muster wirken generiert). Skripte, Browser-Checks und Generatoren
  brauchen wir für eine einzelne statische Seite nicht.
- **Nachvollziehbarkeit:** Ein festgelegter Commit ändert sich nicht unbemerkt; ein Plugin aktualisiert sich selbst.
- **Lizenz:** Beide Quellen sind MIT. Kopieren ist erlaubt, wenn Copyright-Hinweis und Lizenztext dabei sind.

## Konsequenzen
- `docs/design/vendor/taste-skill/SKILL.md` darf **nie** nach `.claude/skills/` kopiert werden (Hook läuft sonst mit).
- Updates der Quellen kommen nicht automatisch. Bei Bedarf: neue Dateien vom gewünschten Commit holen, lesen, `SOURCE` anpassen.
- Die Regeln wirken nur, wenn der Agent sie beim Gestalten liest. Beim Bauen der Seite also ausdrücklich darauf verweisen.
