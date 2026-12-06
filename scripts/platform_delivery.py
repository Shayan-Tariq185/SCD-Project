"""HUMAN/JENKINS RUN ONLY: Git, Docker, registry and cluster orchestration.

Importing this file does not run commands. Tests use the pure scd_shared modules.
"""

import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from scd_shared.delivery import (
    RESTORABLE,
    DeliveryFailure,
    clean_resource,
    release_identity,
    rollback_demo_guard,
    rollout,
    verify_restored_identity,
)
from scd_shared.platform import branch_gate, compare_nightly, full_gate, inventory, load

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "artifacts/ci"


def command(args, *, stdin=None, capture=True, timeout=600):
    result = subprocess.run(
        args, cwd=ROOT, input=stdin, text=True, capture_output=capture, timeout=timeout, check=False
    )
    if result.returncode:
        # Do not echo raw env/stderr, which can contain a credential or Kubernetes Secret.
        raise RuntimeError(f"Command failed ({result.returncode}): {args[0]} {args[1]}")
    return result.stdout if capture else ""


def kubectl(*args, body=None):
    return command(["kubectl", "-n", "idea-validator", *args], stdin=body)


def save(name, value):
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def current_sha():
    sha = command(["git", "rev-parse", "HEAD"]).strip()
    branch = os.environ["SCD_BRANCH"]
    remote = command(["git", "rev-parse", f"refs/remotes/origin/{branch}"]).strip()
    if sha != remote:
        raise ValueError("Checkout is not the exact configured remote branch head")
    return sha


def render(plan, sha):
    pushed = load(REPORTS / "image-manifest.json")
    if pushed["commit"] != sha:
        raise ValueError("Image manifest does not match checkout")
    with tempfile.TemporaryDirectory(prefix="scd-render-") as directory:
        overlay = Path(directory)
        # Kustomize directory roots must be relative even with LoadRestrictionsNone.
        resources = [os.path.relpath(ROOT / "k8s/base", overlay)]
        if plan["mode"] == "full":
            resources.append(os.path.relpath(ROOT / plan["partner"]["kustomize_directory"], overlay))
        config = plan["config"]
        data = {
            "apiVersion": "kustomize.config.k8s.io/v1beta1",
            "kind": "Kustomization",
            "namespace": "idea-validator",
            "resources": resources,
            "images": [
                {
                    "name": "scd/" + i["name"],
                    "newName": config["registry"] + "/" + config["image_prefix"] + i["name"],
                    "newTag": sha,
                    "digest": pushed["images"][i["name"]]["digest_ref"].split("@", 1)[1],
                }
                for i in plan["images"]
            ],
        }
        (overlay / "kustomization.yaml").write_text(json.dumps(data), encoding="utf-8")
        yaml = command(
            ["kubectl", "kustomize", str(overlay), "--load-restrictor=LoadRestrictionsNone"]
        )
        decoded = json.loads(
            kubectl("apply", "--dry-run=client", "-f", "-", "-o", "json", body=yaml)
        )
    items = decoded.get("items", [decoded])
    for item in items:
        if item["kind"] == "ConfigMap" and item["metadata"]["name"] == "scaffold-config":
            item["data"]["WORKFLOW_MODE"] = "live" if plan["mode"] == "full" else "replay"
        if item["kind"] == "Job":
            item["metadata"]["name"] = (
                item["metadata"]["name"][:24] + "-" + sha[:12] + "-" + os.environ["BUILD_NUMBER"]
            )
            item["spec"]["ttlSecondsAfterFinished"] = 86400
        if item["kind"] in {"Deployment", "StatefulSet", "Job", "CronJob"}:
            spec = item["spec"]
            pod = (
                spec["jobTemplate"]["spec"]["template"]["spec"]
                if item["kind"] == "CronJob"
                else spec["template"]["spec"]
            )
            pod["imagePullSecrets"] = [{"name": "registry-auth"}]
    if plan["mode"] == "full":
        names = {
            item["metadata"]["name"]
            for item in items
            if item["kind"] in {"Deployment", "StatefulSet"}
        }
        expected = set(plan["config"]["owned_services"] + plan["config"]["partner_services"])
        if not expected <= names:
            raise ValueError("Full render omitted a required service module")
        stages = {
            item["metadata"].get("labels", {}).get("scd.stage")
            for item in items
            if item["kind"] == "Job"
        }
        if not {"migration", "knowledge-migration", "model-import"} <= stages:
            raise ValueError("Full render omitted a migration/model-import stage")
        if not any(item["kind"] == "CronJob" for item in items):
            raise ValueError("Full render omitted ingestion scheduling")
    return items


