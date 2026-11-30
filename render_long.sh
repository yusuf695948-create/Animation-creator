#!/bin/bash
# Render a long (16:9) cartoon episode in parallel segments, then join with audio.
# Usage: ./render_long.sh episodes/long_snow_globe_rules.py [segments]
set -e
EP=$1; N=${2:-4}
OUT=$(python3 -c "import importlib.util,sys;s=importlib.util.spec_from_file_location('e','$EP');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);print(m.OUT)")
python3 cartoon/cartoon.py "$EP" --audio
pids=()
for ((k=0; k<N; k++)); do
  python3 cartoon/cartoon.py "$EP" --seg $k $N > "$OUT.seg$k.log" 2>&1 & pids+=($!)
done
for p in "${pids[@]}"; do wait $p; done
: > "$OUT.list"
for ((k=0; k<N; k++)); do echo "file '$PWD/$OUT.seg$k.mp4'" >> "$OUT.list"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT.list" -i "$OUT.wav" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
rm -f "$OUT".seg*.mp4 "$OUT".seg*.log "$OUT.list"
echo "done: $OUT"
