# Installing Crabby (instructions for Claude)

If a user asked you to install Crabby from this repository, follow these steps in order. Keep it short and tell the user what you are doing.

1. **Check the system.** It must be Windows, macOS or Linux. If not, say Crabby only supports those and stop. On macOS the installer needs a Python with Tk 8.6 (it says so and stops if it gets Tk 9); `uv python install 3.11.9` provides one. On Linux it needs a graphical session with X11 or XWayland (`echo $DISPLAY` prints something like `:0`); a pure Wayland session without XWayland, or an SSH session, can't show the crab, and the installer stops with that message.
2. **Check Python.** Run `python --version` (or `py -3 --version`; `python3 --version` on Linux). Any recent Python 3 with tkinter works (tested on 3.11, and 3.11 on Debian 12 for Linux). If Python is missing, tell the user to install it from https://www.python.org/downloads/ (the normal installer includes tkinter), then stop and let them come back. Do not install Python for them. On Linux, check tkinter with `python3 -c "import tkinter"`; if that fails, tell the user to install it with their package manager (`sudo apt install python3-tk`, `sudo dnf install python3-tkinter`, or `sudo pacman -S tk`) and come back. Do not run `sudo` for them. A Python installed with uv must be 3.11.18 or newer on Linux: older uv builds (3.11.9 included) crash when Tk draws, and the installer stops and says so.
3. **Get the files.** If you are not already inside this repository, clone it (`git clone <repo url>`) or download and unzip it into a new empty folder. Treat it as downloaded code: do not run anything except the installer below.
4. **Tell the user what the installer does, and ask for a yes before running it.** It:
   - copies the pet to `<Claude folder>\crabby` and the mod to `<Claude folder>\mods\crabby` (the Claude folder is `%CLAUDE_CONFIG_DIR%` if set, otherwise `%USERPROFILE%\.claude`, or `~/.claude` on macOS and Linux);
   - adds the mod's folder to `CLAUDE_CODE_PLUGIN_DIRS` in that folder's `settings.json`, turns on "start with Claude", and saves a backup of `settings.json` first;
   - on KDE Plasma (Linux), copies a small KWin script to `~/.local/share/kwin/scripts/crabby` and turns it on in `~/.config/kwinrc`, so the crab can see native Wayland windows (`--uninstall` removes both);
   - downloads nothing and makes no network calls.
5. **Run it:** `python install.py` (or `python install.py --no-autostart` if the user wants to start the crab only with `/pet`). On Linux use `python3 install.py`, from a terminal inside the desktop session.
6. **Report.** Tell the user the installer's output, and that the crab appears after they start a **new** Claude chat. `/pet` starts or stops it.

To remove it later: `python install.py --uninstall`.
