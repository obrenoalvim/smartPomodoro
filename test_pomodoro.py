import importlib
import os
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from unittest import mock

_tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["APPDATA"] = os.environ["HOME"] = os.environ["USERPROFILE"] = _tmp.name
os.environ["XDG_CONFIG_HOME"] = _tmp.name

NAMES = ("pomodoro_windows", "pomodoro_linux")
MODULES = [importlib.import_module(name) for name in NAMES]


class StatsTest(unittest.TestCase):
    def test_streak_counts_from_yesterday_until_today_has_a_session(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                store = mod.SessionStore(os.path.join(_tmp.name, mod.__name__, "stats.db"))
                for days in (2, 1):
                    sid = store.record_start(25)
                    store.record_end(sid, 25, 5)
                    with store._conn() as conn:
                        day = (datetime.now() - timedelta(days=days)).isoformat()
                        conn.execute("UPDATE sessions SET started_at=? WHERE id=?", (day, sid))
                self.assertEqual(store.get_stats()["streak_days"], 2)
                self.assertEqual(store.get_stats()["avg_real_focus"], 30)


class SettingsTest(unittest.TestCase):
    def test_reads_comma_and_refuses_useless_numbers(self):
        for mod in MODULES:
            read = mod.PomodoroApp._ler_numero
            with self.subTest(mod.__name__):
                self.assertEqual(read("fator_bonus", "0,25"), 0.25)
                self.assertEqual(read("fator_bonus", "0"), 0)
                self.assertEqual(read("foco_minutos", " 50 "), 50)
                for bad in ("0", "-5", "abc", ""):
                    with self.assertRaises(ValueError):
                        read("foco_minutos", bad)


class FlowTest(unittest.TestCase):
    def test_focus_pause_rest_and_back_to_focus(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                self.run_flow(mod)

    def run_flow(self, mod):
        config = mod.ConfigManager()
        for key, value in {"foco_minutos": 0.05, "descanso_base_minutos": 0.05, "som_ativado": False}.items():
            config.set(key, value)

        with mock.patch.object(mod.ActivityMonitor, "iniciar"), \
                mock.patch.object(mod.ActivityMonitor, "segundos_inativo", 99), \
                mock.patch.object(mod.TrayManager, "iniciar"), \
                mock.patch.object(mod.NotificationWindow, "_centralizar", lambda win: win.withdraw()), \
                mock.patch.object(mod, "messagebox") as box:
            try:
                app = mod.PomodoroApp()
            except mod.tk.TclError as error:
                self.skipTest(str(error))
            app.withdraw()

            def label():
                return app._canvas.itemcget(app._canvas.find_all()[2], "text")

            def run_for(ms):
                app.after(ms, app.quit)
                app.mainloop()

            def wait_for(condition):
                limit = time.time() + 10
                while not condition():
                    self.assertLess(time.time(), limit, "timed out")
                    run_for(20)

            app.toggle_pausa()
            self.assertEqual(label(), "PAUSADO")
            app.toggle_pausa()
            self.assertEqual(label(), "FOCO")

            app._cfg.set("foco_minutos", 40)
            wait_for(lambda: app._notif_win)
            self.assertAlmostEqual(app._store.get_stats()["avg_real_focus"], 0.05)

            app._cfg.set("foco_minutos", 0.05)
            window = app._notif_win
            window._iniciar()
            wait_for(lambda: label() == "DESCANSO")
            app.toggle_pausa()
            frozen = app._engine.leitura
            run_for(1500)
            self.assertEqual(app._engine.leitura, frozen)
            box.showinfo.assert_not_called()
            app.toggle_pausa()
            wait_for(lambda: box.showinfo.called)
            self.assertFalse(window.winfo_exists())
            self.assertEqual(app._engine.estado, mod.Estado.FOCO)

            wait_for(lambda: app._notif_win)
            window = app._notif_win
            app.resetar()
            self.assertFalse(window.winfo_exists())
            app.sair()


if __name__ == "__main__":
    sys.exit(unittest.main())
