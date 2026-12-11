import argparse
import json
import os
import queue
import sys
import threading
import time
import tkinter as tk
import webbrowser
from typing import Any, Dict, List

import pystray
from PIL import Image

from generate_icon import make_app_icon
from platform_utils import (
    SYSTEM,
    GlobalHotkeyListener,
    get_config_dir,
    get_idle_seconds,
    get_monitors,
    get_refresh_rate,
    is_autostart_enabled,
    set_autostart,
)

APP_NAME = "OLED Blackout"
APP_VERSION = "1.0.0"
GITHUB_REPO_URL = "https://github.com/hongvincent/oled-blackout"
GITHUB_RELEASES_URL = f"{GITHUB_REPO_URL}/releases"
CONFIG_DIR = get_config_dir()
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")

DEFAULT_CONFIG: Dict[str, Any] = {
    "dismiss_mode": "any",  # "any" (key or click) | "esc_dblclick"
    "monitor_mode": "all",  # "all" | "primary" | int (index)
    "idle_minutes": 0,      # 0 = off, else minutes
}


def load_config() -> Dict[str, Any]:
    cfg = DEFAULT_CONFIG.copy()
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                cfg.update(data)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass
    return cfg


def save_config(cfg: Dict[str, Any]) -> None:
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except OSError:
        pass


def create_tray_icon(active: bool = False) -> Image.Image:
    """Generate a crisp 64x64 tray icon matching the app icon."""
    return make_app_icon(size=64, active=active)


