"""
Print this machine's hostname, local (LAN) IP, and public (WAN) IP.
Uses only the Python standard library.

Usage:
  python ip_info.py
  python ip_info.py --json
"""

from __future__ import annotations

import argparse
import json
import socket
import sys
import urllib.error
import urllib.request


def get_hostname() -> str:
    return socket.gethostname()


def get_local_ip() -> str:
    """Best-effort local IPv4 used for outbound traffic (typical LAN address)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "unavailable"
    finally:
        s.close()


def get_public_ip(timeout: float = 8.0) -> str | None:
    """Public IP via HTTPS; returns None if offline or service unreachable."""
    url = "https://api.ipify.org"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ip_info.py"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("ascii", errors="replace").strip()
            return text or None
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Show hostname, local IP, and public IP.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print a single JSON object instead of human-readable lines.",
    )
    args = parser.parse_args()

    hostname = get_hostname()
    local_ip = get_local_ip()
    public_ip = get_public_ip()

    if args.json:
        out = {
            "hostname": hostname,
            "local_ip": local_ip,
            "public_ip": public_ip,
        }
        print(json.dumps(out, indent=2))
        return 0

    print(f"Hostname:  {hostname}")
    print(f"Local IP:  {local_ip}")
    if public_ip:
        print(f"Public IP: {public_ip}")
    else:
        print("Public IP: (could not reach api.ipify.org — check internet / firewall)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