class Kube:
    def verify_restored(self, previous):
        observed = json.loads(kubectl("get", "deployments,statefulsets,configmaps", "-o", "json"))["items"]
        verify_restored_identity(previous, observed)
        save("rollback-restored-release.json", observed)

    def snapshot(self):
        data = json.loads(
            kubectl(
                "get",
                "deployments,statefulsets,configmaps,services,ingresses,networkpolicies,hpa",
                "-o",
                "json",
            )
        )
        items = [
            clean_resource(i) for i in data["items"] if i["metadata"]["name"] != "kube-root-ca.crt"
        ]
        deployments = {item["metadata"]["name"] for item in items if item["kind"] == "Deployment"}
        if not {"ui", "gateway", "profile", "verdict", "orchestrator", "ideation"} <= deployments:
            raise ValueError(
                "A verified initial owned release is required before automated recovery"
            )
        self.wait(items)
        old_mode = next(
            (
                item.get("data", {}).get("WORKFLOW_MODE")
                for item in items
                if item["kind"] == "ConfigMap" and item["metadata"]["name"] == "scaffold-config"
            ),
            None,
        )
        if old_mode not in {"live", "replay"}:
            raise ValueError("Previous release mode is unknown")
        os.environ["SCD_RECOVERY_MODE"] = old_mode
        try:
            smoke()
            save("previous-release-smoke.json", load(REPORTS / "authenticated-smoke.json"))
        finally:
            os.environ.pop("SCD_RECOVERY_MODE", None)
        # Includes prior configs/pod specifications; no Secrets or persistent data are fetched.
        save("previous-release.json", items)
        return items

    def dry_run(self, items):
        kubectl(
            "apply",
            "--dry-run=server",
            "-f",
            "-",
            body=json.dumps({"apiVersion": "v1", "kind": "List", "items": items}),
        )

    def apply(self, items):
        kubectl(
            "apply",
            "-f",
            "-",
            body=json.dumps({"apiVersion": "v1", "kind": "List", "items": items}),
        )

    def wait(self, items):
        for item in items:
            name, kind = item["metadata"]["name"], item["kind"]
            if kind in {"Deployment", "StatefulSet"}:
                kubectl("rollout", "status", f"{kind.lower()}/{name}", "--timeout=300s")
            elif kind == "Job":
                kubectl("wait", "--for=condition=complete", f"job/{name}", "--timeout=900s")

    def restore(self, previous, attempted):
        for item in previous:
            if item["kind"] == "ConfigMap" and item["metadata"]["name"] == "scaffold-config":
                os.environ["SCD_RECOVERY_MODE"] = item.get("data", {}).get("WORKFLOW_MODE", "live")
        self.apply(previous)
        old = {(i["kind"], i["metadata"]["name"]) for i in previous}
        for item in attempted:
            key = (item["kind"], item["metadata"]["name"])
            if item["kind"] in RESTORABLE and key not in old:
                kubectl(
                    "delete", item["kind"].lower(), item["metadata"]["name"], "--ignore-not-found"
                )
        # Schema/data/model artifacts are forward-compatible provisioning, never auto-downgraded/deleted.


