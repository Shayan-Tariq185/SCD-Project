"""HUMAN/JENKINS RUN ONLY: real authenticated HTTP smoke, no secrets in output."""

import argparse
import json
import math
import secrets
import statistics
import time
from urllib.parse import urlsplit

import httpx


def verify_events(client, run_id):
    def read(after=None, limit=None):
        headers = {"Last-Event-ID": after} if after else {}
        ids = []
        with client.stream("GET", "workflows/" + run_id + "/events", headers=headers) as response:
            if response.status_code != 200 or not response.headers.get(
                "content-type", ""
            ).startswith("text/event-stream"):
                raise RuntimeError("SSE route/status/content type invalid")
            for line in response.iter_lines():
                if line.startswith("id: "):
                    value = line[4:]
                    prefix, number = value.rsplit(":", 1)
                    if prefix != run_id or (ids and int(number) <= int(ids[-1].rsplit(":", 1)[1])):
                        raise RuntimeError("SSE events crossed runs or did not increase")
                    ids.append(value)
                    if limit and len(ids) >= limit:
                        break
        return ids

    first = read(limit=3)
    if len(first) < 3:
        raise RuntimeError("Not enough persisted events to check reconnect")
    later = read(first[-1])
    if not later or int(later[0].rsplit(":", 1)[1]) != int(first[-1].rsplit(":", 1)[1]) + 1:
        raise RuntimeError("SSE reconnect duplicated or skipped the next event")
    return {
        "status": "PASS",
        "first_sequence": first[0],
        "resume_after": first[-1],
        "last_sequence": later[-1],
    }


def check(base_url, expected_mode, verify_sse=False):
    url = urlsplit(base_url)
    if (
        url.scheme not in {"http", "https"}
        or url.hostname not in {"ui", "ui.idea-validator.svc", "127.0.0.1", "localhost"}
        or url.username
        or url.password
    ):
        raise ValueError("Use the internal UI service or a loopback application URL")
    name, password = "ci-" + secrets.token_hex(8), secrets.token_urlsafe(32)
    latencies = []
    with httpx.Client(
        base_url=base_url.rstrip("/") + "/",
        timeout=15,
        trust_env=False,
        follow_redirects=False,
        headers={"X-SCD-Client": "web", "Origin": "http://127.0.0.1"},
    ) as client:

        def request(method, path, body=None, status=200):
            started = time.perf_counter()
            response = client.request(
                method, path, json=body, headers={"Idempotency-Key": secrets.token_hex(16)}
            )
            latencies.append((time.perf_counter() - started) * 1000)
            if response.status_code != status:
                raise RuntimeError(
                    f"Authenticated smoke failed at {path}: HTTP{response.status_code}"
                )
            return response.json()

        request("POST", "auth/register", {"username": name, "password": password}, 201)
        login = request("POST", "auth/login", {"username": name, "password": password})
        client.headers["X-CSRF-Token"] = login["csrf_token"]
        request(
            "PUT",
            "me/profile",
            {
                "expected_version": 0,
                "skills": ["python"],
                "interests": ["education"],
                "hours_per_week": 10,
                "weeks_available": 4,
                "team_size": 2,
                "compute": "laptop",
                "goal": "portfolio",
            },
        )
        workflow_started = time.perf_counter()
        run = request(
            "POST",
            "workflows",
            {
                "profile_version": 1,
                "title": "CI authenticated validation",
                "description": "Manual coursework deadlines and completion tracking only.",
                "customer": "University students",
            },
            201,
        )
        for _ in range(90):
            run = request("GET", "workflows/" + run["id"])
            if run["state"] in {"COMPLETED", "FAILED", "CANCELLED", "WAITING_APPROVAL"}:
                break
            time.sleep(1)
        if run["state"] != "COMPLETED" or run["mode"] != expected_mode:
            raise RuntimeError("Workflow did not complete in the expected mode")
        workflow_elapsed_ms = round((time.perf_counter() - workflow_started) * 1000, 2)
        events = verify_events(client, run["id"]) if verify_sse else {"status": "NOT_RUN"}
        request("POST", "auth/logout", {})
        ordered = sorted(latencies)
        return {
            "status": "PASS",
            "kind": "AUTHENTICATED_WORKFLOW_SMOKE_ONLY",
            "mode": run["mode"],
            "run_id": run["id"],
            "spent": run["spent"],
            "sse": events,
            "latency_ms": {
                "request_count": len(ordered),
                "median": round(statistics.median(ordered), 2),
                "p95_nearest_rank": round(ordered[math.ceil(0.95 * len(ordered)) - 1], 2),
                "max": round(max(ordered), 2),
            },
            "workflow_elapsed_ms": workflow_elapsed_ms,
            "private_credentials_saved": False,
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8080/api")
    parser.add_argument("--expect-mode", choices=["replay", "live"], default="replay")
    parser.add_argument("--verify-sse", action="store_true")
    args = parser.parse_args()
    result = check(args.base_url, args.expect_mode, args.verify_sse)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
