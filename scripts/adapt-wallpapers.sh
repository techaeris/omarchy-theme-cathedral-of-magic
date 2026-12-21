#!/usr/bin/env bash
# Regenerate all 16 native 2880x1800 (16:10) CarbonOLED stained-glass cathedral WebP
# wallpapers for "Cathedral of Magic" (`cathedral-of-magic` — A Harry Potter Theme).
#
# Usage:
#   ./scripts/adapt-wallpapers.sh [SOURCE_DIR] [OUTPUT_DIR]

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
SOURCE_DIR="${1:-$HOME/Pictures/Potter}"
OUTPUT_DIR="${2:-$REPO_DIR/backgrounds}"
PREVIEW_DIR="$REPO_DIR/assets"

if [[ ! -d "$SOURCE_DIR" ]]; then
  echo "Error: Source artwork directory not found: $SOURCE_DIR" >&2
  echo "Usage: $0 [SOURCE_DIR] [OUTPUT_DIR]" >&2
  exit 1
fi

if ! command -v rsvg-convert >/dev/null 2>&1; then
  echo "Error: rsvg-convert (librsvg) is required to render the gothic window arches." >&2
  exit 1
fi

echo "==> Generating 16 Cathedral of Magic 2880x1800 stained-glass WebP wallpapers..."
echo "    Source:  $SOURCE_DIR"
echo "    Output:  $OUTPUT_DIR"
echo "    Preview: $PREVIEW_DIR"

if command -v uv >/dev/null 2>&1; then
  uv run --with pillow --with numpy python3 "$SCRIPT_DIR/generate-wallpapers.py" \
    --source-dir "$SOURCE_DIR" \
    --output-dir "$OUTPUT_DIR" \
    --preview-dir "$PREVIEW_DIR"
else
  python3 "$SCRIPT_DIR/generate-wallpapers.py" \
    --source-dir "$SOURCE_DIR" \
    --output-dir "$OUTPUT_DIR" \
    --preview-dir "$PREVIEW_DIR"
fi
