#!/usr/bin/env python3
"""System health monitor: checks CPU, memory, disk and process count against
thresholds and logs alerts to the console and a log file.

Usage: python3 system_health.py [--cpu 80] [--mem 80] [--disk 80] [--procs 400]
                                [--path /] [--log health.log] [--interval 0]
Exit code is 1 if any alert fired (handy for cron/CI), else 0.
Requires: pip install psutil
"""
import argparse
import logging
import sys
import time

import psutil


def check(args):
    alerts = []
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage(args.path).percent
    procs = len(psutil.pids())

    for name, value, limit, unit in (
        ("CPU usage", cpu, args.cpu, "%"),
        ("Memory usage", mem, args.mem, "%"),
        (f"Disk usage ({args.path})", disk, args.disk, "%"),
        ("Running processes", procs, args.procs, ""),
    ):
        if value > limit:
            alerts.append(f"ALERT: {name} {value}{unit} exceeds threshold {limit}{unit}")
        else:
            logging.info("OK: %s %s%s (threshold %s%s)", name, value, unit, limit, unit)
    for a in alerts:
        logging.warning(a)
    return alerts


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cpu", type=float, default=80)
    p.add_argument("--mem", type=float, default=80)
    p.add_argument("--disk", type=float, default=80)
    p.add_argument("--procs", type=int, default=400)
    p.add_argument("--path", default="/", help="filesystem path to check")
    p.add_argument("--log", default="health.log")
    p.add_argument("--interval", type=int, default=0,
                   help="seconds between checks; 0 = run once")
    args = p.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(args.log)],
    )
    while True:
        alerts = check(args)
        if not args.interval:
            sys.exit(1 if alerts else 0)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
