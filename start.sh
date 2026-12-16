#!/bin/sh
# Heritage Style Transfer - start (Linux: ./start.sh, macOS: double-click start.command).
# First start: installs everything (needs internet, once). Later starts: opens the app directly.
# Optional: ./start.sh test | eval | webcam
cd "$(dirname "$0")" || exit 1
if [ ! -f scripts/install.py ]; then
    echo "Please extract the whole zip first, then start again from the extracted folder."
    exit 1
fi

find_python() {
    for candidate in python3.12 /opt/homebrew/bin/python3.12 /usr/local/bin/python3.12 python3; do
        if command -v "$candidate" >/dev/null 2>&1 &&
           "$candidate" -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)' 2>/dev/null; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

PY=$(find_python)
if [ -z "$PY" ] && [ "$(uname)" = "Darwin" ] && command -v brew >/dev/null 2>&1; then
    echo "Python 3.12 is needed. Installing it with Homebrew..."
    brew install python@3.12
    PY=$(find_python)
fi
if [ -z "$PY" ]; then
    echo "Python 3.12 is needed and was not found."
    if [ "$(uname)" = "Darwin" ]; then
        echo "Install it from https://www.python.org/downloads/release/python-3128/ and start again."
    else
        echo "Ubuntu/Debian: sudo apt install python3.12 python3.12-venv   (then start again)"
    fi
    exit 1
fi

"$PY" scripts/install.py || { echo "Setup did not finish. Check the internet connection and start again."; exit 1; }
venv/bin/python scripts/run.py "$@"
