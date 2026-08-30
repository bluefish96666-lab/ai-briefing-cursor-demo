#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/../../.." && pwd -P)"

if [ -n "${DAILY_BRIEFING_PROJECT:-}" ] && [ -f "$DAILY_BRIEFING_PROJECT/briefing.py" ]; then
  PROJECT_DIR="$DAILY_BRIEFING_PROJECT"
elif [ -f "$PWD/briefing.py" ]; then
  PROJECT_DIR="$PWD"
fi

cd "$PROJECT_DIR"

if [ -x "$PROJECT_DIR/.venv/bin/python" ]; then
  PYTHON_BIN="$PROJECT_DIR/.venv/bin/python"
else
  PYTHON_BIN="${PYTHON:-python3}"
fi

if [ "$#" -eq 0 ]; then
  set -- --dry-run --no-history
fi

DATE_STAMP="$(date +%F)"
OUTPUT_DIR="${DAILY_BRIEFING_OUTPUT_DIR:-outputs}"
mkdir -p "$OUTPUT_DIR"

HAS_FORMAT=0
HAS_OUTPUT_FILE=0
for arg in "$@"; do
  case "$arg" in
    --format) HAS_FORMAT=1 ;;
    --output-file) HAS_OUTPUT_FILE=1 ;;
    --editorial-packet|--weekly-review|--feedback|--no-save) HAS_FORMAT=1 ;;
  esac
done

if [ "$HAS_FORMAT" -eq 0 ] && [ "$HAS_OUTPUT_FILE" -eq 0 ]; then
  "$PYTHON_BIN" briefing.py "$@" --format markdown --output-file "$OUTPUT_DIR/briefing_${DATE_STAMP}.md"
  "$PYTHON_BIN" briefing.py "$@" --format html --output-file "$OUTPUT_DIR/briefing_${DATE_STAMP}.html"
  echo "已写入 $OUTPUT_DIR/briefing_${DATE_STAMP}.md 和 $OUTPUT_DIR/briefing_${DATE_STAMP}.html" >&2
  exit 0
fi

exec "$PYTHON_BIN" briefing.py "$@"
