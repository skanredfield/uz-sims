import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src", "core"))

import traceback
import threading

from gui.qt_gui import QTRenderer
from PySide6.QtCore import QSemaphore, QThread, Signal, Slot
from src.core.clock import Clock
from src.core.config import Config
from src.core.engine import Engine
from src.core.grid import Grid


# internal to this .py file and not to be used elsewhere
_engine = Engine()

class LogicThread(QThread):

    update_signal = Signal(int)
    
    def __init__(self, sem: QSemaphore, grid: Grid, config: Config, parent = None):
        super().__init__(parent)

        self.ui_ready_event = threading.Event()
        self.stop_event = threading.Event()

        self.sem = sem
        self.grid = grid
        self.config = config

        self.logic_clock = Clock()

        print("Initialized thread", flush=True)


    def run(self):
        try:
            print("Thread", flush=True)
            self.ui_ready_event.wait()

            while self.sem.tryAcquire():
                dt = self.logic_clock.tick(0.5)
                _engine.gather_runtime_updateables()
                # _engine.gather_initial_updateables(self.grid)
                # _engine.gather_updateable(self.grid)
                
                if _engine.sim_advance_state(self.grid, self.config, dt):
                    self.update_signal.emit(1)
                    self.sem.release()
                else:
                    self.update_signal.emit(0)
                    break
        except RuntimeError:
            traceback.print_exc()

    def start_logic(self):
        self.ui_ready_event.set()


class QTEngineTest:

    def __init__(self):
        self.config = Config()
        
        self.grid = _engine.init_small_test_grid()
        # self.grid = engine.init_grid(100, 100)
        _engine.gather_initial_updateables(self.grid)
        # _engine.gather_updateable(self.grid)

        self.config.is_deterministic = True
        self.config.save_config()

        self.sem = QSemaphore(1)

        self.logic_thread = LogicThread(self.sem, self.grid, self.config)
        self.logic_thread.update_signal.connect(self.update_ui)
        self.logic_thread.finished.connect(self.logic_thread.deleteLater)

        self.renderer = QTRenderer(self.logic_thread.start_logic)


    def start_test(self) -> None:
        self.logic_thread.start()
        self.renderer.render_grid(self.grid.tolist2d(), 1)
        self.renderer.run_app()


    @Slot(int)
    def update_ui(self, val: int) -> None:
        print(f"Update with val: {val}")
        if val > 0:
            # TODO: pass only a list of cells that have new states
            self.renderer.refresh_grid(self.grid.tolist2d())
        else:
            # TODO: finalize and quit
            # shout a notifier that will allow an update in the UI
            pass


qtenginetest = QTEngineTest()
qtenginetest.start_test()

