
import re
from pathlib import Path

from PySide6.QtGui import (
    QColor,
    QFont,
    QTextCharFormat,
    QTextCursor,
)
from PySide6.QtWidgets import (
    QFileDialog,
    QMessageBox,
    QTableWidgetItem,
)


ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / 'logs'


def save_logs(self):
    filename, _ = QFileDialog.getSaveFileName(
        self,
        'Save Logs',
        str(LOG_DIR / 'threadstepper.log'),
        'Log files (*.log);;Text files (*.txt);;All files (*)'
    )

    if not filename:
        return

    try:
        Path(filename).write_text(
            self.output.toPlainText() + '\n',
            encoding='utf-8'
        )
        self.status.setText(f'Logs saved to {filename}')

    except OSError as e:
        QMessageBox.critical(
            self,
            'Save Logs',
            f'Unable to save logs: {e}'
        )


def append_log(self, line):
    target = (
        self.bench_output
        if getattr(self, 'active_kind', '') == 'benchmark'
        else self.output
    )

    cursor = target.textCursor()
    cursor.movePosition(QTextCursor.End)

    if getattr(self, 'active_kind', '') == 'benchmark':
        line = re.sub(
            r'^(?:info|error|warning|success)\s+',
            '',
            line
        )

        fmt = QTextCharFormat()

        if 'started' in line or 'approx' in line:
            fmt.setForeground(QColor('#2472c8'))

        elif 'core' in line or 'Core' in line:
            fmt.setForeground(QColor('#f14c4c'))

        else:
            fmt.setForeground(QColor('#e5e5e5'))

        cursor.insertText(line + '\n', fmt)
        target.setTextCursor(cursor)
        target.ensureCursorVisible()
        return

    default_format = QTextCharFormat()

    colors = {
        30: '#000000',
        31: '#cd3131',
        32: '#0dbc79',
        33: '#e5e510',
        34: '#2472c8',
        35: '#bc3fbc',
        36: '#11a8cd',
        37: '#e5e5e5',
        90: '#666666',
        91: '#f14c4c',
        92: '#23d18b',
        93: '#f5f543',
        94: '#3b8eea',
        95: '#d670d6',
        96: '#29b8db',
        97: '#ffffff',
    }

    current_format = QTextCharFormat(default_format)

    ansi = re.compile(r'\x1b\[([0-9;]*)m|\x1b\([A-Z]')
    position = 0

    for match in ansi.finditer(line):
        if match.start() > position:
            cursor.insertText(
                line[position:match.start()],
                current_format
            )

        if match.group(1) is not None:
            codes = [
                int(value or 0)
                for value in match.group(1).split(';')
            ]

            for code in codes:
                if code == 0:
                    current_format = QTextCharFormat(default_format)

                elif code == 1:
                    current_format.setFontWeight(QFont.Bold)

                elif code == 22:
                    current_format.setFontWeight(QFont.Normal)

                elif code in colors:
                    current_format.setForeground(
                        QColor(colors[code])
                    )

                elif code == 39:
                    current_format.clearForeground()

        position = match.end()

    if position < len(line):
        cursor.insertText(
            line[position:],
            current_format
        )

    cursor.insertText('\n')
    target.setTextCursor(cursor)
    target.ensureCursorVisible()


def refresh_history(self):
    path = LOG_DIR / 'benchmark.log'
    rows = []

    if path.exists():
        for line in reversed(
            path.read_text(errors='replace').splitlines()
        ):
            parts = line.strip().split(',', 5)

            if len(parts) == 6:
                rows.append(parts)

    self.history.setRowCount(len(rows))

    for row, parts in enumerate(rows):
        temp, ghz, core, single, multi, date = parts

        values = [
            date,
            f'Core {core}: {single}',
            multi,
            f'{ghz} GHz',
            f'{temp} °C',
        ]

        for column, value in enumerate(values):
            self.history.setItem(
                row,
                column,
                QTableWidgetItem(value)
            )


def update_temperature_display(self):
    try:
        temperature = float(
            (LOG_DIR / 'temperature.log').read_text().strip()
        )

        self.temp_card.value.setText(
            f'{temperature:.0f} °C'
        )

    except (OSError, ValueError):
        self.temp_card.value.setText('N/A')
