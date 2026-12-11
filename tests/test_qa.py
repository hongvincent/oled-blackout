import unittest
from oled_blackout import OLEDBlackoutApp


class TestOLEDBlackoutQA(unittest.TestCase):
    def setUp(self):
        self.app = OLEDBlackoutApp(start_blackout=False)
        self.app.root.update()

    def tearDown(self):
        self.app.quit()
        try:
            self.app.root.destroy()
        except Exception:
            pass

    def _pump(self, steps=20):
        for _ in range(steps):
            self.app.root.update()

    def test_01_tray_default_click_toggles(self):
        """트레이 아이콘 클릭(default=True) 시 토글 커맨드가 동작하는지 확인"""
        menu = self.app._build_menu()
        default_items = [item for item in menu.items if getattr(item, "default", False)]
        self.assertEqual(len(default_items), 1, "트레이 기본 클릭 항목이 1개 있어야 함")

        # 토글 ON
        self.app.cmd_queue.put("toggle")
        self.app._process_queue()
        self._pump(15)
        self.assertTrue(self.app.is_blackout)
        self.assertGreaterEqual(len(self.app.windows), 1)

        # 토글 OFF
        self.app.cmd_queue.put("toggle")
        self.app._process_queue()
        self._pump(15)
        self.assertFalse(self.app.is_blackout)

    def test_02_mouse_click_dismiss_in_any_mode(self):
        """any 모드에서 마우스 좌클릭(<Button-1>)으로 검은 화면이 해제되는지 확인"""
        self.app.config["dismiss_mode"] = "any"
        self.app.show_blackout()
        self._pump(15)
        self.assertTrue(self.app.is_blackout)

        win = self.app.windows[0]
        win.event_generate("<Button-1>")
        self._pump(15)
        self.assertFalse(self.app.is_blackout)

    def test_03_mouse_dblclick_dismiss_in_esc_dblclick_mode(self):
        """esc_dblclick 모드에서 단일 클릭은 무시되고 더블클릭(<Double-Button-1>)으로 해제되는지 확인"""
        self.app.config["dismiss_mode"] = "esc_dblclick"
        self.app.show_blackout()
        self._pump(15)
        self.assertTrue(self.app.is_blackout)

        win = self.app.windows[0]
        # 단일 클릭 -> 유지되어야 함
        win.event_generate("<Button-1>")
        self._pump(5)
        self.assertTrue(self.app.is_blackout)

        # 더블 클릭 (연속 2회 클릭) -> 해제되어야 함
        win.event_generate("<Button-1>")
        win.event_generate("<Button-1>")
        self._pump(15)
        self.assertFalse(self.app.is_blackout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
