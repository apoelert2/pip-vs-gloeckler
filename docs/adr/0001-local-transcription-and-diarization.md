# ADR 0001: Local transcription (faster-whisper) and speaker separation (pyannote)

Status: accepted, 2026-12-21

## Context
~30 episodes of ~70 min each. Hardware: GTX 1650 Ti Mobile, 4 GB VRAM, Bazzite with an Ubuntu distrobox.
Both hosts are named Philipp, so names alone are not enough to attribute speech.

## Decision
- faster-whisper `large-v3-turbo`, `int8_float16`, BatchedInferencePipeline (batch 16), `initial_prompt` with both names.
  Measured: 13.2× real time (69 min in 5.2 min).
- pyannote `speaker-diarization-community-1` (local, free) for speaker changes; the LLM maps label → person from context.
- Stages run as separate processes: ctranslate2 needs CUDA 12 libraries, torch ships CUDA 13.
  Driver libraries from `/run/host/usr/lib64` are only linked in via symlink (see run.sh).

## Consequences
- No cloud costs, audio never leaves the machine.
- A HuggingFace token (read) is required, see ADR 0003.
- Even with the prompt, Whisper occasionally confuses „Glöckler“/„Klöckner“; the LLM gets a hint about this.
