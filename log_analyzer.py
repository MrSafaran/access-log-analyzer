
import gzip


def open_log_file(filepath):
    """
    Opens standard text log files or gzip compressed log files.
    """
    if filepath.endswith('.gz'):
        return gzip.open(filepath, 'rt', encoding='utf-8', errors='replace')
    return open(filepath, 'r', encoding='utf-8', errors='replace')

