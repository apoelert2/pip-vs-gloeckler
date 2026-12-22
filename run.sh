#!/usr/bin/env bash
# Unattended full run, safe to restart. Progress: data/run.log, ./run.sh status
set -u
cd "$(dirname "$0")"
py() { .venv/bin/python -I pipeline.py "$@"; }
[ "${1:-}" = status ] && { py status; exit; }

NV=$PWD/.venv/lib/python3.12/site-packages/nvidia
HOSTLIB=$PWD/.venv/hostlib  # driver libs live on the Bazzite host, not in the distrobox
if [ ! -e "$HOSTLIB/libcuda.so.1" ]; then
  mkdir -p "$HOSTLIB"
  for f in /run/host/usr/lib64/libcuda.so* /run/host/usr/lib64/libnvidia-{ml,ptxjitcompiler,gpucomp,nvvm}.so*; do ln -sf "$f" "$HOSTLIB/"; done
fi

mkdir -p data && exec >>data/run.log 2>&1
echo "=== run $(date -Is)"
# keep the laptop awake; capped at 12h in case this script dies without cleanup
distrobox-host-exec systemd-inhibit --what=sleep:idle --why="pip-vs-gloeckler" sleep 43200 & INH=$!
# $INH is only the container-side wrapper; the inhibitor itself runs on the host (same PID namespace), so end that too
trap 'kill $INH 2>/dev/null; pkill -f "^systemd-inhibit --what=sleep:idle --why=pip-vs-gloeckler"' EXIT

[ -f results/episodes.json ] || py select
for pass in 1 2 3; do  # retries transient failures; stops early when a pass changes nothing
  before=$(py pending)
  echo "=== pass $pass, open steps: $before"
  py download
  LD_LIBRARY_PATH=$HOSTLIB:$NV/cublas/lib:$NV/cudnn/lib py transcribe  # ctranslate2 is built for CUDA 12
  LD_LIBRARY_PATH=$HOSTLIB py diarize                                  # torch brings its own CUDA 13
  py extract
  py extract_thinking  # optional second extraction with thinking, stops at its USD budget
  py verify            # phase 4: judge predictions with web search, stops at its USD budget
  after=$(py pending)
  [ "$after" -eq 0 ] || [ "$after" -ge "$before" ] && break
done
py status
[ "$(py pending)" -gt 0 ] && py diagnose
