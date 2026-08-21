#!/usr/bin/env python3
"""
Log File Analyzer
------------------
Analyzes a web server access log (Apache/Nginx "combined" or "common" format)
and produces a summarized report:
  - Total requests
  - Count of 404 (and other 4xx/5xx) errors
  - Most requested pages
  - IP addresses with the most requests

Usage:
    python3 log_file_analyzer.py /path/to/access.log [--top N]

If no log file is available, run with --demo to analyze a small
bundled sample so the script can be demonstrated end-to-end.
"""

import argparse
import re
from collections import Counter

# Matches common/combined log format, e.g.:
# 127.0.0.1 - - [10/Oct/2023:13:55:36 -0700] "GET /index.html HTTP/1.1" 200 2326
LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<size>\S+)'
)

DEMO_LOG_LINES = [
    '203.0.113.10 - - [10/Oct/2023:13:55:36 -0700] "GET /index.html HTTP/1.1" 200 2326',
    '203.0.113.10 - - [10/Oct/2023:13:55:40 -0700] "GET /about.html HTTP/1.1" 200 1200',
    '198.51.100.4 - - [10/Oct/2023:13:56:01 -0700] "GET /missing.html HTTP/1.1" 404 512',
    '198.51.100.4 - - [10/Oct/2023:13:56:05 -0700] "GET /index.html HTTP/1.1" 200 2326',
    '192.0.2.7 - - [10/Oct/2023:13:56:10 -0700] "POST /login HTTP/1.1" 500 128',
    '192.0.2.7 - - [10/Oct/2023:13:56:15 -0700] "GET /old-page.html HTTP/1.1" 404 400',
    '203.0.113.10 - - [10/Oct/2023:13:56:20 -0700] "GET /index.html HTTP/1.1" 200 2326',
]


def parse_lines(lines):
    parsed = []
    unparsed = 0
    for line in lines:
        match = LOG_PATTERN.match(line)
        if match:
            parsed.append(match.groupdict())
        else:
            unparsed += 1
    return parsed, unparsed


def analyze(entries, top_n=5):
    status_counter = Counter(e["status"] for e in entries)
    path_counter = Counter(e["path"] for e in entries)
    ip_counter = Counter(e["ip"] for e in entries)

    error_4xx_5xx = {code: count for code, count in status_counter.items() if code.startswith(("4", "5"))}
    count_404 = status_counter.get("404", 0)

    report = {
        "total_requests": len(entries),
        "status_code_breakdown": dict(status_counter),
        "count_404": count_404,
        "4xx_5xx_errors": error_4xx_5xx,
        "top_pages": path_counter.most_common(top_n),
        "top_ips": ip_counter.most_common(top_n),
    }
    return report


def print_report(report, unparsed):
    print("=" * 60)
    print("LOG FILE ANALYSIS REPORT")
    print("=" * 60)
    print(f"Total requests parsed : {report['total_requests']}")
    if unparsed:
        print(f"Lines skipped (bad format): {unparsed}")
    print(f"404 errors             : {report['count_404']}")
    print("\nAll 4xx/5xx status codes:")
    for code, count in sorted(report["4xx_5xx_errors"].items()):
        print(f"  {code}: {count}")

    print("\nTop requested pages:")
    for path, count in report["top_pages"]:
        print(f"  {path}: {count} requests")

    print("\nTop IP addresses by request count:")
    for ip, count in report["top_ips"]:
        print(f"  {ip}: {count} requests")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="Analyze Apache/Nginx access logs")
    parser.add_argument("logfile", nargs="?", help="Path to the access log file")
    parser.add_argument("--top", type=int, default=5, help="How many top pages/IPs to show (default: 5)")
    parser.add_argument("--demo", action="store_true", help="Run against a small bundled sample log")
    args = parser.parse_args()

    if args.demo or not args.logfile:
        lines = DEMO_LOG_LINES
        print("(Running in --demo mode with a bundled sample log)\n")
    else:
        with open(args.logfile, "r", errors="ignore") as f:
            lines = f.readlines()

    entries, unparsed = parse_lines(lines)
    report = analyze(entries, top_n=args.top)
    print_report(report, unparsed)


if __name__ == "__main__":
    main()
