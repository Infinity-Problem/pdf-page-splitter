#!/usr/bin/env bash
# PDF Page Splitter launcher
# First run sets up a venv + installs deps. Subsequent runs are fast.

set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/.venv"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 not found. Install via Homebrew: brew install python"
    exit 1
fi

if [ ! -d "$VENV" ]; then
    echo "First-time setup: creating virtual environment..."
    python3 -m venv "$VENV"
fi

# Install deps (quiet, idempotent)
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q pypdf tkinterdnd2

# Launch
exec "$VENV/bin/python" "$DIR/split.py"
