"""Offline analysis of actual metrics-server samples; recommendations are never applied."""

import math
import re
from collections import defaultdict


def quantity(value: str, cpu=False):
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(n|u|m|Ki|Mi|Gi|Ti|K|M|G)?", value)
    if not match:
        raise ValueError("Unknown metrics quantity")
    number, unit = float(match[1]), match[2] or ""
    if cpu:
        return number * {"": 1000, "m": 1, "u": 0.001, "n": 0.000001}[unit]
    return (
        number
        * {
            "": 1,
            "Ki": 1024,
            "Mi": 1024**2,
            "Gi": 1024**3,
            "Ti": 1024**4,
            "K": 1000,
            "M": 1000**2,
            "G": 1000**3,
        }[unit]
        / 1024**2
    )


def summarize(samples):
    rows = defaultdict(list)
    if len(samples) < 3:
        raise ValueError("Collect at least three real metrics snapshots")
    for sample in samples:
        if not sample.get("items"):
            raise ValueError("Empty metrics snapshot is not resource evidence")
        for pod in sample["items"]:
            for container in pod["containers"]:
                rows[(pod["metadata"]["name"], container["name"])].append(
                    {
                        "cpu_m": quantity(container["usage"]["cpu"], True),
                        "memory_mib": quantity(container["usage"]["memory"]),
                    }
                )
    report = []
    for (pod, container), values in sorted(rows.items()):
        peak_cpu = max(v["cpu_m"] for v in values)
        peak_ram = max(v["memory_mib"] for v in values)
        report.append(
            {
                "pod": pod,
                "container": container,
                "samples": len(values),
                "peak_cpu_m": peak_cpu,
                "peak_memory_mib": peak_ram,
                "provisional_request_cpu_m": max(25, math.ceil(peak_cpu * 1.25)),
                "provisional_request_memory_mib": max(32, math.ceil(peak_ram * 1.25)),
                "provisional_limit_memory_mib": max(64, math.ceil(peak_ram * 1.75)),
            }
        )
    return {
        "observed": report,
        "auto_applied": False,
        "limitation": "Sample peaks are not guarantees; include startup/build/model peaks and node headroom before changing limits",
    }
