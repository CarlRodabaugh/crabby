#!/bin/sh
# Starts the pet in the background on macOS and Linux. Uses the Python written to python.txt by the installer.
# Tk 9 draws see-through windows black on macOS, so that Python must carry Tk 8.6.
DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$(head -n 1 "$DIR/python.txt" 2>/dev/null)"
[ -x "$PY" ] || PY="$(command -v python3)"
if [ "$(uname -s)" = Linux ] && command -v setsid >/dev/null 2>&1; then
  # Linux: its own session, so it has no terminal and outlives the one Claude runs in
  setsid "$PY" "$DIR/crab_pet.py" >/dev/null 2>&1 </dev/null &
else
  nohup "$PY" "$DIR/crab_pet.py" >/dev/null 2>&1 &
fi
