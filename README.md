# Access Log Analyzer CLI Tool 🚀

A high-performance, memory-efficient Command Line Interface (CLI) tool written in pure Python to parse and analyze web server access logs (Combined Log Format).

---

## 🛠 Features

- **Memory Efficient (Streaming):** Reads log files line-by-line using standard Python generators to keep the memory footprint under 20 MB, even for multi-gigabyte log files.
- **Robust & Fault Tolerant:** Gracefully handles malformed or corrupt log lines ("dirty logs") without crashing, keeping an accurate count of rejected lines.
- **Compressed File Support:** Transparently reads both standard `.log` text files and `.gz` compressed log archives.
- **Core Analytics Output:**
  - Total request count & execution time
  - Malformed line count
  - Unique visitor IP count
  - Top 10 most visited endpoints
  - Total error rate percentage (HTTP Status 4xx & 5xx)
  - Hourly request distribution breakdown
- **CLI Options:** Supports structured `--json` output format alongside standard readable terminal reports.

---

## 🚀 How to Run

This script uses **Python Standard Library only**. No external packages (`pip install`) are required.

### 1. Basic Usage
To run the analyzer on a standard log file:
```bash
python log_analyzer.py access.log
```

### 2. Compressed Gzip File Support
To analyze a `.gz` compressed log file directly:
```bash
python log_analyzer.py access.log.gz
```

### 3. JSON Output Format
To output the results in a structured JSON format:
```bash
python log_analyzer.py access.log --json
```

### 4. Running Unit Tests
To execute the automated unit tests:
```bash
python -m unittest test_analyzer.py
```

---

## ⚙️ Technical Decisions & Architecture

- **Pure Python Standard Library:**
  - Avoided external dependencies like `pandas` to ensure zero setup overhead and instant execution startup times. Used `collections.Counter` for fast, C-optimized frequency counting.
- **Regex Parsing with Named Groups:**
  - Using string `split(" ")` fails on real-world log entries due to spaces in User-Agents or request URLs. A compiled Regular Expression (`LOG_PATTERN`) with Named Groups was chosen for precise extraction and maximum efficiency across half a million lines.
- **Stream Processing (`for line in f`):**
  - Instead of loading the entire file into RAM via `f.readlines()`, the script iterates over the file handle line-by-line. This guarantees constant $O(1)$ memory complexity regardless of the input file size.

## 📊 Sample Execution Metrics

Tested on a sample log containing 495,044 lines:
- **Execution Time:** ~1.15 seconds
- **Memory Consumption:** < 20 MB
- **Malformed Lines Detected:** 4,956 lines
- **Error Rate (4xx/5xx):** 10.32%