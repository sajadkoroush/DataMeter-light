#!/usr/bin/env python3
"""DataMeter Light — live network speed indicator.

A small always-on-top pill showing the current download/upload speed at the
top of the screen. Works instantly on GNOME Wayland by running as an XWayland
client (the keep-above hint is honored there). No root required.

Usage:
    datameter-light            # start the indicator
    pkill -f datameter-light   # stop it

Drag it with the left mouse button to move; the position is remembered.
Click the ✕ button (or press Escape) to close.
"""
import glob
import os

# Auto-resolve the XWayland display + auth cookie (changes each login).
os.environ.setdefault("DISPLAY", ":0")
if not os.environ.get("XAUTHORITY"):
    cands = sorted(
        glob.glob(f"/run/user/{os.getuid()}/.mutter-Xwaylandauth.*"),
        key=os.path.getmtime, reverse=True,
    )
    if cands:
        os.environ["XAUTHORITY"] = cands[0]
os.environ.setdefault("GDK_BACKEND", "x11")  # force XWayland so keep-above works

import time
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GLib

WIDTH, HEIGHT, TOP_Y = 300, 30, 36  # pill size and y offset (below the top bar)
POS_FILE = os.path.expanduser("~/.config/datameter-light/position.txt")

CSS = b"""
window { background: transparent; }
box#pill {
  background-color: rgba(15, 15, 22, 0.82);
  border-radius: 15px;
  border: 1px solid rgba(255, 255, 255, 0.16);
}
label#speed {
  color: #eef3ff;
  font-family: "DejaVu Sans Mono", monospace;
  font-size: 11px;
  font-weight: bold;
  padding: 5px 6px 5px 16px;
}
button#close {
  background-image: none;
  background-color: transparent;
  border: none;
  box-shadow: none;
  color: rgba(238, 243, 255, 0.5);
  font-size: 12px;
  font-weight: bold;
  padding: 4px 12px 4px 6px;
  border-radius: 0 14px 14px 0;
  min-width: 0;
  min-height: 0;
}
button#close:hover {
  background-color: rgba(255, 90, 90, 0.3);
  color: #ffb4b4;
}
"""


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def read_net():
    """Total RX/TX bytes across all non-loopback interfaces."""
    rx = tx = 0
    with open("/proc/net/dev") as f:
        for line in f.readlines()[2:]:
            iface, _, rest = line.partition(":")
            if iface.strip() == "lo":
                continue
            p = rest.split()
            if len(p) < 16:
                continue
            rx += int(p[0])
            tx += int(p[8])
    return rx, tx


def fmt(n):
    for u in ("B/s", "KB/s", "MB/s", "GB/s"):
        if n < 1024:
            return f"{n:.0f} {u}" if u == "B/s" else f"{n:.1f} {u}"
        n /= 1024.0
    return f"{n:.1f} TB/s"


