import importlib
import json
import os
import sys
import tempfile
import threading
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


class ChartTest(unittest.TestCase):
    def test_seven_bars_fit_the_canvas(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                with mock.patch.object(mod.ActivityMonitor, "iniciar"), \
                        mock.patch.object(mod.TrayManager, "iniciar"), \
                        mock.patch.object(mod.TimerEngine, "iniciar_foco"), \
                        mock.patch.object(mod, "messagebox"):
                    try:
                        app = mod.PomodoroApp()
                    except mod.tk.TclError as error:
                        self.skipTest(str(error))
                    app.withdraw()
                    app._desenhar_barras([(f"{day:02d}", day) for day in range(1, 8)])
                    chart = app._canvas_chart
                    bars = [chart.coords(item) for item in chart.find_all() if chart.type(item) == "rectangle"]
                    width = int(chart["width"])
                    app.sair()
                self.assertEqual(width, 250)
                self.assertEqual(len(bars), 7)
                for left, _, right, _ in bars:
                    self.assertGreaterEqual(left, 0)
                    self.assertLessEqual(right, width)


class ClockTest(unittest.TestCase):
    def test_counts_elapsed_time_and_ignores_jumps_over_5_seconds(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                self.assertAlmostEqual(mod._segundos_decorridos(100.0, 100.4), 0.4)
                self.assertEqual(mod._segundos_decorridos(100.0, 105.0), 5.0)
                self.assertEqual(mod._segundos_decorridos(100.0, 3700.0), 1)


class Sensor:
    def __init__(self, leitura):
        self.leitura = leitura
        self.chamadas = 0

    @property
    def segundos_inativo(self):
        self.chamadas += 1
        return self.leitura(self.chamadas)


def make_engine(mod, sensor, limite=2):
    config = mod.ConfigManager()
    for key, value in {"foco_minutos": 0.02, "inatividade_segundos": limite, "som_ativado": False}.items():
        config.set(key, value)
    return mod.TimerEngine(config, sensor)


class EngineTest(unittest.TestCase):
    def test_extension_gives_back_the_idle_time(self):
        for mod in MODULES:
            for limite in (2, 1.5):
                with self.subTest(mod.__name__, limite=limite):
                    done = threading.Event()
                    entregue = []
                    engine = make_engine(mod, Sensor(lambda n: 0 if n < 6 else 5), limite)

                    def ao_notificar(seg_extra):
                        entregue.append((seg_extra, engine.leitura[3]))
                        done.set()

                    engine.on_notificar_descanso = ao_notificar
                    engine.iniciar_foco()
                    self.assertTrue(done.wait(15))
                    engine._parar_thread()
                    seg_extra, extra = entregue[0]
                    self.assertGreater(extra, 2)
                    self.assertIsInstance(seg_extra, int)
                    self.assertEqual(seg_extra, int(extra - limite))

    def test_pause_when_focus_ends_stays_paused(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                extensao = threading.Event()

                def leitura(n):
                    if n == 1:
                        engine.pausar()
                    return 0

                engine = make_engine(mod, Sensor(leitura))
                engine.on_inicio_extensao = extensao.set
                engine.iniciar_foco()
                self.assertTrue(extensao.wait(15))
                self.assertEqual(engine.estado, mod.Estado.PAUSADO)
                self.assertEqual(engine.leitura[1], mod.Estado.EXTENSAO)
                engine._parar_thread()


def add_session(store, configurado, foco, extensao=0):
    sid = store.record_start(configurado)
    store.record_end(sid, foco, extensao)


class SuggestionTest(unittest.TestCase):
    def test_suggestion_uses_last_10_sessions_with_same_setting_from_3_on(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                store = mod.SessionStore(os.path.join(_tmp.name, mod.__name__, "sugestao.db"))
                for _ in range(20):
                    add_session(store, 25, 25)
                add_session(store, 50, 40)
                add_session(store, 50, 40)
                self.assertIsNone(store.get_stats()["suggestion_mins"])
                self.assertAlmostEqual(store.get_stats()["avg_real_focus"], 580 / 22)
                add_session(store, 50, 40)
                self.assertEqual(store.get_stats()["suggestion_mins"], 40)
                for _ in range(10):
                    add_session(store, 50, 50)
                self.assertIsNone(store.get_stats()["suggestion_mins"])

    def test_suggestion_compares_with_the_current_setting(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                store = mod.SessionStore(os.path.join(_tmp.name, mod.__name__, "sugestao_perto.db"))
                for _ in range(4):
                    add_session(store, 25, 25, 2.4)
                self.assertIsNone(store.get_stats(25)["suggestion_mins"])
                self.assertIsNone(store.get_stats(25)["suggestion_avg"])

                store = mod.SessionStore(os.path.join(_tmp.name, mod.__name__, "sugestao_mix.db"))
                for _ in range(6):
                    add_session(store, 50, 60)
                for _ in range(4):
                    add_session(store, 25, 31)
                stats = store.get_stats(25)
                self.assertEqual(stats["suggestion_mins"], 30)
                self.assertAlmostEqual(stats["suggestion_avg"], 31)

                store = mod.SessionStore(os.path.join(_tmp.name, mod.__name__, "sugestao_troca.db"))
                for _ in range(3):
                    add_session(store, 50, 40)
                self.assertEqual(store.get_stats(50)["suggestion_mins"], 40)
                self.assertIsNone(store.get_stats(40)["suggestion_mins"])
                self.assertIsNone(store.get_stats(40)["suggestion_avg"])


class ConfigFileTest(unittest.TestCase):
    def test_bad_value_resets_only_its_key(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                path = os.path.join(_tmp.name, mod.__name__, "ruim", "config.json")
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    json.dump({"foco_minutos": "abc", "descanso_base_minutos": 0, "fator_bonus": 0.5,
                               "inatividade_segundos": [1], "som_ativado": "sim"}, f)
                with mock.patch.object(mod, "CONFIG_PATH", path):
                    config = mod.ConfigManager()
                self.assertEqual(config.get("foco_minutos"), mod.CONFIG_DEFAULT["foco_minutos"])
                self.assertEqual(config.get("descanso_base_minutos"), mod.CONFIG_DEFAULT["descanso_base_minutos"])
                self.assertEqual(config.get("inatividade_segundos"), mod.CONFIG_DEFAULT["inatividade_segundos"])
                self.assertEqual(config.get("som_ativado"), mod.CONFIG_DEFAULT["som_ativado"])
                self.assertEqual(config.get("fator_bonus"), 0.5)

    def test_save_writes_a_temporary_file_and_replaces_the_config(self):
        for mod in MODULES:
            with self.subTest(mod.__name__):
                path = os.path.join(_tmp.name, mod.__name__, "salvo", "config.json")
                with mock.patch.object(mod, "CONFIG_PATH", path), \
                        mock.patch.object(mod.os, "replace", wraps=os.replace) as troca:
                    mod.ConfigManager().set("foco_minutos", 40)
                troca.assert_called_once_with(path + ".tmp", path)
                with open(path, encoding="utf-8") as f:
                    self.assertEqual(json.load(f)["foco_minutos"], 40)


if __name__ == "__main__":
    sys.exit(unittest.main())