def smoke():
    mode = os.getenv("SCD_RECOVERY_MODE") or (
        "live" if os.getenv("SCD_DELIVERY_MODE") == "full" else "replay"
    )
    result = command(
        [
            "python",
            "-m",
            "scripts.smoke_http",
            "--base-url",
            "http://ui.idea-validator.svc/api",
            "--expect-mode",
            mode,
            "--verify-sse",
        ],
        timeout=180,
    )
    save("authenticated-smoke.json", json.loads(result))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=["guard", "predeploy", "images", "deploy", "nightly", "negative"]
    )
    parser.add_argument("--mode", choices=["owned-replay", "full"], default="owned-replay")
    parser.add_argument("--validation-only", action="store_true")
    args = parser.parse_args()
    os.chdir(ROOT)
    sha = current_sha()
    if not re.fullmatch(r"[0-9]+", os.environ.get("BUILD_NUMBER", "")):
        raise ValueError("Numeric Jenkins build number required")
    approval_file = os.getenv("SCD_RELEASE_APPROVAL_FILE")
    approval = load(Path(approval_file)) if approval_file else None
    role = branch_gate(os.environ["SCD_BRANCH"], sha, args.validation_only, approval)
    rollback_demo_value = os.getenv("SCD_ROLLBACK_DEMO", "false")
    if rollback_demo_value not in {"true", "false"}:
        raise ValueError("SCD_ROLLBACK_DEMO must be true or false")
    rollback_demo = rollback_demo_value == "true"
    if rollback_demo:
        rollback_demo_guard(os.environ["SCD_BRANCH"], args.mode, args.validation_only,
                            os.getenv("SCD_NIGHTLY", "false") == "true")
    if os.environ["SCD_BRANCH"] == "main" and args.mode != "full":
        raise ValueError("Main cannot release replay mode")
    if args.action == "guard":
        save(
            "branch-guard.json",
            {"commit": sha, "branch": os.environ["SCD_BRANCH"], "role": role, "mode": args.mode},
        )
        return
    if args.action == "negative":
        # Deliberately invalid SHA exercises the real gate, not a fabricated exit1.
        branch_gate("dev", "invalid-sha", False)
        return
    if args.validation_only:
        raise ValueError("Validation-only run cannot build/push/deploy/evaluate")
    plan = inventory(ROOT, args.mode)
    if args.action == "predeploy":
        if args.mode != "full":
            raise ValueError("Partner predeploy gates apply to full mode only")
        gate_command = plan["partner"].get("gate_command", [])
        if (
            len(gate_command) < 3
            or gate_command[:2] != ["python", "-m"]
            or not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_.]+", gate_command[2])
            or not all(isinstance(arg, str) for arg in gate_command)
        ):
            raise ValueError("Partner must supply a reviewed Python module gate command")
        command(gate_command, capture=False, timeout=1200)
        full_gate(load(ROOT / plan["config"]["full_gate_report"]), sha)
        return
    if args.mode == "full":
        full_gate(load(ROOT / plan["config"]["full_gate_report"]), sha)
    if args.action == "images":
        if rollback_demo:
            old = release_identity(Kube().snapshot(), verified=True)
            if old["commit"] == sha:
                raise ValueError("Rollback demo needs a new dev SHA; current SHA is already deployed")
        manifest = {"commit": sha, "images": {}}
        for image in plan["images"]:
            name = (
                plan["config"]["registry"]
                + "/"
                + plan["config"]["image_prefix"]
                + image["name"]
                + ":"
                + sha
            )
            command(
                ["docker", "build", "--label", "org.opencontainers.image.revision=" + sha,
                 "-f", image["dockerfile"], "-t", name, "."],
                capture=False,
                timeout=1800,
            )
            report = REPORTS / ("scan-" + image["name"] + ".json")
            REPORTS.mkdir(parents=True, exist_ok=True)
            command(
                [
                    "trivy",
                    "image",
                    "--scanners",
                    "vuln",
                    "--severity",
                    "HIGH,CRITICAL",
                    "--exit-code",
                    "1",
                    "--format",
                    "json",
                    "--output",
                    str(report),
                    name,
                ],
                capture=False,
                timeout=900,
            )
        # Push only after every image scan passed; never promote a partially scanned set.
        for image in plan["images"]:
            name = (
                plan["config"]["registry"]
                + "/"
                + plan["config"]["image_prefix"]
                + image["name"]
                + ":"
                + sha
            )
            command(["docker", "push", name], capture=False, timeout=900)
            repository = name.rsplit(":", 1)[0]
            references = json.loads(
                command(["docker", "image", "inspect", name, "--format", "{{json .RepoDigests}} "])
            )
            reference = next(
                (value for value in references if value.startswith(repository + "@sha256:")), None
            )
            if not reference or not re.fullmatch(
                r"sha256:[0-9a-f]{64}", reference.split("@", 1)[1]
            ):
                raise ValueError("Pushed registry digest was not available")
            manifest["images"][image["name"]] = {"digest_ref": reference}
        save("image-manifest.json", manifest)
    elif args.action == "deploy":
        items = render(plan, sha)
        manifest = load(REPORTS / "image-manifest.json")
        receipt = {
            "apiVersion": "v1",
            "kind": "ConfigMap",
            "metadata": {
                "name": "scd-release-images",
                "namespace": "idea-validator",
                "labels": {"scd.stage": "application"},
            },
            "data": {"manifest.json": json.dumps({**manifest, "verified": False})},
        }
        items.append(receipt)
        save("desired-release.json", items)

        def commit_receipt():
            receipt["data"]["manifest.json"] = json.dumps({**manifest, "verified": True})
            Kube().apply([receipt])

        def deployment_smoke():
            smoke()
            if rollback_demo:
                name = ("rollback-restored-smoke.json" if os.getenv("SCD_RECOVERY_MODE")
                        else "rollback-attempted-smoke.json")
                save(name, load(REPORTS / "authenticated-smoke.json"))

        try:
            report = rollout(Kube(), items, deployment_smoke, commit_receipt, rollback_demo=rollback_demo)
        except DeliveryFailure as error:
            save("delivery.json", {**error.report, "commit": sha, "mode": args.mode})
            raise
        save(
            "delivery.json",
            {**report, "commit": sha, "mode": args.mode, "live_acceptance": args.mode == "full"},
        )
    else:
        if os.environ["SCD_BRANCH"] != "dev" or args.mode != "full":
            raise ValueError(
                "Nightly evaluation needs full dev handoff and baseline; replay cannot qualify"
            )
        baseline = load(ROOT / plan["config"]["nightly_baseline"])
        release = json.loads(kubectl("get", "configmap", "scd-release-images", "-o", "json"))
        manifest = json.loads(release["data"]["manifest.json"])
        if manifest.get("commit") != sha or manifest.get("verified") is not True:
            raise ValueError(
                "Nightly requires this exact SHA to have a verified deployed image set"
            )
        template = load(ROOT / plan["partner"]["evaluation_job_manifest"])
        template["metadata"].update(
            name="nightly-" + sha[:12] + "-" + os.environ["BUILD_NUMBER"],
            namespace="idea-validator",
        )
        template["metadata"].setdefault("labels", {})["scd.stage"] = "application"
        pod = template["spec"]["template"]["spec"]
        for container in pod["containers"]:
            if container["image"].startswith("scd/evaluate:"):
                container["image"] = manifest["images"]["evaluate"]["digest_ref"]
            container.setdefault("env", []).append({"name": "SCD_EVALUATION_COMMIT", "value": sha})
        pod["imagePullSecrets"] = [{"name": "registry-auth"}]
        from scd_shared.delivery import validate_release

        validate_release([template])
        # Partner Job must write its actual structured report as the final single JSON log record.
        Kube().apply([template])
        Kube().wait([template])
        logs = kubectl("logs", "job/" + template["metadata"]["name"], "--all-containers=false")
        result = json.loads(logs.splitlines()[-1])
        if result.get("commit") != sha:
            raise ValueError("Nightly job did not evaluate the requested commit")
        save("nightly-raw.json", result)
        save("nightly-comparison.json", compare_nightly(result, baseline))


if __name__ == "__main__":
    main()
