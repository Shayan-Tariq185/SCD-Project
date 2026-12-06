"""Human-only policy diagnostic. Never used by normal agent/provider traffic."""

from __future__ import annotations

import argparse
import json
import math
import signal
import socket
import ssl
import time
from urllib.parse import urlsplit

import httpx


def check_url(url: str, *, timeout: float = 5.0) -> dict[str, object]:
    """Compatibility HTTP probe; the CLI uses the human-only policy diagnostic below."""
    try:
        with httpx.Client(timeout=timeout, follow_redirects=False, trust_env=False) as client:
            resp = client.head(url)
        return {"ok": True, "url": url, "status_code": resp.status_code}
    except httpx.HTTPError as exc:
        return {"ok": False, "url": url, "error": type(exc).__name__}


def check(
    url: str, timeout: float = 5, *, resolve=socket.getaddrinfo, connect=socket.create_connection
):
    target = urlsplit(url)
    if (
        target.scheme != "https"
        or not target.hostname
        or target.username
        or target.password
        or target.query
        or target.fragment
        or target.port not in (None, 443)
        or not 1 <= timeout <= 10
    ):
        raise ValueError("Use an explicit credential-free HTTPS URL on port443 and timeout1..10")
    started = time.monotonic()
    result = {"url": url, "dns": False, "status": "DNS_FAILURE", "diagnostic_only": True}
    try:
        addresses = resolve(target.hostname, 443, type=socket.SOCK_STREAM)
        if not addresses:
            return result
        result["dns"] = True
        result["status"] = "CONNECT_FAILED"
        with connect((target.hostname, 443), timeout=timeout) as sock:
            with ssl.create_default_context().wrap_socket(sock, server_hostname=target.hostname):
                result["status"] = "REACHABLE"
    except (OSError, ssl.SSLError):
        pass  # Never expose raw exceptions/credentials; no provider request or redirect.
    result["elapsed_ms"] = round((time.monotonic() - started) * 1000)
    return result


def paired(blocked, allowed):
    return (
        blocked["url"] == allowed["url"]
        and blocked["dns"]
        and allowed["dns"]
        and blocked["status"] == "CONNECT_FAILED"
        and allowed["status"] == "REACHABLE"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--timeout", type=float, default=5)
    args = parser.parse_args()

    # Linux container diagnostic: include a bound around libc DNS resolution as well as connect/TLS.
    def expired(_signum, _frame):
        raise TimeoutError("Diagnostic deadline")

    if hasattr(signal, "SIGALRM"):
        signal.signal(signal.SIGALRM, expired)
        signal.alarm(math.ceil(args.timeout) + 1)  # type: ignore[attr-defined]
    try:
        result = check(args.url, args.timeout)
    finally:
        if hasattr(signal, "SIGALRM"):
            signal.alarm(0)  # type: ignore[attr-defined]
    print(json.dumps(result))
    raise SystemExit(0 if result["status"] == "REACHABLE" else 3)


if __name__ == "__main__":
    main()
