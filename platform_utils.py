import os
import platform
import subprocess
import sys
import time
from typing import Callable, List, Tuple

SYSTEM = platform.system()  # "Windows", "Darwin", "Linux"

# Enable Per-Monitor DPI awareness on Windows
if SYSTEM == "Windows":
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def get_config_dir() -> str:
    if SYSTEM == "Windows":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
        return os.path.join(base, "OLEDBlackout")
    if SYSTEM == "Darwin":
        return os.path.expanduser("~/Library/Application Support/OLEDBlackout")
    base = os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))
    return os.path.join(base, "oled-blackout")


def get_monitors(tk_root=None) -> List[Tuple[int, int, int, int, bool]]:
    """Return list of (x, y, width, height, is_primary) across Windows, macOS, and Linux."""
    if SYSTEM == "Windows":
        import ctypes
        import ctypes.wintypes as wintypes

        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]

        class MONITORINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD),
                ("rcMonitor", RECT),
                ("rcWork", RECT),
                ("dwFlags", wintypes.DWORD),
            ]

        MONITORENUMPROC = ctypes.WINFUNCTYPE(
            wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(RECT), wintypes.LPARAM
        )
        monitors: List[Tuple[int, int, int, int, bool]] = []
        user32 = ctypes.windll.user32

        def _callback(hMonitor, hdcMonitor, lprcMonitor, dwData):
            info = MONITORINFO()
            info.cbSize = ctypes.sizeof(MONITORINFO)
            if user32.GetMonitorInfoW(hMonitor, ctypes.byref(info)):
                r = info.rcMonitor
                monitors.append((r.left, r.top, r.right - r.left, r.bottom - r.top, bool(info.dwFlags & 1)))
            return True

        user32.EnumDisplayMonitors(0, 0, MONITORENUMPROC(_callback), 0)
        if monitors:
            monitors.sort(key=lambda m: not m[4])
            return monitors

    if tk_root is not None:
        return [(0, 0, tk_root.winfo_screenwidth(), tk_root.winfo_screenheight(), True)]

    return [(0, 0, 1920, 1080, True)]


def get_refresh_rate() -> int:
    """Return primary display refresh rate in Hz (fallback 60Hz)."""
    if SYSTEM == "Windows":
        import ctypes
        import ctypes.wintypes as wintypes

        class DEVMODEW(ctypes.Structure):
            _fields_ = [
                ("dmDeviceName", wintypes.WCHAR * 32),
                ("dmSpecVersion", wintypes.WORD),
                ("dmDriverVersion", wintypes.WORD),
                ("dmSize", wintypes.WORD),
                ("dmDriverExtra", wintypes.WORD),
                ("dmFields", wintypes.DWORD),
                ("dmPositionX", ctypes.c_long),
                ("dmPositionY", ctypes.c_long),
                ("dmDisplayOrientation", wintypes.DWORD),
                ("dmDisplayFixedOutput", wintypes.DWORD),
                ("dmColor", ctypes.c_short),
                ("dmDuplex", ctypes.c_short),
                ("dmYResolution", ctypes.c_short),
                ("dmTTOption", ctypes.c_short),
                ("dmCollate", ctypes.c_short),
                ("dmFormName", wintypes.WCHAR * 32),
                ("dmLogPixels", wintypes.WORD),
                ("dmBitsPerPel", wintypes.DWORD),
                ("dmPelsWidth", wintypes.DWORD),
                ("dmPelsHeight", wintypes.DWORD),
                ("dmDisplayFlags", wintypes.DWORD),
                ("dmDisplayFrequency", wintypes.DWORD),
            ]

        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(DEVMODEW)
        if ctypes.windll.user32.EnumDisplaySettingsW(None, -1, ctypes.byref(dm)):
            if 30 <= dm.dmDisplayFrequency <= 500:
                return int(dm.dmDisplayFrequency)
    return 60


