#!/usr/bin/env python3
"""Crabby installer (Windows, macOS, Linux).

    python install.py                 install (or update) and turn on "start with Claude"
    python install.py --no-autostart  install, but only start the pet with /pet
    python install.py --uninstall     remove everything this script added

It copies the pet and the Claude mod into your Claude config folder (normally
C:\\Users\\<you>\\.claude, or ~/.claude on macOS and Linux) and adds one line to that folder's settings.json.
The settings file is backed up first. Nothing is downloaded and nothing leaves your PC.
"""
import argparse
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'crabby'


def claude_dir(arg):
    if arg:
        return os.path.abspath(arg)
    env = os.environ.get('CLAUDE_CONFIG_DIR')
    if env:
        return os.path.abspath(env)
    return os.path.join(os.path.expanduser('~'), '.claude')


def fwd(p):
    return p.replace('\\', '/')


def load_settings(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8-sig') as fh:
        text = fh.read().strip()
    return json.loads(text) if text else {}


def save_settings(path, data):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write('\n')


def backup(path):
    if os.path.exists(path):
        dst = '%s.bak-%s-%s' % (path, NAME, time.strftime('%Y%m%d%H%M%S'))
        shutil.copy2(path, dst)
        return dst
    return None


MAC = sys.platform == 'darwin'
LINUX = sys.platform.startswith('linux')
SEP = ';' if sys.platform == 'win32' else ':'   # CLAUDE_CODE_PLUGIN_DIRS is a PATH-style list


def dirs_of(env):
    return [d for d in (env.get('CLAUDE_CODE_PLUGIN_DIRS') or '').split(SEP) if d.strip()]


def same(a, b):
    a, b = os.path.expanduser(a), os.path.expanduser(b)
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def install(args):
    if sys.platform != 'win32' and not MAC and not LINUX:
        sys.exit('Crabby only runs on Windows, macOS and Linux for now.')
    if LINUX:
        linux_checks()
    try:
        import tkinter
    except Exception:
        if LINUX:
            sys.exit('This Python has no tkinter. Install it with your package manager, then run this again:\n'
                     '  Debian / Ubuntu / Mint:  sudo apt install python3-tk\n'
                     '  Fedora / RHEL:           sudo dnf install python3-tkinter\n'
                     '  Arch / Manjaro:          sudo pacman -S tk\n'
                     '  openSUSE:                sudo zypper install python3-tk')
        sys.exit('This Python has no tkinter. Install Python from python.org (the normal installer includes tkinter) and run this again.')
    if MAC and tkinter.TkVersion >= 9:
        sys.exit('This Python carries Tk %s, which draws see-through windows black on macOS. Run the installer with a Python '
                 'that carries Tk 8.6, for example:  uv python install 3.11.9  then  "$(uv python find 3.11.9)" install.py' % tkinter.TkVersion)
    if LINUX:
        linux_tk_probe()

    base = claude_dir(args.claude_dir)
    pet_dir = os.path.join(base, NAME)
    mod_dir = os.path.join(base, 'mods', NAME)
    os.makedirs(pet_dir, exist_ok=True)

    for f in ('crab_pet.py', 'sprites.json', 'start.sh' if (MAC or LINUX) else 'start.vbs'):
        shutil.copy2(os.path.join(HERE, 'pet', f), os.path.join(pet_dir, f))

    if MAC or LINUX:
        with open(os.path.join(pet_dir, 'python.txt'), 'w', encoding='utf-8') as fh:
            fh.write(sys.executable + '\n')
    else:
        pyw = os.path.join(os.path.dirname(sys.executable), 'pythonw.exe')
        with open(os.path.join(pet_dir, 'pythonw.txt'), 'w', encoding='utf-8') as fh:
            fh.write((pyw if os.path.exists(pyw) else '') + '\n')

    if os.path.isdir(mod_dir):
        shutil.rmtree(mod_dir)
    shutil.copytree(os.path.join(HERE, 'mod'), mod_dir)

    settings_path = os.path.join(base, 'settings.json')
    bak = backup(settings_path)
    data = load_settings(settings_path)
    env = data.setdefault('env', {})
    dirs = dirs_of(env)
    if not any(same(d, mod_dir) for d in dirs):
        dirs.append(fwd(mod_dir))
    env['CLAUDE_CODE_PLUGIN_DIRS'] = SEP.join(dirs)
    opts = data.setdefault('pluginConfigs', {}).setdefault(NAME, {}).setdefault('options', {})
    opts['autoStart'] = not args.no_autostart
    save_settings(settings_path, data)
    bridge = kde_bridge_install() if LINUX and is_kde() else None

    print('Crabby installed.')
    print('  pet:  ' + pet_dir)
    print('  mod:  ' + mod_dir)
    if bridge:
        print('  KWin script: ' + bridge)
    print('  settings updated: ' + settings_path + (' (backup: %s)' % os.path.basename(bak) if bak else ''))
    print('Now start a NEW Claude chat. The crab appears by itself' + ('' if not args.no_autostart else ' after you type /pet') + '.')
    print('Stop it any time with /pet.')


def linux_checks():
    """The crab draws see-through windows with X11 (or XWayland under a Wayland desktop). Stop early when that cannot work."""
    import ctypes.util
    if not os.environ.get('DISPLAY'):
        if os.environ.get('WAYLAND_DISPLAY'):
            sys.exit('This is a Wayland session without XWayland (DISPLAY is not set). Crabby needs X11 or XWayland to draw\n'
                     'see-through windows. Turn XWayland on, or log in to an X11 session, and run this again.')
        sys.exit('No graphical session found (DISPLAY is not set). Run the installer from a terminal inside your desktop,\n'
                 'not over SSH, so the crab has a screen to walk on.')
    if not ctypes.util.find_library('Xext'):
        print('Warning: libXext was not found, so the crab will show inside a pink box instead of on its own.\n'
              '  Debian / Ubuntu: sudo apt install libxext6    Fedora: sudo dnf install libXext    Arch: sudo pacman -S libxext')


# Builds labels, a menu and a cursor, the way the pet does, in a separate process: a broken Tk takes that process down, not this one.
TK_PROBE = ("import tkinter as tk\nr = tk.Tk()\nr.withdraw()\nt = tk.Toplevel(r)\ntk.Label(t, text='crab').pack()\n"
            "tk.Canvas(t, cursor='hand2').pack()\nm = tk.Menu(t, tearoff=0)\nm.add_command(label='crab')\nr.update()\nr.destroy()\n")


def linux_tk_probe():
    """Some Pythons carry a Tk with its own copy of Xlib built in (older uv / python-build-standalone builds with Tk 8.6).
    When it makes a cursor or a bitmap, that Xlib loads the system's libXcursor, which runs the system's Xlib on Tk's
    connection, and the process aborts ("[xcb] Unknown sequence number"). No Tk option avoids it, so check before installing."""
    import subprocess
    try:
        p = subprocess.run([sys.executable, '-c', TK_PROBE], capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        print('Warning: the Tk check did not finish in 30 seconds; installing anyway. If the crab never shows, see pet.log.')
        return
    if p.returncode == 0:
        return
    err = (p.stderr or '').strip().splitlines()
    sys.exit('This Python\'s Tk crashes on this desktop, so the crab could not start:\n  %s\n'
             'Older uv Python builds (Tk 8.6 with Xlib built in) do this. Use a newer one, or your distribution\'s python3-tk:\n'
             '  uv python install 3.11.18   then   "$(uv python find 3.11.18)" install.py'
             % (err[-1] if err else 'exit code %s' % p.returncode))


def uninstall(args):
    base = claude_dir(args.claude_dir)
    pet_dir = os.path.join(base, NAME)
    mod_dir = os.path.join(base, 'mods', NAME)
    if os.path.isdir(pet_dir):
        try:
            with open(os.path.join(pet_dir, 'quit'), 'w') as fh:
                fh.write('1')
            time.sleep(4)
        except OSError:
            pass
    settings_path = os.path.join(base, 'settings.json')
    if os.path.exists(settings_path):
        backup(settings_path)
        data = load_settings(settings_path)
        env = data.get('env', {})
        if isinstance(env, dict) and 'CLAUDE_CODE_PLUGIN_DIRS' in env:
            keep = [d for d in dirs_of(env) if not same(d, mod_dir)]
            if keep:
                env['CLAUDE_CODE_PLUGIN_DIRS'] = SEP.join(keep)
            else:
                del env['CLAUDE_CODE_PLUGIN_DIRS']
            if not env:
                data.pop('env', None)
        cfg = data.get('pluginConfigs', {})
        if isinstance(cfg, dict):
            cfg.pop(NAME, None)
            if not cfg:
                data.pop('pluginConfigs', None)
        save_settings(settings_path, data)
    for d in (mod_dir, pet_dir):
        shutil.rmtree(d, ignore_errors=True)
    if LINUX:
        kde_bridge_uninstall()
    print('Crabby removed. Your settings backup is next to settings.json.')


# KDE Plasma on Wayland: an X11 app can't see native Wayland windows, panels or the pointer over them, so a small KWin
# script tells the pet (kwin/contents/code/main.js). Per user, no root: a copy under ~/.local/share/kwin/scripts and
# one line in ~/.config/kwinrc.
KWIN_ID = 'crabby'


def is_kde():
    return 'KDE' in os.environ.get('XDG_CURRENT_DESKTOP', '').upper().split(':')


def kwin_script_dir():
    data = os.environ.get('XDG_DATA_HOME') or os.path.join(os.path.expanduser('~'), '.local', 'share')
    return os.path.join(data, 'kwin', 'scripts', KWIN_ID)


def _run(*cmd):
    import subprocess
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=15).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _kwin_reload():
    """Ask KWin to read kwinrc again, which starts or stops the script. False when no tool for it is installed."""
    for cmd in (('qdbus6', 'org.kde.KWin', '/KWin', 'reconfigure'), ('qdbus', 'org.kde.KWin', '/KWin', 'reconfigure'),
                ('dbus-send', '--session', '--type=method_call', '--dest=org.kde.KWin', '/KWin', 'org.kde.KWin.reconfigure'),
                ('gdbus', 'call', '--session', '--dest', 'org.kde.KWin', '--object-path', '/KWin',
                 '--method', 'org.kde.KWin.reconfigure')):
        if shutil.which(cmd[0]) and _run(*cmd):
            return True
    return False


def _kwin_set_enabled(on):
    for tool in ('kwriteconfig6', 'kwriteconfig5'):
        if shutil.which(tool):
            args = ['--file', 'kwinrc', '--group', 'Plugins', '--key', KWIN_ID + 'Enabled']
            return _run(tool, *(args + (['true'] if on else ['--delete'])))
    return False


def kde_bridge_install():
    """Copy the KWin script and turn it on. Returns where it went, or None (with what to do) if it could not be."""
    dst = kwin_script_dir()
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(HERE, 'kwin'), dst)
    if not _kwin_set_enabled(True):
        print('Note: kwriteconfig6 was not found, so the KWin script is copied but not turned on. Turn on "Crabby bridge"\n'
              '  in System Settings > Window Management > KWin Scripts. Until then the crab only sees X11 windows.')
        return None
    if not _kwin_reload():
        print('Note: KWin could not be asked to reload; the KWin script starts at your next login.')
    return dst


def kde_bridge_uninstall():
    dst = kwin_script_dir()
    if not os.path.isdir(dst):
        return
    _kwin_set_enabled(False)
    shutil.rmtree(dst, ignore_errors=True)
    _kwin_reload()
    for tool in ('qdbus6', 'qdbus'):  # also stop it in this session, if KWin still runs it
        if shutil.which(tool) and _run(tool, 'org.kde.KWin', '/Scripting', 'org.kde.kwin.Scripting.unloadScript', KWIN_ID):
            break


def main():
    ap = argparse.ArgumentParser(description='Install or remove Crabby.')
    ap.add_argument('--uninstall', action='store_true')
    ap.add_argument('--no-autostart', action='store_true', help='do not start the pet with Claude; use /pet instead')
    ap.add_argument('--claude-dir', help='Claude config folder (default: CLAUDE_CONFIG_DIR or ~/.claude)')
    args = ap.parse_args()
    (uninstall if args.uninstall else install)(args)


if __name__ == '__main__':
    main()
