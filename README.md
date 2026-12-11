<div align="center">

**English** | [한국어](README.ko.md)

<img src="assets/icon.png" alt="OLED Blackout Icon" width="110" />

# OLED Blackout

**Ultra-lightweight pure black (`#000000`) screen utility to prevent AMOLED / OLED burn-in**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Offline First](https://img.shields.io/badge/Network-100%25%20Offline-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Tested%20on-Windows%2011-0078D6.svg)]()

Turn your display completely black with a single double-click, and wake it smoothly with a click or hotkey.

<br/>

<img src="assets/preview.gif" alt="OLED Blackout Transition Preview" width="480" />

</div>

---

## 🔒 100% Local · Offline-First

- **Zero network usage.** (No background requests, telemetry, or auto-update polling)
- Everything runs purely on local OS APIs.
- *(Your default browser is only opened when you explicitly click `Check for Updates` in the tray menu.)*

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A["Launch (Double-Click / Hotkey)"] --> B["Detect Display Bounds & Refresh Rate (Hz)"]
    I["Idle Timer Expired"] --> B
    B --> C["Pure Black (#000000) Overlay + Hide Cursor"]
    C --> D["Entry OSD Guide (1.9s)"]
    D --> E["Pure Black Screen Maintained"]
    E -->|"Mouse Click / Any Key / Ctrl+Alt+B"| F["Fade Out & Return to Tray"]
```

---

## ✨ Features & UX

| Category | Feature | Description |
| :--- | :--- | :--- |
| **Instant Toggle** | Blackout on launch | Turns screen black immediately upon double-clicking (use `--tray` to start minimized) |
| **Entry OSD** |CRT-style guide | Displays a brief glitch/scanline guide in the center before collapsing to pure black |
| **Refresh Rate Sync** | Display Hz matching | Syncs animation timing to your monitor's refresh rate (60Hz, 120Hz, 144Hz, etc.) |
| **Aspect-Safe Scaling** | Resolution independent | Scales cleanly across FHD, QHD, 4K, and ultrawide displays |
| **Global Hotkey** | Toggle anywhere | `Ctrl + Alt + B` (macOS: `Cmd + Opt + B`) |
| **Wake Modes** | Anti-accidental wake | `Any Key / Click` (ignores mouse movement) or `ESC / Double-Click` |
| **Multi-Monitor** | Flexible targeting | All monitors, primary monitor only, or a specific display |
| **Automation** | Idle timer & Autostart | Auto-blackout after 3 / 5 / 10 / 30 min idle, plus OS startup toggle |

---

## 🎮 Controls & CLI Options

### Interaction Matrix

| State | Action | Result |
| :--- | :--- | :--- |
| **Screen On** | Double-click app / Click tray / `Ctrl+Alt+B` | Instant blackout |
| **Blackout Active** | Mouse click or any key (`Default mode`) | Wake immediately |
| **Blackout Active** | `ESC` or double-click (`Strict mode`) | Wake immediately (single click ignored) |
| **Settings** | **Right-click** system tray icon | Monitor, wake mode, idle timer, autostart, GitHub info |

### CLI Options

| Flag | Description |
| :--- | :--- |
| *(none)* | Start with blackout enabled immediately (default) |
| `--tray` | Start minimized in the system tray without immediate blackout |

---

## 🖥️ Supported OS & Contributions

- ✅ **Windows 10 / 11**: Tested and verified with standalone `.exe` binary
- 🧪 **macOS / Linux**: Cross-platform implementation included, but needs real-device testing. **PRs and testing on macOS / Linux are warmly welcome!**

---

## 📁 Project Structure

| File | Role |
| :--- | :--- |
| `oled_blackout.py` | Main tray app, fade transitions, and entry OSD |
| `platform_utils.py` | Cross-platform monitor bounds, Hz detection, idle time, hotkeys, autostart |
| `generate_icon.py` | High-res multi-size `assets/icon.ico` and `assets/icon.png` generator |
| `version_info.txt` | Windows `.exe` metadata (versioning & AV false-positive reduction) |
| `tests/test_qa.py` | Automated QA tests for tray toggle and mouse click/double-click wake |
| `build.bat` | One-click Windows standalone `.exe` build script |

---

## 🚀 Download & Build from Source

1. Download the binary for your OS from [GitHub Releases](../../releases) and **double-click** to run.
2. Or build from source:

```powershell
git clone https://github.com/hongvincent/oled-blackout.git
cd oled-blackout
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt pyinstaller
.\.venv\Scripts\python generate_icon.py
.\build.bat
```

## 📄 License

MIT License
