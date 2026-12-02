# Changelog

Changes in this fork (CarlRodabaugh/crabby), newest first.

## 2026-12-02

- **Linux: tested on a real desktop (KDE Plasma 6 on Wayland), with a KWin bridge.** Under XWayland, KWin showed a shaped window's whole unshaped rectangle (a pink box) while it moved, so on Wayland the crab is now drawn into a 32-bit window with real transparency: Tk draws on a hidden window, and each frame is read back through XComposite, the key colour made transparent, and put in the visible window. Clicks still pass through the empty parts. On KDE Plasma, `install.py` adds a small KWin script (`kwin/`) that sends the pet where windows, panels and the pointer are over D-Bus, since an X11 app can't see native Wayland windows. With it the crab climbs and lands on native windows, stands on the visible top of a floating panel, and follows the pointer anywhere. It handles display scaling when every monitor uses the same scale, and falls back to the X11 view otherwise or when the script goes quiet. The pet's D-Bus listener is plain Python, with no extra packages. Also: the right-click menu closes by itself shortly after the pointer leaves it (Wayland clicks never reach X, so it couldn't see a click elsewhere); hover cards are cut to their exact pixels (no stray pink pixel); and `install.py` checks that Tk can draw before installing, since older uv Python builds (3.11.9) crash on Linux (3.11.18 works). Tested on KDE Plasma 6.8 (Wayland, 100% and 150% scaling) and in a plain X11 server. Not tested on GNOME.

## 2026-12-01

- **New: Linux support (X11, and XWayland on Wayland desktops).** Tk on X11 has no see-through colour, so the pet cuts each crab's window to the crab's own pixels with the X11 SHAPE extension (through `ctypes`, no extra packages): the desktop shows around it, clicks there go to the window behind, and the shape follows every frame. The crab's symbols (?, !, hearts, sparkles, z's) are drawn as pixel art on Linux so the shape can follow them exactly. The crab stands on top of a bottom panel (from `_NET_WORKAREA`, GNOME's per-monitor work areas, or a visible dock window), finds monitors through Xinerama, climbs app windows (`_NET_CLIENT_LIST_STACKING` plus frame extents), and stays above app windows without taking focus. *Run from the pointer* and *Get out of the way when I type* stay macOS-only. Without libXext the crab shows in a box, and the log says why; with no X display (pure Wayland without XWayland) the pet exits with a clear line in `pet.log`, and the installer stops with the same advice. `install.py` handles Linux (it checks for tkinter and names the package to install for apt, dnf and pacman), and `start.sh` starts the pet in its own session there. Tested in a virtual X server (Xvfb with Openbox and a tint2 panel on Debian 12, arm64, one and two screens). Not yet tested on a real GNOME or KDE desktop, under XWayland, on real multi-monitor hardware, or with Claude starting it end to end.
- **New (off by default): a frantic usage mood.** Options → *When plan usage is high* now offers *Get frantic*, *Get tired, then collapse* (the original, still the default) and *Ignore it*, saved as `usage_mood` in `settings.json`. A frantic crab starts sweating at 60% of the 5-hour limit and speeds up as usage climbs: about 2.5x at 80%, 4x at 100% and up to 7x at 150%, with shorter pauses and faster legs. It never goes to bed while frantic, and it gets X eyes at 100% but keeps scrambling instead of stopping, since team plans can keep working past 100%. Frantic crabs don't hop.

## 2026-11-27

- **New (macOS, off by default): run from the pointer.** Turn on *Run from the pointer* in Options and a roaming crab always scuttles away when the pointer gets close. Hold ⌥ Option to grab or click it. It stays macOS-only because Option-to-grab is the only way to catch it.
- **New (macOS, off by default): get out of the way when I type.** Turn on *Get out of the way when I type* in Options and a crab sitting on the text box you're typing in moves aside, or fades out if there's no room. It finds the text cursor through macOS Accessibility, so the first use asks for that permission.

## 2026-11-19

- **Fixed (macOS): new crabs no longer steal keyboard focus.** Tk asks macOS to activate the app every time it shows a window, so a crab spawning for a new chat (or a hover card opening) pulled focus away from whatever you were typing in. The pet now lets that activation through only while a mouse button is held: clicking, dragging and right-click menus work as before, and a crab that simply appears leaves your focus alone.
- **New: crabs arrive and leave in a puff of smoke.** A new chat's crab (or a subagent's helper) steps out of the same puff and sparkles used for an outfit change, holding still until the smoke clears. When a chat closes or a subagent finishes, its crab vanishes into the puff instead of blinking out. Both take 1.1 seconds. Resizing from the menu rebuilds the crabs without a puff, and a crab you're dragging, or one that leaves while the pet is hidden, still goes at once.

## 2026-11-18

- **New: window climbing (macOS), pointer play, more tool props, and saved settings** (speed, options menu, `settings.json`).
- **New: macOS support.**
