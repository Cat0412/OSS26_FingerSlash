#!/bin/sh
set -e
cd "$(dirname "$0")"

# { } 안을 모두 읽은 뒤 실행하므로 git pull이 이 파일을 바꿔도 실행 중인 내용이 깨지지 않는다
{
LIB=libs/FingerReader
if ! command -v git >/dev/null 2>&1; then
    echo "Git is required: https://git-scm.com/"
    exit 1
fi
if [ "$1" = update-lib ]; then
    git submodule update --init --remote "$LIB"
    git -C "$LIB" rev-parse HEAD > "$LIB.commit"
    echo "Library moved to its latest main. Commit the new $LIB and $LIB.commit through a PR."
    exit 0
fi
if [ -e .git ]; then
    # pull이 HEAD를 옮기면 새 설치 스크립트로 한 번만 다시 시작한다. 다시 시작한 실행은 pull하지 않는다
    if [ -z "$FN_INSTALL_RESTARTED" ]; then
        OLD=$(git rev-parse HEAD)
        git pull --ff-only || echo "Warning: git pull failed (local changes or no upstream). Continuing with the current code."
        if [ "$(git rev-parse HEAD)" != "$OLD" ]; then FN_INSTALL_RESTARTED=1 exec sh ./install.sh "$@"; fi
    fi
    git submodule sync --recursive
    git submodule update --init --recursive
else
    # ZIP: .git이 없어 서브모듈 커밋을 알 수 없으므로 $LIB.commit에 적힌 커밋을 받는다
    if [ ! -f "$LIB.commit" ]; then
        echo "$LIB.commit is missing. Download the full ZIP again."
        exit 1
    fi
    PIN=$(cat "$LIB.commit")
    if [ ! -e "$LIB/.git" ] || [ "$(git -C "$LIB" rev-parse HEAD 2>/dev/null)" != "$PIN" ]; then
        rm -rf "$LIB" && git init -q "$LIB"
        if ! git -C "$LIB" fetch -q --depth 1 https://github.com/asimov-archive/OSS26_FingerReader_lib "$PIN" \
            || ! git -C "$LIB" checkout -q FETCH_HEAD; then rm -rf "$LIB"; fi
    fi
fi
if [ ! -f "$LIB/pyproject.toml" ]; then
    echo "FingerReader library is missing in $LIB. Check your network and Git, then run install.sh again."
    exit 1
fi

VERCHECK='import sys; sys.exit(not (3, 10) <= sys.version_info[:2] <= (3, 13))'
PY="$PYTHON"
if [ -z "$PY" ]; then
    for c in python3.13 python3.12 python3.11 python3.10 python3 python; do
        if command -v "$c" >/dev/null 2>&1 && "$c" -c "$VERCHECK" >/dev/null 2>&1; then PY="$c"; break; fi
    done
fi

if [ -z "$PY" ] || ! "$PY" -c "$VERCHECK" >/dev/null 2>&1; then
    echo "Python 3.10-3.13 is required (Pygame has no build for 3.14+ yet)."
    echo "Install Python 3.12 from https://www.python.org/downloads/"
    echo "or run: PYTHON=/path/to/python3 sh install.sh"
    exit 1
fi
echo "Using Python: $PY"

if [ -x .venv/bin/python ] && ! .venv/bin/python -c "$VERCHECK" >/dev/null 2>&1; then
    echo ".venv uses a Python version outside 3.10-3.13. Recreating it ..."
    rm -rf .venv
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
.venv/bin/python -m pip install -e "$LIB"
.venv/bin/python -m pip install -e "$TARGET"

echo
echo "Done. Start the game with: sh play.sh"
exit 0
}