class Overlay(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("datameter-light")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_keep_above(True)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_focus_on_map(False)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.set_size_request(WIDTH, HEIGHT)
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)
        self.set_app_paintable(True)
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        # Pill content: speed label + close button inside one styled box.
        self.box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.box.set_name("pill")
        self.label = Gtk.Label()
        self.label.set_name("speed")
        self.label.set_text("\u2193 0 B/s    \u2191 0 B/s")
        self.close_btn = Gtk.Button(label="\u2715")
        self.close_btn.set_name("close")
        self.close_btn.set_relief(Gtk.ReliefStyle.NONE)
        self.close_btn.set_can_focus(False)
        self.close_btn.connect("clicked", lambda *_: self.destroy())
        self.box.pack_start(self.label, True, True, 0)
        self.box.pack_end(self.close_btn, False, False, 0)
        self.add(self.box)
        self._dragging = False
        self._drag_dx = 0
        self._drag_dy = 0
        self.rx_rate = 0.0
        self.tx_rate = 0.0
        self._prev = read_net()
        self._prev_t = time.monotonic()
        self.connect("map-event", lambda *_: self.position())
        self.connect("button-press-event", self.on_button_press)
        self.connect("motion-notify-event", self.on_motion_notify)
        self.connect("button-release-event", self.on_button_release)
        self.connect("key-press-event", self.on_key)
        self.connect("destroy", Gtk.main_quit)
        GLib.timeout_add(1000, self.tick)
        self.show_all()
        self.position()
        log("overlay shown")

    def position(self):
        display = self.get_display()
        mon = display.get_primary_monitor() or display.get_monitor(0)
        if mon is None:
            return
        geo = mon.get_geometry()
        saved = self.load_pos()
        if saved is not None:
            x, y = saved
            if (geo.x <= x <= geo.x + geo.width - 20
                    and geo.y <= y <= geo.y + geo.height - 10):
                self.move(x, y)
                return
        self.move(geo.x + (geo.width - WIDTH) // 2, TOP_Y)

    def load_pos(self):
        try:
            with open(POS_FILE) as f:
                x, y = (int(v) for v in f.read().split())
            return x, y
        except Exception:  # noqa: BLE001
            return None

    def get_pos(self):
        # get_position() returns (x, y) or (ok, x, y) depending on version.
        pos = self.get_position()
        if len(pos) == 3:
            ok, x, y = pos
            return (int(x), int(y)) if ok else None
        return int(pos[0]), int(pos[1])

    def save_pos(self):
        try:
            pos = self.get_pos()
            if pos is not None:
                x, y = pos
                os.makedirs(os.path.dirname(POS_FILE), exist_ok=True)
                with open(POS_FILE, "w") as f:
                    f.write(f"{x} {y}\n")
        except Exception:  # noqa: BLE001
            pass

    def on_button_press(self, _w, event):
        if event.button != 1:
            return False
        pos = self.get_pos()
        wx, wy = pos if pos is not None else (0, 0)
        self._drag_dx = event.x_root - wx
        self._drag_dy = event.y_root - wy
        self._dragging = True
        win = self.get_window()
        if win is not None:
            try:
                Gdk.pointer_grab(
                    win, False,
                    Gdk.EventMask.POINTER_MOTION_MASK
                    | Gdk.EventMask.BUTTON_RELEASE_MASK,
                    None, None, event.time)
            except Exception as e:  # noqa: BLE001
                log(f"pointer grab failed ({e}); fallback move-drag")
                self.begin_move_drag(event.button, event.x_root,
                                     event.y_root, event.time)
        return True

    def on_motion_notify(self, _w, event):
        if self._dragging:
            self.move(event.x_root - self._drag_dx,
                      event.y_root - self._drag_dy)
        return False

    def on_button_release(self, _w, event):
        if event.button == 1 and self._dragging:
            self._dragging = False
            try:
                Gdk.pointer_ungrab(event.time)
            except Exception:  # noqa: BLE001
                pass
            self.save_pos()
            pos = self.get_pos()
            if pos is not None:
                log(f"moved to {pos[0]},{pos[1]}")
        return False

    def on_key(self, _w, event):
        if event.keyval == Gdk.KEY_Escape:
            self.destroy()
        return False

    def tick(self):
        now = time.monotonic()
        rx, tx = read_net()
        dt = now - self._prev_t
        if dt > 0:
            self.rx_rate = max(0.0, (rx - self._prev[0]) / dt)
            self.tx_rate = max(0.0, (tx - self._prev[1]) / dt)
        self._prev = (rx, tx)
        self._prev_t = now
        self.label.set_text(
            f"\u2193 {fmt(self.rx_rate)}    \u2191 {fmt(self.tx_rate)}"
        )
        return True


def main():
    try:
        Overlay()
    except Exception as e:  # noqa: BLE001
        log(f"ERROR: {e}")
        raise SystemExit(1)
    Gtk.main()


if __name__ == "__main__":
    main()