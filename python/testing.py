
import os
import subprocess
import threading
import time
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from python import errors, logs, options


ROOT = Path(__file__).resolve().parent.parent


class Bus(QObject):

    log = Signal(str)
    finished = Signal(int)
    state = Signal(bool)


def set_run_controls(window, running, kind=None):
    testing = running and kind == 'testing'
    bench = running and kind == 'benchmark'

    window.start.setEnabled(not running)
    window.start.setText(
        'TESTS RUNNING…' if testing else 'START TESTS'
    )
    window.stop.setEnabled(testing)
    window.stop.setText(
        'STOP TEST' if testing else 'STOP'
    )

    window.bench_start.setEnabled(not running)
    window.bench_start.setText(
        'BENCHMARK RUNNING…' if bench else 'START BENCHMARK'
    )
    window.bench_stop.setEnabled(bench)
    window.bench_stop.setText(
        'STOP BENCHMARK' if bench else 'STOP'
    )

    window.core_select.setEnabled(not running)


def run_script(window, command, kind):
    if window.running:
        return

    window.running = True
    window.active_kind = kind
    window.started_at = time.monotonic()

    set_run_controls(window, True, kind)

    for button in window.page_buttons:
        button.setEnabled(False)

    window.progress.show()
    window.status.setText(f'{kind.upper()} RUNNING')

    if kind == 'benchmark':
        window.bench_output.clear()
    else:
        window.output.clear()

    def worker():
        code = 1

        try:
            window.process = subprocess.Popen(
                command,
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            for line in window.process.stdout:
                window.bus.log.emit(line.rstrip())
                print(repr(line))

            code = window.process.wait()

        except Exception as e:
            window.bus.log.emit(f'ERROR: {e}')

        window.bus.finished.emit(code)

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


def start_testing(window):
    executable = ROOT / 'threadstepper'

    if not executable.exists():
        window.output.append('ERROR: ./threadstepper not found')
        return

    options.save_settings(window)
    os.chmod(executable, 0o755)

    run_script(
        window,
        ['./threadstepper'],
        'testing'
    )


def start_benchmark(window):
    script = ROOT / 'functions/benchmark/launch.sh'

    if not script.exists():
        window.bench_output.append(f'Missing {script}')
        return

    os.chmod(script, 0o755)

    run_script(
        window,
        [
            str(script),
            window.core_select.currentText()
        ],
        'benchmark'
    )


def stop_process(window):
    if window.process and window.running:
        window.process.terminate()
        window.status.setText('STOPPING…')


def process_finished(window, code):
    window.running = False
    window.process = None

    set_run_controls(window, False)

    for button in window.page_buttons:
        button.setEnabled(True)

    window.progress.hide()
    window.status.setText(f'FINISHED (exit {code})')

    logs.refresh_history(window)
    errors.setup_error_monitor(window)
