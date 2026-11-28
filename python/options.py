
import re
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QSpinBox,
    QLineEdit,
    QLabel,
    QHBoxLayout,
    QVBoxLayout,
    QGroupBox,
    QMessageBox,
    QSizePolicy,
)


ROOT = Path(__file__).resolve().parent.parent


def load_settings(window):
    path = ROOT / 'config/user.settings'

    if not path.exists():
        return

    data = {}

    for line in path.read_text(errors='replace').splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            key, value = line.split('=', 1)
            data[key.strip()] = value.strip().strip('"')

    for key, widget in window.values.items():
        if key in data:
            try:
                widget.setValue(int(data[key]))
            except ValueError:
                pass

    window.blacklist.setText(
        data.get('core_blacklist', '')
    )

    groups = {
        'all_cores': [
            'all_core_time',
            'all_core_tests',
        ],
        'low_load': [
            'rapid_tests',
            'rapid_time',
            'random_tests',
            'random_time',
        ],
        'single_core': [
            'light_time',
            'medium_time',
            'heavy_time',
        ],
        'webgl': [
            'browsers',
        ],
    }

    for group, keys in groups.items():
        window.checks[group].setChecked(
            any(window.values[key].value() != 0 for key in keys)
        )


def save_settings(window):
    blacklist = window.blacklist.text().strip()

    if blacklist and not re.fullmatch(r'\d+(,\d+)*', blacklist):
        QMessageBox.warning(
            window,
            'Invalid setting',
            'Core blacklist must look like 1,4,7.'
        )
        return

    defaults_path = ROOT / 'config/default.settings'
    defaults = {}

    if defaults_path.exists():
        for line in defaults_path.read_text(errors='replace').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)

                try:
                    defaults[key.strip()] = int(
                        value.strip().strip('"')
                    )
                except ValueError:
                    pass

    groups = {
        'all_cores': [
            'all_core_time',
            'all_core_tests',
        ],
        'low_load': [
            'rapid_tests',
            'rapid_time',
            'random_tests',
            'random_time',
        ],
        'single_core': [
            'light_time',
            'medium_time',
            'heavy_time',
        ],
        'webgl': [
            'browsers',
        ],
    }

    for group, keys in groups.items():
        if not window.checks[group].isChecked():
            for key in keys:
                window.values[key].setValue(0)

        elif all(window.values[key].value() == 0 for key in keys):
            for key in keys:
                if key in defaults:
                    window.values[key].setValue(defaults[key])

    lines = ['#!/bin/bash']

    lines += [
        f'{key}={widget.value()}'
        for key, widget in window.values.items()
    ]

    lines.append(f'core_blacklist="{blacklist}"')

    path = ROOT / 'config/user.settings'
    old = path.read_text(errors='replace') if path.exists() else ''

    marker = '\n# DO NOT EDIT'

    if marker in old:
        lines.append(old[old.index('# DO NOT EDIT'):])

    path.write_text('\n'.join(lines) + '\n')

    window.settings_dirty = False
    window.unsaved_label.setText('')
    window.status.setText('Settings saved')


def register_settings_traces(window):
    window.settings_dirty = False

    for widget in window.values.values():
        widget.valueChanged.connect(
            lambda: mark_settings_dirty(window)
        )

    for widget in window.checks.values():
        widget.toggled.connect(
            lambda: mark_settings_dirty(window)
        )

    window.blacklist.textChanged.connect(
        lambda: mark_settings_dirty(window)
    )


def mark_settings_dirty(window, *args):
    if not window.settings_dirty:
        window.settings_dirty = True
        window.unsaved_label.setText('⚠ Unsaved changes')


def group(window, grid, row, col, title, fields, key):
    box = QGroupBox(title)
    layout = QVBoxLayout(box)

    checkbox = QCheckBox('Enabled')
    checkbox.setChecked(True)

    window.checks[key] = checkbox
    layout.addWidget(checkbox)

    for label, name, default in fields:
        spin(window, layout, label, name, default)

    grid.addWidget(box, row, col)


def spin(window, layout, label, key, default):
    row = QHBoxLayout()
    row.setSpacing(8)

    label_widget = QLabel(label)
    label_widget.setMinimumWidth(90)

    row.addWidget(label_widget)

    widget = QSpinBox()
    widget.setRange(0, 999999)
    widget.setValue(default)
    widget.setMinimumWidth(110)
    widget.setMinimumHeight(30)
    widget.setSizePolicy(
        QSizePolicy.Expanding,
        QSizePolicy.Fixed
    )
    widget.setAlignment(Qt.AlignRight)

    row.addWidget(widget, 1)
    layout.addLayout(row)

    window.values[key] = widget
