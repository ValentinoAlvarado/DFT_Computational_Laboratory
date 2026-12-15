#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT"

SCENE_FILE="production/manim/v5/scene_04_periodogram_welch_1bit.py"
SCENE_CLASS="Scene04PeriodogramWelch1Bit"
MEDIA_DIR="outputs/SC04_RENDER"
MASTER="outputs/SC04_MASTER_1080p60.mp4"
EXPECTED_FRAMES=12000

mkdir -p outputs
uv run manim -qh --fps 60 -r 1920,1080 --disable_caching \
  --media_dir "$MEDIA_DIR" "$SCENE_FILE" "$SCENE_CLASS"

mapfile -t candidates < <(
  find "$MEDIA_DIR" -type f -name "${SCENE_CLASS}.mp4" \
    -not -path '*/partial_movie_files/*' -print
)
if [[ "${#candidates[@]}" -ne 1 ]]; then
  echo "Expected exactly one Manim output; found ${#candidates[@]}" >&2
  exit 1
fi
SOURCE="${candidates[0]}"
if [[ ! -s "$SOURCE" ]]; then
  echo "Manim output is empty: $SOURCE" >&2
  exit 1
fi

SOURCE_META="$(ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=nb_read_frames -of json "$SOURCE")"
SOURCE_FRAMES="$(python -c 'import json,sys; print(int(json.load(sys.stdin)["streams"][0]["nb_read_frames"]))' <<<"$SOURCE_META")"
if (( SOURCE_FRAMES < EXPECTED_FRAMES )); then
  echo "Manim rendered only ${SOURCE_FRAMES}/${EXPECTED_FRAMES} required frames." >&2
  exit 1
fi

ffmpeg -hide_banner -loglevel error -y -i "$SOURCE" -map 0:v:0 \
  -frames:v "$EXPECTED_FRAMES" -an -c:v libx264 -preset slow -crf 18 \
  -pix_fmt yuv420p -r 60 -fps_mode cfr -movflags +faststart "$MASTER"

FINAL_META="$(ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,nb_read_frames \
  -show_entries format=duration -of json "$MASTER")"
python - "$FINAL_META" "$MASTER" <<'PY'
import json
import pathlib
import sys

metadata = json.loads(sys.argv[1])
path = pathlib.Path(sys.argv[2])
stream = metadata["streams"][0]
duration = float(metadata["format"]["duration"])
frames = int(stream["nb_read_frames"])
checks = {
    "resolution": (stream["width"], stream["height"]) == (1920, 1080),
    "frame_rate": stream["r_frame_rate"] == "60/1",
    "frame_count": frames == 12_000,
    "duration": abs(duration - 200.0) < 0.001,
    "nonempty": path.is_file() and path.stat().st_size > 100_000,
}
print(json.dumps({
    "file": str(path), "duration_seconds": duration,
    "frame_rate": stream["r_frame_rate"], "frame_count": frames,
    "width": stream["width"], "height": stream["height"],
    "size_bytes": path.stat().st_size if path.exists() else 0,
    "checks": checks
}, indent=2))
if not all(checks.values()):
    raise SystemExit("SC04 master failed one or more acceptance checks")
PY
