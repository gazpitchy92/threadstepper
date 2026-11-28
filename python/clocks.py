
import psutil


def get_cpu_frequency():
    try:
        return psutil.cpu_freq()
    except Exception:
        return None


def format_cpu_frequency(freq):
    if not freq:
        return 'N/A'

    return f'{freq.min / 1000:.3f}–{freq.max / 1000:.3f} GHz'


def format_current_clock(freq):
    if not freq:
        return 'N/A'

    return f'{freq.current / 1000:.2f} GHz'


def update_clock_display(freq, frequency_label, clock_card):
    frequency_label.setText(format_cpu_frequency(freq))
    clock_card.value.setText(format_current_clock(freq))
