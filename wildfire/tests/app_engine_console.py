import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src", "core"))

import queue
import threading

from gui.console_gui import ConsoleRenderer
from src.core.clock import Clock
from src.core.config import Config
from src.core.engine import Engine


# internal to this .py file and not to be used elsewhere
_engine = Engine()

config = Config()
grid = _engine.init_small_test_grid()
# grid = _engine.init_grid(100, 100)
renderer = ConsoleRenderer()

config.is_deterministic = False

config.save_config()

render_clock = Clock()
state_queue = queue.Queue(maxsize=5)
is_running_flag = threading.Event()
is_running_flag.set()


def run_logic_loop(is_running: threading.Event):
    logic_clock = Clock()
    
    while is_running.is_set():
        dt = logic_clock.tick(2.5)
        _engine.gather_initial_updateables(grid)
        if not _engine.sim_advance_state(grid, config, dt):
            is_running.clear()
        state_queue.put(grid.tolist2d())

def run_render_loop(is_running_flag: threading.Event):
    while is_running_flag.is_set():
        while not state_queue.empty():
            try:
                current_grid = state_queue.get_nowait()
                renderer.refresh_grid(current_grid)
                state_queue.task_done()
            except queue.Empty:
                pass

        render_clock.tick(60)

render_thread = threading.Thread(target=run_render_loop, daemon=True, args=(is_running_flag,))
render_thread.start()

logic_thread = threading.Thread(target=run_logic_loop, daemon=True, args=(is_running_flag,))
logic_thread.start()

renderer.render_grid(grid.tolist2d())
