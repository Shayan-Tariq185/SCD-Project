"""Testable rollout/rollback semantics; the executor is supplied by human-run CI."""

import copy

from .platform import GateError

RESTORABLE = {
    "Deployment",
    "StatefulSet",
    "ConfigMap",
    "Service",
    "Ingress",
    "NetworkPolicy",
    "HorizontalPodAutoscaler",
}


def clean_resource(resource):
    result = copy.deepcopy(resource)
    result.pop("status", None)
    for key in ("resourceVersion", "uid", "creationTimestamp", "generation", "managedFields"):
        result["metadata"].pop(key, None)
    return result


def validate_release(items, namespace="idea-validator"):
    seen = set()
    for item in items:
        kind, meta = item["kind"], item["metadata"]
        if kind not in RESTORABLE | {"PersistentVolumeClaim", "Job", "CronJob"}:
            raise GateError(f"Release contains an unapproved resource kind: {kind}")
        if meta.get("namespace") != namespace:
            raise GateError("Release escaped the application namespace")
        key = (kind, meta["name"])
        if key in seen:
            raise GateError("Duplicate release object")
        seen.add(key)
        if meta.get("labels", {}).get("scd.stage") not in {
            "foundation",
            "migration",
            "knowledge-migration",
            "model-import",
            "application",
        }:
            raise GateError("Release object has no declared deployment stage")
        if kind in {"Deployment", "StatefulSet", "Job", "CronJob"}:
            spec = item["spec"]
            pod = (
                spec["jobTemplate"]["spec"]["template"]["spec"]
                if kind == "CronJob"
                else spec["template"]["spec"]
            )
            for container in pod["containers"] + pod.get("initContainers", []):
                image = container["image"]
                if "finetune" in image.rsplit("/", 1)[-1].split(":", 1)[0]:
                    raise GateError("Colab training image must not run in the laptop cluster")
                if (
                    ":latest" in image
                    or "NOT_RENDERED" in image
                    or not (":" in image or "@sha256:" in image)
                ):
                    raise GateError("Mutable/missing release image tag")
                if container not in pod["containers"]:
                    continue
                if not container.get("resources", {}).get("requests") or not container[
                    "resources"
                ].get("limits"):
                    raise GateError("Every service/job needs explicit resource requests/limits")
                if kind in {"Deployment", "StatefulSet"} and not all(
                    container.get(probe)
                    for probe in ("readinessProbe", "livenessProbe", "startupProbe")
                ):
                    raise GateError(
                        f"Service probes incomplete: {kind}/{meta['name']} container {container['name']}"
                    )
            job = spec["jobTemplate"]["spec"] if kind == "CronJob" else spec
            if kind in {"Job", "CronJob"} and (
                not job.get("activeDeadlineSeconds") or "backoffLimit" not in job
            ):
                raise GateError("Jobs need bounded duration and explicit backoff")
            if kind == "CronJob" and spec.get("concurrencyPolicy") != "Forbid":
                raise GateError("Scheduled jobs must not overlap")
    return items


def rollout(executor, items, smoke, commit=None):
    """Any post-apply failure restores the prior release; original failure remains red."""
    validate_release(items)
    previous = executor.snapshot()
    if not previous:
        raise GateError(
            "Bootstrap and verify an initial release before automated rollback-capable delivery"
        )
    changed = False
    report = {"status": "FAILED", "rollback": "NOT_REQUIRED", "migration_downgrade": False}
    try:
        executor.dry_run(items)
        for stage in (
            "foundation",
            "migration",
            "knowledge-migration",
            "model-import",
            "application",
        ):
            selected = [
                i for i in items if i["metadata"].get("labels", {}).get("scd.stage") == stage
            ]
            if selected:
                changed = True  # Partial apply can change objects even if the command later fails.
                executor.apply(selected)
                executor.wait(selected)
        smoke()
        if commit:
            commit()
        report["status"] = "PASS"
        return report
    except Exception:
        if changed:
            report["rollback"] = "FAILED"
            try:
                executor.restore(previous, items)
                executor.wait(previous)
                smoke()
                report["rollback"] = "PASS"
            except Exception:
                pass  # Remains FAILED; never turn failed recovery into green.
        raise DeliveryFailure(report) from None


class DeliveryFailure(RuntimeError):
    def __init__(self, report):
        self.report = report
        super().__init__("Delivery failed; inspect sanitized rollout/rollback report")
