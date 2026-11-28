
import subprocess
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QWidget, QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
    QMessageBox
)

ERROR_LOG = Path(__file__).resolve().parent.parent / 'logs' / 'errors.log'


def build_error_panel(self):
    box = QGroupBox('ERROR STATUS')
    lay = QVBoxLayout(box)
    lay.setSpacing(8)

    self.error_indicator = QLabel('NO ERRORS ✔')
    self.error_indicator.setObjectName('errorIndicator')
    self.error_indicator.setAlignment(Qt.AlignCenter)
    self.error_indicator.setProperty('state', 'ok')
    lay.addWidget(self.error_indicator)

    row = QHBoxLayout()
    row.addStretch()

    self.toggle_error_btn = QPushButton('▶ Error Logs')
    self.toggle_error_btn.clicked.connect(lambda: toggle_error_log(self))

    refresh = QPushButton('↻ Refresh')
    refresh.clicked.connect(lambda: refresh_error_monitor(self))

    clear = QPushButton('Clear')
    clear.clicked.connect(lambda: clear_error_log(self))

    for b in (self.toggle_error_btn, refresh, clear):
        row.addWidget(b)

    lay.addLayout(row)

    self.error_log_container = QWidget()
    cl = QVBoxLayout(self.error_log_container)
    cl.setContentsMargins(0, 0, 0, 0)

    self.error_text = QTextEdit()
    self.error_text.setReadOnly(True)
    self.error_text.setMinimumHeight(110)
    self.error_text.setMaximumHeight(220)

    cl.addWidget(self.error_text)
    self.error_log_container.hide()
    lay.addWidget(self.error_log_container)

    return box


def setup_error_monitor(self):
    self.error_status = False
    self._err_mtime = None

    self.error_timer = QTimer(self)
    self.error_timer.timeout.connect(lambda: check_error_file(self))
    self.error_timer.start(2000)

    refresh_error_monitor(self)


def check_error_file(self):
    try:
        mtime = ERROR_LOG.stat().st_mtime if ERROR_LOG.exists() else None
    except OSError:
        mtime = None

    if mtime != self._err_mtime:
        self._err_mtime = mtime
        refresh_error_monitor(self)


def refresh_error_monitor(self):
    update_error_status(self)
    update_error_log(self)


def set_error_indicator(self, text, state):
    self.error_indicator.setText(text)
    self.error_indicator.setProperty('state', state)
    self.error_indicator.style().unpolish(self.error_indicator)
    self.error_indicator.style().polish(self.error_indicator)


def update_error_status(self):
    was_error = getattr(self, 'error_status', False)

    try:
        status = False

        if ERROR_LOG.exists():
            with open(ERROR_LOG, 'r', errors='replace') as f:
                status = f.readline().strip().lower() == 'true'

        self.error_status = status

    except OSError:
        self.error_status = False
        set_error_indicator(self, 'ERROR READING STATUS', 'warn')
        return False

    if status:
        set_error_indicator(self, 'ERRORS DETECTED ✘', 'error')

        if not was_error:
            try:
                subprocess.Popen([
                    'notify-send', 'Thread Stepper', '-u', 'critical',
                    f'Errors detected at {time.strftime("%H:%M:%S")}'
                ])
            except OSError:
                pass

            self.status.setText('FAILED – errors detected')

            if self.running:
                self.stop_process()

                for pattern in (
                    'threadstepper', 'logger.sh', 'load_test.sh',
                    'load_worker.sh', 'launch.js'
                ):
                    try:
                        subprocess.run(['pkill', '-f', pattern])
                    except OSError:
                        pass

            if not self.error_log_container.isVisible():
                toggle_error_log(self)

    else:
        set_error_indicator(self, 'NO ERRORS ✔', 'ok')

    return status


def update_error_log(self):
    self.error_text.clear()

    try:
        if not ERROR_LOG.exists():
            self.error_text.setPlainText('Error log file not found')
            return

        lines = ERROR_LOG.read_text(errors='replace').splitlines()[1:]

        if not lines:
            lines = ['(No error details)']

    except OSError as e:
        self.error_text.setPlainText(f'Error reading error log: {e}')
        return

    palette = [
        (('error', 'failed', 'fatal', 'exception', 'crash', 'mismatch'),
         '#4a1c22', '#ff8d97'),
        (('warning', 'alert', 'notice'), '#4a3a14', '#ffd479'),
        (('info', 'debug', 'trace'), '#14323f', '#7fd3ee'),
    ]

    cursor = self.error_text.textCursor()

    for line in lines:
        fmt = QTextCharFormat()
        low = line.lower()

        for words, bg, fg in palette:
            if any(w in low for w in words):
                fmt.setBackground(QColor(bg))
                fmt.setForeground(QColor(fg))
                break

        cursor.insertText(line + '\n', fmt)

    self.error_text.moveCursor(QTextCursor.End)


def toggle_error_log(self):
    visible = not self.error_log_container.isVisible()
    self.error_log_container.setVisible(visible)

    self.toggle_error_btn.setText(
        '▼ Error Logs' if visible else '▶ Error Logs'
    )

    if visible:
        update_error_log(self)


def clear_error_log(self):
    try:
        if ERROR_LOG.exists():
            ERROR_LOG.write_text('false')
            refresh_error_monitor(self)
            self.status.setText('Error log cleared')

    except OSError as e:
        QMessageBox.critical(
            self, 'Error log', f'Unable to clear error log: {e}'
        )
