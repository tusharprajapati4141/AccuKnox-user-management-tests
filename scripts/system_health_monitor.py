#!/usr/bin/env python3
"""
System Health Monitoring Script
--------------------------------
Monitors CPU usage, memory usage, disk space, and running processes on a
Linux system. If any metric crosses its threshold, an alert is written to
the console and to a log file.

Usage:
    python3 system_health_monitor.py [--interval SECONDS] [--once]

Requires:
    pip install psutil
"""

import argparse
import logging
import time
from datetime import datetime

try:
    import psutil
except ImportError:
    raise SystemExit("Missing dependency. Install it with: pip install psutil")

# ---- Thresholds (tweak as needed) -----------------------------------------
CPU_THRESHOLD = 80.0      # percent
MEMORY_THRESHOLD = 80.0   # percent
DISK_THRESHOLD = 80.0     # percent, checked on '/'
TOP_N_PROCESSES = 5       # processes to log by CPU usage

LOG_FILE = "system_health.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("health-monitor")


def check_cpu():
    usage = psutil.cpu_percent(interval=1)
    if usage > CPU_THRESHOLD:
        logger.warning(f"ALERT: CPU usage high -> {usage}% (threshold {CPU_THRESHOLD}%)")
    else:
        logger.info(f"CPU usage OK -> {usage}%")
    return usage


def check_memory():
    mem = psutil.virtual_memory()
    if mem.percent > MEMORY_THRESHOLD:
        logger.warning(f"ALERT: Memory usage high -> {mem.percent}% (threshold {MEMORY_THRESHOLD}%)")
    else:
        logger.info(f"Memory usage OK -> {mem.percent}%")
    return mem.percent


def check_disk(path="/"):
    disk = psutil.disk_usage(path)
    if disk.percent > DISK_THRESHOLD:
        logger.warning(f"ALERT: Disk usage high on {path} -> {disk.percent}% (threshold {DISK_THRESHOLD}%)")
    else:
        logger.info(f"Disk usage OK on {path} -> {disk.percent}%")
    return disk.percent


def top_processes(n=TOP_N_PROCESSES):
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: x.get("cpu_percent") or 0, reverse=True)
    top = procs[:n]
    logger.info(f"Top {n} processes by CPU: " +
                ", ".join(f"{p['name']}(pid={p['pid']}, cpu={p['cpu_percent']}%)" for p in top))
    return top


def run_once():
    logger.info(f"--- Health check at {datetime.now().isoformat()} ---")
    check_cpu()
    check_memory()
    check_disk()
    top_processes()


def main():
    parser = argparse.ArgumentParser(description="Linux system health monitor")
    parser.add_argument("--interval", type=int, default=60,
                         help="Seconds between checks when running continuously (default: 60)")
    parser.add_argument("--once", action="store_true",
                         help="Run a single check and exit (useful for cron)")
    args = parser.parse_args()

    if args.once:
        run_once()
        return

    logger.info(f"Starting continuous monitoring every {args.interval}s. Press Ctrl+C to stop.")
    try:
        while True:
            run_once()
            time.sleep(args.interval)
    except KeyboardInterrupt:
        logger.info("Monitoring stopped by user.")


if __name__ == "__main__":
    main()
