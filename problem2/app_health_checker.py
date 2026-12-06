#!/usr/bin/env python3
"""Application health checker: probes URLs and reports UP or DOWN based on the
HTTP status code (2xx/3xx = UP; 4xx/5xx, timeout or connection error = DOWN).

Usage: python3 app_health_checker.py URL [URL ...] [--timeout 5] [--insecure]
                                     [--interval 0]
Exit code is 1 if any application is DOWN. Standard library only.
"""
import argparse
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None  # report 3xx as-is instead of following


def probe(url, timeout, insecure):
    ctx = ssl.create_default_context()
    if insecure:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    opener = urllib.request.build_opener(
        NoRedirect, urllib.request.HTTPSHandler(context=ctx))
    start = time.time()
    try:
        with opener.open(url, timeout=timeout) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:  # DNS failure, refused, timeout, TLS error...
        return False, f"{type(e).__name__}: {e}", None
    ms = (time.time() - start) * 1000
    return 200 <= code < 400, f"HTTP {code}", ms


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("urls", nargs="+")
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--insecure", action="store_true",
                   help="skip TLS verification (self-signed certs)")
    p.add_argument("--interval", type=int, default=0,
                   help="seconds between rounds; 0 = run once")
    args = p.parse_args()

    while True:
        down = False
        for url in args.urls:
            up, detail, ms = probe(url, args.timeout, args.insecure)
            down |= not up
            t = f" ({ms:.0f} ms)" if ms is not None else ""
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {url} is "
                  f"{'UP' if up else 'DOWN'} - {detail}{t}")
        if not args.interval:
            sys.exit(1 if down else 0)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
