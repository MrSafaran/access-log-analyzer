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

def analyze_log(filepath):
    """
    Processes the log file line-by-line (streaming) to optimize memory usage.
    Aggregates metrics for requests, unique IPs, top endpoints, and error rates.
    """
    start_time = time.time()
    
    total_requests = 0
    malformed_lines = 0
    ip_counter = Counter()
    endpoint_counter = Counter()
    status_counter = Counter()
    hourly_counter = Counter()

    # Read line-by-line  
    with open_log_file(filepath) as f:
        for line in f:
            parsed = parse_log_line(line)
            if not parsed:
                malformed_lines += 1
                continue
            
            total_requests += 1
            ip_counter[parsed['ip']] += 1
            endpoint_counter[parsed['endpoint']] += 1
            status_counter[parsed['status']] += 1
            hourly_counter[parsed['hour']] += 1

    elapsed_time = time.time() - start_time
    
    # Calculate total error rate (HTTP status codes 4xx and 5xx)
    error_count = sum(count for status, count in status_counter.items() if status >= 400)
    error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0.0

    return {
        'elapsed_time_sec': round(elapsed_time, 4),
        'total_requests': total_requests,
        'malformed_lines': malformed_lines,
        'unique_ips_count': len(ip_counter),
        'top_endpoints': endpoint_counter.most_common(10),
        'error_rate_pct': round(error_rate, 2),
        'hourly_distribution': sorted(hourly_counter.items())
    }

def print_cli_report(results):
    """
    Prints a clean, formatted report to the terminal.
    """
    print("=" * 50)
    print("               * LOG ANALYSIS REPORT *               ")
    print("=" * 50)
    print(f"Execution Time   : {results['elapsed_time_sec']} seconds")
    print(f"Total Requests   : {results['total_requests']:,}")
    print(f"Malformed Lines  : {results['malformed_lines']:,}")
    print(f"Unique IPs       : {results['unique_ips_count']:,}")
    print(f"Error Rate (4x/5x): {results['error_rate_pct']}%")
    print("-" * 50)

    print("\n Top 10 Most Visited Endpoints:")
    for ep, count in results['top_endpoints']:
        print(f"  - {ep:<35} {count:,} hits")

    print("\n Hourly Request Distribution:")
    for hour, count in results['hourly_distribution']:
        print(f"  - {hour} : {count:,} requests")

    print("=" * 50)


def main():
    """
    Command Line Interface.
    """
    parser = argparse.ArgumentParser(description="Simple & Efficient Access Log Analyzer")
    parser.add_argument("logfile", help="Path to the access log file (.log or .gz)")
    parser.add_argument("--json", action="store_true", help="Output summary in JSON format")

    args = parser.parse_args()

    try:
        results = analyze_log(args.logfile)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print_cli_report(results)
    except FileNotFoundError:
        print(f"Error: File '{args.logfile}' not found.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()