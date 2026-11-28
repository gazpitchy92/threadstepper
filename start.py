
import os
import sys
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QCheckBox,
    QSpinBox,
    QLineEdit,
    QTextEdit,
    QStackedWidget,
    QFrame,
    QGroupBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QComboBox,
    QMessageBox,
    QFileDialog,
    QProgressBar,
    QHeaderView,
    QButtonGroup,
    QSizePolicy,
    QScrollArea,
)

from python import errors, logs, options, system, testing, timers
from ui import STYLE


ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)


class Card(QGroupBox):

    def __init__(self, title, value='—'):
        super().__init__(title)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 9, 12, 9)

        self.value = QLabel(value)
        self.value.setObjectName('metric')

        layout.addWidget(self.value)


class ThreadStepper(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle('Thread Stepper v4.1')

        screen = QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else None

        if available:
            self.setMinimumSize(
                min(960, available.width()),
                min(860, available.height())
            )
            self.resize(
                min(960, available.width() - 40),
                min(1060, available.height() - 40)
            )
        else:
            self.setMinimumSize(960, 860)
            self.resize(960, 1060)

        self.process = None
        self.running = False
        self.started_at = None

        self.bus = testing.Bus()
        self.bus.log.connect(lambda line: logs.append_log(self, line))
        self.bus.finished.connect(
            lambda code: testing.process_finished(self, code)
        )

        self.values = {}
        self.checks = {}

        self._build()

        options.load_settings(self)
        options.register_settings_traces(self)

        system.refresh_system(self)
        logs.refresh_history(self)

        timers.setup_timers(self)

    def _build(self):
        root = QWidget()
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(22, 18, 22, 18)
        outer.setSpacing(13)

        header = QHBoxLayout()

        title = QLabel('THREAD STEPPER')
        title.setObjectName('heading')

        header.addWidget(title)
        header.addWidget(
            QLabel('CPU STABILITY & PERFORMANCE'),
            1
        )

        self.page_buttons = []
        self.page_button_group = QButtonGroup(self)
        self.page_button_group.setExclusive(True)

        for name, index in [
            ('Testing', 0),
            ('Benchmarking', 1)
        ]:
            button = QPushButton(name)
            button.setObjectName('pageNav')
            button.setCheckable(True)
            button.setChecked(index == 0)
            button.clicked.connect(
                lambda _, i=index: self.pages.setCurrentIndex(i)
            )

            self.page_button_group.addButton(button, index)
            header.addWidget(button)
            self.page_buttons.append(button)

        outer.addLayout(header)

        metrics = QHBoxLayout()
        metrics.setSpacing(12)

        system_box = QGroupBox('SYSTEM INFORMATION')
        system_layout = QGridLayout(system_box)

        self.os_label = QLabel('Detecting...')
        self.governor_label = QLabel('N/A')
        self.model_label = QLabel('N/A')
        self.cores_label = QLabel('N/A')
        self.cpu_freq = QLabel('N/A')

        system_fields = [
            ('Operating System:', self.os_label),
            ('Governor:', self.governor_label),
            ('CPU:', self.model_label),
            ('Cores:', self.cores_label),
            ('CPU Frequency:', self.cpu_freq),
        ]

        for row, (label_text, value_label) in enumerate(system_fields):
            label = QLabel(label_text)
            label.setObjectName('muted')

            system_layout.addWidget(label, row, 0)
            system_layout.addWidget(value_label, row, 1)

        metrics.addWidget(system_box, 3)

        self.clock_card = Card('PEAK CLOCK', '—')
        self.temp_card = Card('PEAK TEMPERATURE', '—')

        metrics.addWidget(self.clock_card, 1)
        metrics.addWidget(self.temp_card, 1)

        outer.addLayout(metrics)

        self.pages = QStackedWidget()
        outer.addWidget(self.pages, 1)

        self.pages.addWidget(self.testing_page())
        self.pages.addWidget(self.benchmark_page())

        self.pages.currentChanged.connect(
            self.update_page_navigation
        )

        self.status = QLabel('READY')
        self.status.setObjectName('muted')
        outer.addWidget(self.status)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()

        outer.addWidget(self.progress)

    def testing_page(self):
        widget = QWidget()

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        info = QHBoxLayout()

        self.system_label = QLabel('System information loading…')
        self.system_label.setObjectName('muted')

        info.addWidget(self.system_label, 1)

        refresh = QPushButton('Refresh')
        refresh.clicked.connect(
            lambda: system.refresh_system(self)
        )

        info.addWidget(refresh)
        layout.addLayout(info)

        settings_scroll = QScrollArea()
        settings_scroll.setWidgetResizable(True)
        settings_scroll.setFrameShape(QFrame.NoFrame)
        settings_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )
        settings_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        settings_content = QWidget()

        groups = QGridLayout(settings_content)
        groups.setContentsMargins(0, 0, 0, 0)
        groups.setSpacing(12)

        groups.setColumnStretch(0, 1)
        groups.setColumnStretch(1, 1)
        groups.setColumnStretch(2, 1)

        groups.setColumnMinimumWidth(0, 280)
        groups.setColumnMinimumWidth(1, 280)
        groups.setColumnMinimumWidth(2, 280)

        options.group(
            self,
            groups,
            0,
            0,
            'ALL CORES',
            [
                ('Time', 'all_core_time', 1),
                ('Tests', 'all_core_tests', 1),
            ],
            'all_cores'
        )

        options.group(
            self,
            groups,
            0,
            1,
            'LOW LOAD',
            [
                ('Rapid Tests', 'rapid_tests', 1),
                ('Rapid Time', 'rapid_time', 1),
                ('Random Tests', 'random_tests', 1),
                ('Random Time', 'random_time', 1),
            ],
            'low_load'
        )

        options.group(
            self,
            groups,
            0,
            2,
            'SINGLE CORE',
            [
                ('Low Time', 'light_time', 1),
                ('Medium Time', 'medium_time', 1),
                ('High Time', 'heavy_time', 1),
            ],
            'single_core'
        )

        options.group(
            self,
            groups,
            1,
            0,
            'WEBGL TESTS',
            [
                ('Instances', 'browsers', 1),
            ],
            'webgl'
        )

        other = QGroupBox('CORES / THREADS & OTHER OPTIONS')
        other_layout = QVBoxLayout(other)
        other_layout.setSpacing(8)

        self.blacklist = QLineEdit()
        self.blacklist.setPlaceholderText(
            'Core blacklist (e.g. 1,4,7)'
        )
        self.blacklist.setMinimumHeight(30)
        self.blacklist.setMinimumWidth(180)

        other_layout.addWidget(QLabel('Core blacklist'))
        other_layout.addWidget(self.blacklist)

        options.spin(
            self,
            other_layout,
            'Rest Time',
            'rest_time',
            1
        )

        options.spin(
            self,
            other_layout,
            'Test Runs',
            'loops',
            1
        )

        groups.addWidget(other, 1, 1, 1, 2)

        groups.setRowStretch(0, 0)
        groups.setRowStretch(1, 0)

        groups.setRowMinimumHeight(0, 0)
        groups.setRowMinimumHeight(1, 0)

        settings_scroll.setWidget(settings_content)
        layout.addWidget(settings_scroll, 1)

        footer = QHBoxLayout()
        footer.addStretch()

        self.unsaved_label = QLabel('')
        self.unsaved_label.setObjectName('unsaved')

        footer.addWidget(self.unsaved_label)

        save = QPushButton('Save Settings')
        save.clicked.connect(
            lambda: options.save_settings(self)
        )

        footer.addWidget(save)
        layout.addLayout(footer)

        run_bar = QFrame()
        run_bar.setObjectName('panel')

        run_layout = QHBoxLayout(run_bar)
        run_layout.setContentsMargins(12, 8, 12, 8)
        run_layout.setSpacing(10)

        self.start = QPushButton('START TESTS')
        self.start.setObjectName('primary')
        self.start.setMinimumWidth(150)
        self.start.clicked.connect(
            lambda: testing.start_testing(self)
        )

        self.stop = QPushButton('STOP')
        self.stop.setObjectName('danger')
        self.stop.setMinimumWidth(110)
        self.stop.setEnabled(False)
        self.stop.clicked.connect(
            lambda: testing.stop_process(self)
        )

        self.elapsed = QLabel('00:00:00')
        self.elapsed.setObjectName('timer')

        run_layout.addWidget(self.start)
        run_layout.addWidget(self.stop)
        run_layout.addSpacing(16)
        run_layout.addWidget(QLabel('Elapsed'))
        run_layout.addWidget(self.elapsed)
        run_layout.addStretch()

        layout.addWidget(run_bar)

        layout.addWidget(errors.build_error_panel(self))

        output_box = QGroupBox('TEST OUTPUT')
        output_layout = QVBoxLayout(output_box)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(170)

        output_layout.addWidget(self.output)

        log_actions = QHBoxLayout()
        log_actions.addStretch()

        save_logs = QPushButton('Save Logs')
        save_logs.clicked.connect(
            lambda: logs.save_logs(self)
        )

        log_actions.addWidget(save_logs)
        output_layout.addLayout(log_actions)

        layout.addWidget(output_box, 1)

        return widget

    def benchmark_page(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        bench = QWidget()
        bench_layout = QVBoxLayout(bench)

        self.bench_output = QTextEdit()
        self.bench_output.setReadOnly(True)

        output_box = QGroupBox('BENCHMARK OUTPUT')
        output_layout = QVBoxLayout(output_box)

        output_layout.addWidget(self.bench_output)
        bench_layout.addWidget(output_box, 2)

        self.history = QTableWidget(0, 5)
        self.history.setHorizontalHeaderLabels([
            'Run Date',
            'Single Core',
            'All Core',
            'Peak Clock',
            'Peak Temp',
        ])

        self.history.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        bench_layout.addWidget(self.history, 2)

        row_frame = QFrame()
        row_frame.setObjectName('panel')

        row = QHBoxLayout(row_frame)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)

        self.bench_start = QPushButton('START BENCHMARK')
        self.bench_start.setObjectName('primary')
        self.bench_start.setMinimumWidth(180)
        self.bench_start.clicked.connect(
            lambda: testing.start_benchmark(self)
        )

        self.bench_stop = QPushButton('STOP')
        self.bench_stop.setObjectName('danger')
        self.bench_stop.setMinimumWidth(110)
        self.bench_stop.setEnabled(False)
        self.bench_stop.clicked.connect(
            lambda: testing.stop_process(self)
        )

        self.core_select = QComboBox()
        self.core_select.addItem('Auto')
        self.core_select.addItems([
            str(i)
            for i in range(max(1, (os.cpu_count() or 2) // 2))
        ])
        self.core_select.setMinimumWidth(110)

        row.addWidget(self.bench_start)
        row.addWidget(self.bench_stop)
        row.addSpacing(16)
        row.addWidget(QLabel('Single Core'))
        row.addWidget(self.core_select)
        row.addStretch()

        bench_layout.addWidget(row_frame)
        layout.addWidget(bench)

        return widget

    def update_page_navigation(self, index):
        button = self.page_button_group.button(index)

        if button:
            button.setChecked(True)

    def closeEvent(self, event):
        if self.process and self.running:
            self.process.terminate()

        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)

    win = ThreadStepper()

    icon = ROOT / 'favicon.png'

    if icon.exists():
        win.setWindowIcon(QIcon(str(icon)))

    win.show()

    sys.exit(app.exec())
