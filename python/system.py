
import platform
import re
from pathlib import Path

import psutil

from python import clocks, logs


def refresh_system(window):
    window.os_label.setText(
        f'{platform.system()} {platform.release()}'
    )

    try:
        with open('/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor') as file:
            governor = file.read().strip()
    except OSError:
        governor = 'N/A'

    window.governor_label.setText(governor)

    try:
        cpu_model = next(
            (
                line.split(':', 1)[1].strip()
                for line in Path('/proc/cpuinfo').read_text().splitlines()
                if line.startswith('model name')
            ),
            'Unknown'
        )

        if 'Ryzen' in cpu_model:
            cpu_model = re.sub(r'Ryzen\s*', '', cpu_model)
            cpu_model = re.sub(r'\d+-Core\s*', '', cpu_model)
            cpu_model = re.sub(r'Processor\s*', '', cpu_model)
            cpu_model = re.sub(r'\b\d\b\s*', '', cpu_model)

        window.model_label.setText(cpu_model.strip())

    except OSError:
        window.model_label.setText('Unknown')

    window.system_label.setText('System information loaded')

    window.cores_label.setText(
        f'{psutil.cpu_count(logical=False)}/{psutil.cpu_count(logical=True)}'
    )

    freq = clocks.get_cpu_frequency()

    clocks.update_clock_display(
        freq,
        window.cpu_freq,
        window.clock_card
    )

    logs.update_temperature_display(window)
