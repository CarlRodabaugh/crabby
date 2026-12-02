// Crabby bridge for KWin 6: tells the Crabby desktop pet where windows, panels and the pointer are, since an X11
// (XWayland) app can't see native Wayland windows. Sends a JSON snapshot over D-Bus to org.crabby.Pet when
// something changed (at most ten times a second), and once a second anyway so the pet knows the bridge is alive.
// If the pet isn't running the calls simply fail; nothing else happens.

var SERVICE = "org.crabby.Pet", PATH = "/Pet", IFACE = "org.crabby.Pet";
var last = "", lastSent = 0;

function rect(g) {
    return [Math.round(g.x), Math.round(g.y), Math.round(g.width), Math.round(g.height)];
}

function onCurrentDesktop(w) {
    if (w.onAllDesktops) return true;
    var ds = w.desktops || [];
    for (var i = 0; i < ds.length; i++) if (ds[i] === workspace.currentDesktop) return true;
    return false;
}

function snapshot() {
    var wins = [], docks = [];
    var order = workspace.stackingOrder;  // bottom to top
    for (var i = 0; i < order.length; i++) {
        var w = order[i];
        if (!w || w.deleted || w.minimized || w.hidden) continue;
        if (w.dock) {
            docks.push(rect(w.frameGeometry));
            continue;
        }
        if (!(w.normalWindow || w.dialog) || w.skipTaskbar && !w.dialog) continue;
        if (!onCurrentDesktop(w)) continue;
        // [id, x, y, width, height, pid, kind, app class, full screen]
        wins.push([String(w.internalId)].concat(rect(w.frameGeometry), [w.pid || 0, w.dialog ? "dialog" : "normal",
                                                String(w.resourceClass || ""), w.fullScreen ? 1 : 0]));
    }
    var outs = [], screens = workspace.screens || [];
    for (var j = 0; j < screens.length; j++) {
        var o = screens[j];
        outs.push({ g: rect(o.geometry), max: rect(workspace.clientArea(KWin.MaximizeArea, o, workspace.currentDesktop)),
                    scale: o.devicePixelRatio || 1 });
    }
    var c = workspace.cursorPos;
    return { v: 1, wins: wins, docks: docks, outs: outs, cur: [Math.round(c.x), Math.round(c.y)] };
}

function push() {
    var text;
    try {
        text = JSON.stringify(snapshot());
    } catch (e) {
        print("crabby: snapshot failed: " + e);
        return;
    }
    var now = Date.now();
    if (text === last && now - lastSent < 1000) return;
    last = text;
    lastSent = now;
    callDBus(SERVICE, PATH, IFACE, "Update", text.slice(0, -1) + ',"t":' + now + "}");
}

var timer = new QTimer();
timer.interval = 100;
timer.singleShot = false;
timer.timeout.connect(push);
timer.start();
push();
