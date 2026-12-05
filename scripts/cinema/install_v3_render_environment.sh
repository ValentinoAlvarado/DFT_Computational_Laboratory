#!/usr/bin/env bash
set -Eeuo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOG_DIR="$REPO_ROOT/outputs/installation"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/install_v3_render_environment.log"
exec > >(tee -a "$LOG_FILE") 2>&1

fail() { echo "ERROR: $*" >&2; exit 1; }
command -v apt-get >/dev/null || fail "This installer targets Debian/Ubuntu Linux."
cd "$REPO_ROOT"

# Reuse the existing project .venv or an already activated venv. Never create another one.
if [[ -x "$REPO_ROOT/.venv/bin/python" ]]; then
  export VIRTUAL_ENV="$REPO_ROOT/.venv"
  export PATH="$VIRTUAL_ENV/bin:$PATH"
  PYTHON="$VIRTUAL_ENV/bin/python"
elif [[ -n "${VIRTUAL_ENV:-}" && -x "$VIRTUAL_ENV/bin/python" ]]; then
  PYTHON="$VIRTUAL_ENV/bin/python"
else
  fail "No existing .venv found. Activate the project's existing environment; this script will not create one."
fi

"$PYTHON" - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit(f"Python 3.11+ required; found {sys.version.split()[0]}")
print("Python:", sys.version)
PY

if [[ "$(id -u)" -eq 0 ]]; then SUDO=; else command -v sudo >/dev/null || fail "sudo is required for native packages."; SUDO=sudo; fi

$SUDO apt-get update
$SUDO apt-get install -y --no-install-recommends \
  build-essential pkg-config python3-dev libffi-dev \
  libcairo2 libcairo2-dev libpango-1.0-0 libpangocairo-1.0-0 libpango1.0-dev \
  libglib2.0-0 libglib2.0-dev libharfbuzz-dev libfribidi-dev \
  ffmpeg dvisvgm texlive-latex-base texlive-latex-extra \
  texlive-fonts-recommended texlive-science fonts-lmodern fonts-stix

for bin in ffmpeg ffprobe latex dvisvgm pkg-config; do
  command -v "$bin" >/dev/null || fail "Required binary missing after installation: $bin"
done
pkg-config --modversion cairo pangocairo pango glib-2.0

if command -v uv >/dev/null; then
  uv sync --locked --active --extra dev --extra cinema
else
  "$PYTHON" -m pip install -e '.[dev,cinema]' --upgrade
fi

"$PYTHON" -m manim --version
"$PYTHON" -m manim checkhealth
cd "$REPO_ROOT"
"$PYTHON" -m ruff check .
"$PYTHON" -m ruff format --check .
"$PYTHON" -m pytest
"$PYTHON" production/manim/validate_cinematic_language_v3.py
"$PYTHON" production/manim/render_cinematic_language_v3.py --quality h --fps 60

echo 'INSTALL + VALIDATION + V3 RENDER: PASS'