class OLEDBlackoutApp:
    def __init__(self, start_blackout: bool = False) -> None:
        self.config = load_config()
        self.is_blackout = False
        self.is_animating = False
        self.windows: List[tk.Toplevel] = []
        self.cmd_queue: queue.Queue[str] = queue.Queue()
        self.frame_ms = max(4, round(1000 / get_refresh_rate()))

        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(APP_NAME)

        self.hotkey = GlobalHotkeyListener(lambda: self.cmd_queue.put("toggle"))
        self.hotkey.start()

        self.tray_icon = pystray.Icon(
            APP_NAME,
            create_tray_icon(active=False),
            f"{APP_NAME} (Ctrl+Alt+B)",
            menu=self._build_menu(),
        )
        self.tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        self.tray_thread.start()

        self.root.after(50, self._process_queue)
        self.root.after(1000, self._check_idle)

        if start_blackout:
            self.root.after(100, lambda: self.cmd_queue.put("show"))

    def _build_menu(self) -> pystray.Menu:
        monitors = get_monitors(self.root)

        def set_dismiss(mode: str):
            def _inner(icon, item):
                self.config["dismiss_mode"] = mode
                save_config(self.config)
                self._refresh_menu()
            return _inner

        def set_monitor(mode: Any):
            def _inner(icon, item):
                self.config["monitor_mode"] = mode
                save_config(self.config)
                self._refresh_menu()
            return _inner

        def set_idle(minutes: int):
            def _inner(icon, item):
                self.config["idle_minutes"] = minutes
                save_config(self.config)
                self._refresh_menu()
            return _inner

        def toggle_autostart(icon, item):
            set_autostart(not is_autostart_enabled())
            self._refresh_menu()

        monitor_items = [
            pystray.MenuItem(
                "전체 모니터",
                set_monitor("all"),
                checked=lambda item: self.config["monitor_mode"] == "all",
                radio=True,
            ),
            pystray.MenuItem(
                "주 모니터만",
                set_monitor("primary"),
                checked=lambda item: self.config["monitor_mode"] == "primary",
                radio=True,
            ),
        ]
        if len(monitors) > 1:
            for idx, (x, y, w, h, is_pri) in enumerate(monitors):
                label = f"모니터 {idx + 1} ({w}x{h})" + (" [주]" if is_pri else "")
                monitor_items.append(
                    pystray.MenuItem(
                        label,
                        set_monitor(idx),
                        checked=lambda item, i=idx: self.config["monitor_mode"] == i,
                        radio=True,
                    )
                )

        idle_options = [(0, "사용 안 함"), (3, "3분 후"), (5, "5분 후"), (10, "10분 후"), (30, "30분 후")]
        idle_items = [
            pystray.MenuItem(
                label,
                set_idle(mins),
                checked=lambda item, m=mins: self.config["idle_minutes"] == m,
                radio=True,
            )
            for mins, label in idle_options
        ]

        hotkey_hint = "Cmd+Opt+B" if SYSTEM == "Darwin" else "Ctrl+Alt+B"
        toggle_label = "화면 켜기 (해제)" if self.is_blackout else f"화면 끄기 ({hotkey_hint})"

        return pystray.Menu(
            pystray.MenuItem(
                toggle_label,
                lambda icon, item: self.cmd_queue.put("toggle"),
                default=True,
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("모니터 선택", pystray.Menu(*monitor_items)),
            pystray.MenuItem(
                "해제 방식",
                pystray.Menu(
                    pystray.MenuItem(
                        "아무 키 / 클릭으로 해제",
                        set_dismiss("any"),
                        checked=lambda item: self.config["dismiss_mode"] == "any",
                        radio=True,
                    ),
                    pystray.MenuItem(
                        "ESC 또는 더블클릭으로 해제",
                        set_dismiss("esc_dblclick"),
                        checked=lambda item: self.config["dismiss_mode"] == "esc_dblclick",
                        radio=True,
                    ),
                ),
            ),
            pystray.MenuItem("자리 비움 자동 끄기", pystray.Menu(*idle_items)),
            pystray.MenuItem(
                "Windows 시작 시 자동 실행",
                toggle_autostart,
                checked=lambda item: is_autostart_enabled(),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                f"정보: {APP_NAME} v{APP_VERSION} (오프라인)",
                lambda icon, item: webbrowser.open(GITHUB_REPO_URL),
            ),
            pystray.MenuItem(
                "업데이트 확인 (GitHub Releases)",
                lambda icon, item: webbrowser.open(GITHUB_RELEASES_URL),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("종료", lambda icon, item: self.cmd_queue.put("quit")),
        )

    def _refresh_menu(self) -> None:
        self.tray_icon.icon = create_tray_icon(active=self.is_blackout)
        self.tray_icon.menu = self._build_menu()
        self.tray_icon.update_menu()

    def _process_queue(self) -> None:
        try:
            while True:
                cmd = self.cmd_queue.get_nowait()
                if cmd == "toggle":
                    if self.is_blackout:
                        self.hide_blackout()
                    else:
                        self.show_blackout()
                elif cmd == "show":
                    self.show_blackout()
                elif cmd == "hide":
                    self.hide_blackout()
                elif cmd == "quit":
                    self.quit()
                    return
        except queue.Empty:
            pass
        self.root.after(50, self._process_queue)

    def _check_idle(self) -> None:
        idle_mins = self.config.get("idle_minutes", 0)
        if idle_mins > 0 and not self.is_blackout and not self.is_animating:
            if get_idle_seconds() >= idle_mins * 60:
                self.show_blackout()
        self.root.after(1000, self._check_idle)

    def _get_target_monitors(self):
        monitors = get_monitors(self.root)
        mode = self.config.get("monitor_mode", "all")
        if mode == "primary":
            return [m for m in monitors if m[4]] or [monitors[0]]
        if isinstance(mode, int) and 0 <= mode < len(monitors):
            return [monitors[mode]]
        return monitors

    def show_blackout(self) -> None:
        if self.is_blackout or self.is_animating:
            return
        self.is_animating = True
        self.is_blackout = True
        self._refresh_menu()

        targets = self._get_target_monitors()
        self.windows = []

        for x, y, w, h, _ in targets:
            win = tk.Toplevel(self.root)
            win.overrideredirect(True)
            win.geometry(f"{w}x{h}+{x}+{y}")
            win.configure(bg="#000000", cursor="none")
            win.attributes("-topmost", True)
            win.attributes("-alpha", 0.0)

            if self.config.get("dismiss_mode") == "esc_dblclick":
                win.bind("<Escape>", lambda e: self.hide_blackout())
                win.bind("<Double-Button-1>", lambda e: self.hide_blackout())
            else:
                win.bind("<Key>", lambda e: self.hide_blackout())
                win.bind("<Button-1>", lambda e: self.hide_blackout())
                win.bind("<Button-3>", lambda e: self.hide_blackout())

            win.bind("<FocusOut>", lambda e, w_ref=win: w_ref.lift())
            self.windows.append(win)

        if self.windows:
            self.windows[0].focus_force()
            _, _, tw, th, _ = targets[0]
            self._show_paik_intro(self.windows[0], tw, th)

        self._fade_in(time.perf_counter())

    def _show_paik_intro(self, win: tk.Toplevel, win_w: int, win_h: int) -> None:
        """Nam June Paik inspired video-art OSD help overlay scaled to display aspect & refresh rate."""
        scale = max(0.75, min(2.0, min(win_w / 1920.0, win_h / 1080.0) * 1.1))
        box_w = int(640 * scale)
        box_h = int(260 * scale)
        canvas = tk.Canvas(
            win,
            width=box_w,
            height=box_h,
            bg="#000000",
            highlightthickness=0,
            cursor="none",
        )
        canvas.place(relx=0.5, rely=0.5, anchor="center")

        # Forward clicks/keys on canvas to the parent window so user can dismiss anytime
        if self.config.get("dismiss_mode") == "esc_dblclick":
            canvas.bind("<Double-Button-1>", lambda e: self.hide_blackout())
        else:
            canvas.bind("<Button-1>", lambda e: self.hide_blackout())
            canvas.bind("<Button-3>", lambda e: self.hide_blackout())

        hotkey_hint = "CMD + OPT + B" if SYSTEM == "Darwin" else "CTRL + ALT + B"
        start_t = time.perf_counter()
        intro_dur = 1.65
        collapse_dur = 0.25

        def _animate():
            if not self.is_blackout or not canvas.winfo_exists():
                return
            elapsed = time.perf_counter() - start_t
            canvas.delete("all")

            if elapsed <= intro_dur:
                tick = int(elapsed * 20)
                jitter_x = int(((-2, 2, -1, 1, 0)[tick % 5]) * scale) if elapsed < 0.7 else 0
                jitter_y = int(((1, -1, 0)[tick % 3]) * scale) if elapsed < 0.55 else 0

                # CRT scanlines
                step_y = max(4, int(6 * scale))
                pad = int(10 * scale)
                for y in range(pad, box_h, step_y):
                    color = "#0d131a" if (y + tick) % (step_y * 2) == 0 else "#060608"
                    canvas.create_line(pad, y, box_w - pad, y, fill=color)

                # Neon RGB frame
                p1, p2 = int(12 * scale), int(16 * scale)
                canvas.create_rectangle(
                    p1 + jitter_x, p1, box_w - p1 + jitter_x, box_h - p1,
                    outline="#00f0ff", width=1
                )
                canvas.create_rectangle(
                    p2 - jitter_x, p2, box_w - p2 - jitter_x, box_h - p2,
                    outline="#ff0055", width=1
                )

                # RGB Glitch Title
                cx = box_w // 2
                ty = int(72 * scale)
                f_title = ("Consolas", max(11, int(18 * scale)), "bold")
                f_main = ("Consolas", max(8, int(10 * scale)))
                f_sub = ("Consolas", max(7, int(9 * scale)))

                canvas.create_text(cx - int(2 * scale) + jitter_x, ty + jitter_y, text="OLED // BLACKOUT", fill="#ff0055", font=f_title)
                canvas.create_text(cx + int(2 * scale) - jitter_x, ty - jitter_y, text="OLED // BLACKOUT", fill="#00f0ff", font=f_title)
                canvas.create_text(cx, ty, text="OLED // BLACKOUT", fill="#f8fafc", font=f_title)

                # Minimalist Help Guide
                line_y = int(112 * scale)
                canvas.create_line(int(56 * scale), line_y, box_w - int(56 * scale), line_y, fill="#334155")
                dismiss_txt = "ESC / DOUBLE-CLICK  ->  WAKE" if self.config.get("dismiss_mode") == "esc_dblclick" else "CLICK / ANY KEY  ->  WAKE"
                canvas.create_text(cx, int(142 * scale), text=dismiss_txt, fill="#94a3b8", font=f_main)
                canvas.create_text(cx, int(170 * scale), text=f"{hotkey_hint}  ->  TOGGLE", fill="#38bdf8", font=f_main)
                canvas.create_text(cx, int(198 * scale), text="TRAY RIGHT-CLICK  ->  SETTINGS", fill="#64748b", font=f_sub)

                win.after(self.frame_ms, _animate)
            elif elapsed <= intro_dur + collapse_dur:
                progress = (elapsed - intro_dur) / collapse_dur
                half_h = max(1, int((box_h // 2) * (1.0 - progress)))
                cy = box_h // 2
                canvas.create_line(
                    int(box_w * 0.1 * progress), cy,
                    box_w - int(box_w * 0.1 * progress), cy,
                    fill="#38bdf8" if progress < 0.7 else "#ffffff",
                    width=max(1, int(4 * scale * (1.0 - progress))),
                )
                if half_h > 4:
                    canvas.create_rectangle(int(20 * scale), cy - half_h, box_w - int(20 * scale), cy + half_h, outline="#1e293b")
                win.after(self.frame_ms, _animate)
            else:
                canvas.destroy()

        _animate()

    def _fade_in(self, start_t: float) -> None:
        if not self.is_blackout:
            self.is_animating = False
            return
        alpha = min(1.0, (time.perf_counter() - start_t) / 0.20)
        for win in self.windows:
            try:
                win.attributes("-alpha", alpha)
            except tk.TclError:
                pass
        if alpha < 1.0:
            self.root.after(self.frame_ms, lambda: self._fade_in(start_t))
        else:
            self.is_animating = False

    def hide_blackout(self) -> None:
        if not self.is_blackout:
            return
        self.is_blackout = False
        self.is_animating = True
        self._refresh_menu()
        self._fade_out(time.perf_counter())

    def _fade_out(self, start_t: float) -> None:
        if self.is_blackout:
            self.is_animating = False
            return
        alpha = max(0.0, 1.0 - (time.perf_counter() - start_t) / 0.15)
        for win in self.windows:
            try:
                win.attributes("-alpha", alpha)
            except tk.TclError:
                pass
        if alpha > 0.0:
            self.root.after(self.frame_ms, lambda: self._fade_out(start_t))
        else:
            for win in self.windows:
                try:
                    win.destroy()
                except tk.TclError:
                    pass
            self.windows.clear()
            self.is_animating = False

    def quit(self) -> None:
        self.hotkey.stop()
        for win in self.windows:
            try:
                win.destroy()
            except tk.TclError:
                pass
        self.tray_icon.stop()
        self.root.quit()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="OLED Blackout - Pure black screen utility")
    parser.add_argument("--tray", action="store_true", help="Start minimized in system tray without immediate blackout")
    args = parser.parse_args()

    app = OLEDBlackoutApp(start_blackout=not args.tray)
    app.run()


if __name__ == "__main__":
    main()
