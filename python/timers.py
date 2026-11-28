import time

from PySide6.QtCore import QTimer

from python import system


def setup_timers(window):
    window.clock = QTimer(window)
    window.clock.timeout.connect(
        lambda: update_elapsed(window)
    )
    window.clock.start(500)

    window.telemetry = QTimer(window)
    window.telemetry.timeout.connect(
        lambda: system.refresh_system(window)
    )
    window.telemetry.start(5000)


def update_elapsed(window):
    if window.started_at is not None and window.running:
        seconds = int(time.monotonic() - window.started_at)
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        window.elapsed.setText(
            f'{hours:02d}:{minutes:02d}:{seconds:02d}'
        )
