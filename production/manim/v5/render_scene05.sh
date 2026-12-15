#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root. The cinema extra must be installed.
uv run manim \
  --renderer=cairo \
  --resolution 1920,1080 \
  --fps 60 \
  --disable_caching \
  production/manim/v5/scene_05_mse_diii_d_leakage_fit.py \
  Scene05MSEDIIIDLeakageFit \
  --output_file SCENE05_MSE_DIII_D_210s_1080p60 \
  --media_dir outputs/manim