def get_idle_seconds() -> float:
    """Return seconds elapsed since last user input."""
    if SYSTEM == "Windows":
        import ctypes
        import ctypes.wintypes as wintypes

        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii)):
            millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
            return max(0.0, millis / 1000.0)
        return 0.0

    if SYSTEM == "Darwin":
        try:
            out = subprocess.check_output(
                ["ioreg", "-c", "IOHIDSystem"], text=True, stderr=subprocess.DEVNULL
            )
            for line in out.splitlines():
                if "HIDIdleTime" in line:
                    ns = int(line.split("=")[-1].strip())
                    return ns / 1_000_000_000.0
        except Exception:
            pass
        return 0.0

    # Linux (X11 xprintidle if available)
    try:
        out = subprocess.check_output(["xprintidle"], text=True, stderr=subprocess.DEVNULL)
        return int(out.strip()) / 1000.0
    except Exception:
        return 0.0


class GlobalHotkeyListener:
    """Cross-platform global hotkey listener using pynput (Ctrl+Alt+B)."""

    def __init__(self, callback: Callable[[], None]):
        self._callback = callback
        self._listener = None

    def start(self) -> None:
        try:
            from pynput import keyboard

            combo = "<cmd>+<alt>+b" if SYSTEM == "Darwin" else "<ctrl>+<alt>+b"
            self._listener = keyboard.GlobalHotKeys({combo: self._callback})
            self._listener.daemon = True
            self._listener.start()
        except Exception:
            self._listener = None

    def stop(self) -> None:
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass


def _get_launch_args() -> List[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable]
    script = os.path.abspath(os.path.join(os.path.dirname(__file__), "oled_blackout.py"))
    if SYSTEM == "Windows":
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        exe = pythonw if os.path.exists(pythonw) else sys.executable
        return [exe, script]
    return [sys.executable, script]


def is_autostart_enabled() -> bool:
    if SYSTEM == "Windows":
        import winreg
        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_READ
            ) as key:
                winreg.QueryValueEx(key, "OLEDBlackout")
                return True
        except OSError:
            return False
    if SYSTEM == "Darwin":
        return os.path.exists(os.path.expanduser("~/Library/LaunchAgents/com.oledblackout.app.plist"))
    return os.path.exists(os.path.expanduser("~/.config/autostart/oled-blackout.desktop"))


def set_autostart(enabled: bool) -> None:
    args = _get_launch_args()
    if SYSTEM == "Windows":
        import winreg
        cmd = " ".join(f'"{a}"' for a in args)
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE
        ) as key:
            if enabled:
                winreg.SetValueEx(key, "OLEDBlackout", 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, "OLEDBlackout")
                except FileNotFoundError:
                    pass
    elif SYSTEM == "Darwin":
        plist_path = os.path.expanduser("~/Library/LaunchAgents/com.oledblackout.app.plist")
        if enabled:
            os.makedirs(os.path.dirname(plist_path), exist_ok=True)
            args_xml = "\n".join(f"        <string>{a}</string>" for a in args)
            plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.oledblackout.app</string>
    <key>ProgramArguments</key>
    <array>
{args_xml}
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
"""
            with open(plist_path, "w", encoding="utf-8") as f:
                f.write(plist)
        elif os.path.exists(plist_path):
            os.remove(plist_path)
    else:
        desktop_path = os.path.expanduser("~/.config/autostart/oled-blackout.desktop")
        if enabled:
            os.makedirs(os.path.dirname(desktop_path), exist_ok=True)
            cmd = " ".join(f'"{a}"' for a in args)
            content = f"""[Desktop Entry]
Type=Application
Name=OLED Blackout
Exec={cmd}
X-GNOME-Autostart-enabled=true
"""
            with open(desktop_path, "w", encoding="utf-8") as f:
                f.write(content)
        elif os.path.exists(desktop_path):
            os.remove(desktop_path)
