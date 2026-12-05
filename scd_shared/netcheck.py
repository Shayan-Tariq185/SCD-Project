from __future__ import annotations

import argparse
import json
import sys

import httpx


def check_url(url: str, *, timeout: float = 5.0) -> dict[str, object]:
    """Bounded HTTPS connectivity probe used solely for NetworkPolicy (E11) verification."""
    try:
        with httpx.Client(timeout=timeout, follow_redirects=False, trust_env=False) as client:
            resp = client.head(url)
        return {"ok": True, "url": url, "status_code": resp.status_code}
    except httpx.HTTPError as exc:
        return {"ok": False, "url": url, "error": type(exc).__name__}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic HTTPS egress probe for E11")
    parser.add_argument("--url", default="https://api.github.com")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)
    result = check_url(args.url, timeout=args.timeout)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
