"""Offline platform planning/validation. No Git, container or cluster commands here."""

import argparse
import json
import math
import re
from pathlib import Path

SHA = re.compile(r"^[0-9a-f]{40}$")
NAME = re.compile(r"^[a-z][a-z0-9-]{0,40}$")


class GateError(ValueError):
    pass


def local_path(root: Path, value: str) -> Path:
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()):
        raise GateError("Handoff path escapes repository")
    return path


def load(path: Path):
    if not path.is_file():
        raise GateError(f"Required handoff/report missing: {path.name}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def inventory(root: Path, mode: str):
    if mode not in {"owned-replay", "full"}:
        raise GateError("Unknown deployment mode")
    config = load(root / "config/platform.json")
    images = load(root / "config/images.json")["owned"]
    if {i["name"] for i in images} != set(config["owned_services"]):
        raise GateError("Owned image inventory does not match the platform")
    for item in images:
        if not NAME.fullmatch(item["name"]) or not local_path(root, item["dockerfile"]).is_file():
            raise GateError("Invalid image name or missing Dockerfile")
    if mode == "owned-replay":
        return {"mode": mode, "live_acceptance": False, "images": images, "config": config}
    handoff = load(local_path(root, config["partner_handoff"]))
    if handoff.get("schema_version") != "1" or handoff.get("acknowledged_by_both") is not True:
        raise GateError("Partner platform handoff needs both humans' acknowledgement")
    partner = handoff.get("images", [])
    expected = set(config["partner_services"] + config["partner_jobs"])
    if {i["name"] for i in partner} != expected or len(partner) != len(expected):
        raise GateError("Full deployment must account for every partner module/job")
    for item in partner:
        if not NAME.fullmatch(item["name"]) or not local_path(root, item["dockerfile"]).is_file():
            raise GateError("Partner Dockerfile missing or path invalid")
        if item.get("execution") not in {"service", "kubernetes-job", "colab-job"}:
            raise GateError("Declare each partner module's execution route")
        if item["name"] == "finetune" and item["execution"] != "colab-job":
            raise GateError("GPU training belongs to the approved Colab route")
    for field in (
        "kustomize_directory",
        "knowledge_migration_manifest",
        "model_import_manifest",
        "evaluation_job_manifest",
        "ingestion_cronjob_manifest",
        "model_manifest",
        "snapshot_manifest",
    ):
        if not local_path(root, handoff[field]).exists():
            raise GateError(f"Missing partner handoff asset: {field}")
    return {
        "mode": mode,
        "live_acceptance": True,
        "images": images + partner,
        "config": config,
        "partner": handoff,
    }


def branch_gate(branch: str, sha: str, validation_only: bool, approval=None):
    if not SHA.fullmatch(sha):
        raise GateError("Delivery requires the exact full commit SHA")
    if validation_only:
        return "VALIDATION_ONLY"
    if branch == "dev":
        return "DEV_INTEGRATION"
    if branch == "main":
        if (
            not approval
            or approval.get("release_main_sha") != sha
            or not SHA.fullmatch(approval.get("accepted_dev_sha", ""))
        ):
            raise GateError("Main seed/unapproved SHA cannot be released")
        members = approval.get("approvers", [])
        if (
            len(members) != 2
            or len(set(members)) != 2
            or not all(isinstance(v, str) and v.strip() for v in members)
        ):
            raise GateError("Both humans must approve final release readiness")
        return "MAIN_RELEASE"
    raise GateError("Member/unknown branches cannot deploy")


def full_gate(report, sha):
    required = {"retrieval", "behavior", "model", "budget", "security", "schema", "images"}
    if (
        report.get("commit") != sha
        or report.get("mode") != "live"
        or set(report.get("checks", {})) != required
        or any(report["checks"][key] != "PASS" for key in required)
    ):
        raise GateError("Full predeploy gates missing, stale, failing or replay-only")
    if not re.fullmatch(r"[0-9a-f]{64}", report.get("model_artifact_sha256", "")):
        raise GateError("Real model artifact provenance required")


def compare_nightly(current, baseline):
    if not baseline.get("metrics"):
        raise GateError("Nightly baseline needs actual reviewed metric thresholds")
    if current.get("kind") != "REAL_FULL_EVALUATION" or baseline.get("kind") != current.get("kind"):
        raise GateError("Nightly comparison requires real full evaluation, not synthetic fixtures")
    if not re.fullmatch(r"[0-9a-f]{64}", current.get("dataset_sha256", "")) or current.get(
        "dataset_sha256"
    ) != baseline.get("dataset_sha256"):
        raise GateError("Nightly dataset changed; a reviewed baseline is required")
    if current.get("cases", 0) < baseline.get("cases", 1):
        raise GateError("Nightly evaluation silently dropped cases")
    for name, rule in baseline["metrics"].items():
        value = current["metrics"].get(name)
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
        ):
            raise GateError("Nightly metric missing or invalid")
        if (
            rule["direction"] not in {"min", "max"}
            or not math.isfinite(rule["value"])
            or not math.isfinite(rule["tolerance"])
            or rule["tolerance"] < 0
        ):
            raise GateError("Invalid baseline rule")
        if rule["direction"] == "min" and value < rule["value"] - rule["tolerance"]:
            raise GateError(f"Nightly metric regressed: {name}")
        if rule["direction"] == "max" and value > rule["value"] + rule["tolerance"]:
            raise GateError(f"Nightly harmful metric regressed: {name}")
    return {"status": "PASS", "kind": current["kind"], "cases": current["cases"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["owned-replay", "full"], default="owned-replay")
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    try:
        result = inventory(args.root, args.mode)
        print(
            json.dumps(
                {
                    "status": "PASS",
                    "mode": result["mode"],
                    "image_count": len(result["images"]),
                    "live_acceptance": result["live_acceptance"],
                }
            )
        )
    except (GateError, KeyError, ValueError) as error:
        parser.exit(2, f"Platform gate failed: {error}\n")


if __name__ == "__main__":
    main()
