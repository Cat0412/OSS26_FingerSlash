#!/bin/sh
cd "$(dirname "$0")" || exit 1

if [ ! -x .venv/bin/python ]; then
    echo "The game is not installed yet. Run: sh install.sh"
    exit 1
fi

exec .venv/bin/python main.py --input mouse "$@"
