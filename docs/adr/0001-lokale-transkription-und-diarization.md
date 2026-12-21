# ADR 0001: Lokale Transkription (faster-whisper) und Sprechertrennung (pyannote)

Status: angenommen, 2026-12-21

## Kontext
~30 Folgen à ~70 min. Hardware: GTX 1650 Ti Mobile, 4 GB VRAM, Bazzite mit Ubuntu-Distrobox.
Beide Hosts heißen Philipp, Namen allein reichen zur Zuordnung nicht.

## Entscheidung
- faster-whisper `large-v3-turbo`, `int8_float16`, BatchedInferencePipeline (batch 16), `initial_prompt` mit beiden Namen.
  Gemessen: 13,2× Echtzeit (69 min in 5,2 min).
- pyannote `speaker-diarization-community-1` (lokal, frei) für Sprecherwechsel; die Zuordnung Label → Person macht das LLM aus dem Kontext.
- Stufen laufen als getrennte Prozesse: ctranslate2 braucht CUDA-12-Bibliotheken, torch bringt CUDA 13 mit.
  Treiberbibliotheken werden aus `/run/host/usr/lib64` nur per Symlink eingebunden (siehe run.sh).

## Konsequenzen
- Keine Cloud-Kosten, Audio verlässt den Rechner nicht.
- Ein HuggingFace-Token (read) ist nötig, siehe ADR 0003.
- Whisper verwechselt „Glöckler“/„Klöckner“ auch mit Prompt gelegentlich; das LLM bekommt einen Hinweis darauf.
