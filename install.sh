#!/bin/sh
set -e
cd "$(dirname "$0")"

if [ -n "$PYTHON" ]; then
    PY="$PYTHON"
elif command -v python3 >/dev/null 2>&1; then
    PY=python3
else
    PY=python
fi

if ! "$PY" -c "import sys; sys.exit(sys.version_info < (3, 10))" >/dev/null 2>&1; then
    echo "Python 3.10 or newer was not found (tried: $PY)."
    echo "Download it from https://www.python.org/downloads/ or set PYTHON=/path/to/python3"
    exit 1
fi

if [ ! -x .venv/bin/python ]; then
    echo "Creating virtual environment in .venv ..."
    if ! "$PY" -m venv .venv; then
        echo "Could not create .venv. On Debian/Ubuntu: sudo apt install python3-venv"
        exit 1
    fi
fi

TARGET="."
case "$1" in
    [dD][eE][vV]) TARGET=".[test]" ;;
esac

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e "$TARGET"

echo
echo "Done. Start the game with: sh play.sh"
