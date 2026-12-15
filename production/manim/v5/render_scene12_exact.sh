#!/usr/bin/env bash
# Rebuild Scene 12 with Manim (never with a substitute raster renderer).
# Run from any directory:
#   bash production/manim/v5/render_scene12_exact.sh

set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "\${BASH_SOURCE[0]}")/../../.." && pwd)"
SCENE_FILE="$ROOT/production/manim/v5/scene_12_pdes_metamaterials_graphs_finale.py"
SCENE_CLASS="Scene12PDEsMetamaterialsGraphsFinale"
MEDIA_DIR="\${SCENE12_MEDIA_DIR:-$ROOT/media-scene12}"

cd "$ROOT"

command -v uv >/dev/null 2>&1 || {
  echo "ERROR: uv is required to install the locked project extras." >&2
  exit 2
}
command -v ffprobe >/dev/null 2>&1 || {
  echo "ERROR: ffprobe is required for delivery verification." >&2
  exit 2
}

# Install the real project environment and Manim optional dependency.
uv sync --extra dev --extra cinema

# Validate the mathematical kernels and exact authored timeline first.
uv run pytest -q tests/test_scene12_math.py

# Genuine Manim render: high quality is 1920x1080 at 60 fps.
uv run manim -qh \
  --media_dir "$MEDIA_DIR" \
  "$SCENE_FILE" \
  "$SCENE_CLASS"

VIDEO="$(find "$MEDIA_DIR/videos" -type f -name "\${SCENE_CLASS}.mp4" -print -quit)"
if [[ -z "$VIDEO" || ! -s "$VIDEO" ]]; then
  echo "ERROR: Manim did not produce \${SCENE_CLASS}.mp4 under $MEDIA_DIR/videos." >&2
  exit 3
fi

# Decode-count every frame and verify the final deliverable, not just the script.
uv run python - "$VIDEO" <<'PY'
from __future__ import annotations

import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

video = Path(sys.argv[1])
probe = subprocess.run(
    [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-count_frames",
        "-show_entries", "stream=width,height,avg_frame_rate,nb_read_frames",
        "-show_entries", "format=duration",
        "-of", "json",
        str(video),
    ],
    check=True,
    capture_output=True,
    text=True,
)
data = json.loads(probe.stdout)
stream = data["streams"][0]
width = int(stream["width"])
height = int(stream["height"])
fps = Fraction(stream["avg_frame_rate"])
frames = int(stream["nb_read_frames"])
duration = float(data["format"]["duration"])

checks = {
    "resolution": (width, height) == (1920, 1080),
    "frame_rate": fps == Fraction(60, 1),
    "frame_count": frames == 13_500,
    "duration": math.isclose(duration, 225.0, rel_tol=0.0, abs_tol=1e-6),
}
print(f"Video: {video}")
print(f"Resolution: {width}x{height}")
print(f"Frame rate: {fps}")
print(f"Decoded frames: {frames}")
print(f"Duration: {duration:.6f} s")
for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")
if not all(checks.values()):
    raise SystemExit("Scene 12 render verification failed.")
print("SCENE 12: VERIFIED — genuine Manim render, exactly 225 seconds.")
PY
