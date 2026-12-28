# 📶 DataMeter Light

**Live network speed indicator — top of screen, always-on-top, no root needed**

A lightweight, minimal tool for Ubuntu/GNOME that shows your **real-time**
download and upload speed as a small pill at the top of the screen. No system
packages, no root — it only uses Python and GTK3, which are already present on
Ubuntu.

```
┌────────────────────────────────┐
│  ↓ 1.2 MB/s   ↑ 345.0 KB/s  ✕ │
└────────────────────────────────┘
```

## ✨ Features

- ⏱ **Updates every second** — download ↓ and upload ↑ in B/s, KB/s, MB/s …
- 📌 **Always-on-top** — stays above all windows
- 🖱 **Drag with mouse** — hold left-click and move it anywhere; **position is remembered**
- ✕ **Close button** — styled to match the pill (hover: soft red)
- ⌨️ **Escape** key closes it too
- 🪶 **Lightweight** — a single Python script, no extra dependencies
- 🔒 **No root** — fully user-level (`~/.local/bin`)
- 🌐 **Wayland & X11** — works on GNOME Wayland by running as an XWayland client
- 🔍 **No logout required** — appears immediately after install

## 🚀 Install

```bash
cd DataMeter-light
./install.sh               # install to ~/.local/bin/datameter-light
./install.sh --autostart   # + auto-start on every login
```

> If `./install.sh` says "Permission denied" (e.g. on an NTFS drive),
> run it with `bash install.sh` instead.

Then start:

```bash
datameter-light &
```

## 🎮 Usage

| Action | How |
|---|---|
| Move | Drag with mouse (hold left button) |
| Close | Click ✕ or press `Escape` |
| Stop from terminal | `pkill -f datameter-light` |
| Start again | `datameter-light &` |

## ⚙️ Configuration

- **Window position:** saved automatically to `~/.config/datameter-light/position.txt`
  after dragging. Delete that file to go back to the default (top center).
- **Size & default position:** constants at the top of `datameter_light.py` —
  `WIDTH`, `HEIGHT`, `TOP_Y` (distance from the top edge).
- **Colors & font:** the `CSS` block in the same file (background, border,
  text color, hover color of the close button).

## 🔧 How it works

1. Reads the real RX/TX counters from `/proc/net/dev` (sum of all interfaces
   except `lo`)
2. Every second: `speed = byte delta ÷ time delta`, formatted by magnitude
   (B/s → TB/s)
3. The window is drawn with GTK3 on **XWayland** — that's why the `keep-above`
   hint is honored by Mutter even in GNOME Wayland sessions
4. `DISPLAY` and `XAUTHORITY` are auto-detected at every login (the XWayland
   auth cookie changes each login — the script finds it itself)

## 🩺 Troubleshooting

| Problem | Solution |
|---|---|
| Window didn't appear | Run from a terminal to see the error: `datameter-light` |
| Position is off (resolution changed) | Delete `~/.config/datameter-light/position.txt` |
| Two instances running | `pkill -f datameter-light`, then start again |
| Doesn't auto-start after reboot | Run `./install.sh --autostart` |

## 🗑 Uninstall

```bash
./uninstall.sh
```

Removes the binary, the autostart entry, and the saved window position.

## 📁 Project structure

```
DataMeter-light/
├── README.md           # this file
├── LICENSE             # MIT
├── datameter_light.py  # main source (the indicator script)
├── install.sh          # user-level install (+ --autostart option)
└── uninstall.sh        # complete removal
```

## 💡 Note

If you'd rather have the indicator **integrated into the GNOME top bar
itself**, the **Topbar Network** extension (compatible with GNOME Shell 50)
is a good option — but enabling it requires one log out/in. DataMeter Light
is the *immediate*, logout-free alternative, and you can run both at the
same time.

## 📄 License

MIT — see [LICENSE](LICENSE).

---

*Built with Python 3 + GTK3.*