import argparse
import gzip
import json
import re
import sys
import time
from collections import Counter

# Compiled Regular Expression for Combined Log Format.
# Extracts IP address, timestamp, endpoint, and HTTP status code.
LOG_PATTERN = re.compile(
    r'^(?P<ip>\S+)\s+\S+\s+\S+\s+\['
    r'(?P<timestamp>[^\]]+)\]\s+"'
    r'\S+\s+(?P<endpoint>\S+)\s+HTTP/[0-9\.]+"\s+'
    r'(?P<status>\d{3})'
)


def open_log_file(filepath):
    """
    Opens standard text log files or gzip compressed log files.
    """
    if filepath.endswith('.gz'):
        return gzip.open(filepath, 'rt', encoding='utf-8', errors='replace')
    return open(filepath, 'r', encoding='utf-8', errors='replace')


def parse_log_line(line):
    """
    Parses a single log line using regex.
    Returns a dictionary of parsed fields if valid, or None if malformed.
    """
    match = LOG_PATTERN.match(line.strip())
    if not match:
        return None
    
    data = match.groupdict()
    # Extract the hour key for time distribution (e.g., "01/Jun/2026 09:00")
    raw_ts = data['timestamp']
    hour_key = raw_ts.split(':')[0] + ' ' + raw_ts.split(':')[1] + ':00'
    
    return {
        'ip': data['ip'],
        'endpoint': data['endpoint'],
        'status': int(data['status']),
        'hour': hour_key
    }