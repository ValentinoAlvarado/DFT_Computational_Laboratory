#!/usr/bin/env bash
set -euo pipefail
SCENE_FILE="production/manim/v5/scene_06_qft_stokes_bearings.py"
OUTPUT_NAME="SCENE06_QFT_STOKES_BEARINGS_205s_1080p60"
MEDIA_DIR="outputs/scene06_manim"
uv run manim -qh --fps 60 --renderer=cairo --format mp4 --disable_caching \
  --media_dir "$MEDIA_DIR" --output_file "$OUTPUT_NAME" "$SCENE_FILE" Scene06QFTStokesBearings
VIDEO="$MEDIA_DIR/videos/scene_06_qft_stokes_bearings/1080p60/$OUTPUT_NAME.mp4"
uv run python scripts/validate_scene06.py "$VIDEO"
