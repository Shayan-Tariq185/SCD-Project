"""Offline controlled recovery exercise. Fake executor only; never touches the cluster."""

import copy
import json

import pytest

from scd_shared.delivery import (
    OWNED,
    DeliveryFailure,
    release_identity,
    rollback_demo_guard,
    rollout,
    verify_restored_identity,
)
from scd_shared.platform import GateError


def objects(commit, digit, verified):
    images = {name: {"digest_ref": f"ghcr.io/offline/scd-{name}@sha256:{digit * 64}"}
              for name in OWNED}
    rows = [{"kind": "Deployment", "apiVersion": "apps/v1", "metadata": {
        "name": name, "namespace": "idea-validator", "labels": {"scd.stage": "application"}},
        "spec": {"template": {"spec": {"containers": [{
            "name": name, "image": images[name]["digest_ref"],
            "resources": {"requests": {"cpu": "50m"}, "limits": {"memory": "128Mi"}},
            "startupProbe": {"httpGet": {}}, "readinessProbe": {"httpGet": {}},
            "livenessProbe": {"httpGet": {}},
        }], "volumes": [{"name": "data", "persistentVolumeClaim": {"claimName": "offline-existing-pvc"}}]}}}}
        for name in sorted(OWNED)]
    rows += [
        {"kind": "ConfigMap", "apiVersion": "v1", "metadata": {"name": "scaffold-config",
         "namespace": "idea-validator", "labels": {"scd.stage": "foundation"}}, "data": {"WORKFLOW_MODE": "replay"}},
        {"kind": "ConfigMap", "apiVersion": "v1", "metadata": {"name": "scd-release-images",
         "namespace": "idea-validator", "labels": {"scd.stage": "application"}},
         "data": {"manifest.json": json.dumps({"commit": commit, "images": images, "verified": verified})}},
    ]
    return rows


class Executor:
    def __init__(self, previous):
        self.previous = previous
        self.observed = copy.deepcopy(previous)
        self.calls = []
        self.corrupt_restoration = False

    def snapshot(self):
        self.calls.append("snapshot")
        return copy.deepcopy(self.previous)

    def dry_run(self, items):
        self.calls.append("dry_run")

    def apply(self, items):
        self.calls.append("apply")

    def wait(self, items):
        self.calls.append("wait")

    def restore(self, previous, attempted):
        self.calls.append("restore")
        self.observed = copy.deepcopy(previous)
        if self.corrupt_restoration:
            self.observed[0]["spec"]["template"]["spec"]["containers"][0]["image"] = "wrong-image"

    def verify_restored(self, previous):
        self.calls.append("verify")
        verify_restored_identity(previous, self.observed)


def test_controlled_failure_restores_verified_images_and_stays_red():
    previous = objects("a" * 40, "1", True)
    attempted = objects("b" * 40, "2", False)
    executor = Executor(previous)
    commits = []
    with pytest.raises(DeliveryFailure) as error:
        rollout(executor, attempted, lambda: executor.calls.append("smoke"),
                lambda: commits.append("promoted"), rollback_demo=True)
    report = error.value.report
    assert report["status"] == "FAILED" and report["rollback"] == "PASS"
    assert report["controlled_failure"] and report["failed_phase"] == "controlled_postdeploy_gate"
    assert report["previous_release"]["commit"] == "a" * 40
    assert report["attempted_release"]["commit"] == "b" * 40
    assert report["migration_downgrade"] is False and commits == []
    assert executor.calls[-4:] == ["restore", "wait", "smoke", "verify"]
    assert executor.observed == previous


def test_controlled_restore_mismatch_is_not_reported_passed():
    executor = Executor(objects("a" * 40, "1", True))
    executor.corrupt_restoration = True
    with pytest.raises(DeliveryFailure) as error:
        rollout(executor, objects("b" * 40, "2", False), lambda: None, rollback_demo=True)
    assert error.value.report["rollback"] == "FAILED"
    assert error.value.report["rollback_failed_phase"] == "verify_restored_images"


@pytest.mark.parametrize("previous_sha,digest,verified", [
    ("b" * 40, "1", True),  # Same source SHA as attempted release.
    ("a" * 40, "2", True),  # Same image set, even though SHA differs.
    ("a" * 40, "1", False),  # Previous release not actually verified.
])
def test_demo_preconditions_fail_before_apply(previous_sha, digest, verified):
    executor = Executor(objects(previous_sha, digest, verified))
    with pytest.raises(GateError):
        rollout(executor, objects("b" * 40, "2", False), lambda: None, rollback_demo=True)
    assert executor.calls == ["snapshot"]


@pytest.mark.parametrize("args", [
    ("main", "owned-replay", False, False),
    ("dev", "full", False, False),
    ("dev", "owned-replay", True, False),
    ("dev", "owned-replay", False, True),
])
def test_demo_cannot_target_main_full_validation_only_or_nightly(args):
    with pytest.raises(GateError):
        rollback_demo_guard(*args)
    rollback_demo_guard("dev", "owned-replay", False, False)


def test_restored_volume_reference_and_receipt_must_match():
    previous = objects("a" * 40, "1", True)
    observed = copy.deepcopy(previous)
    observed[0]["spec"]["template"]["spec"]["volumes"][0]["persistentVolumeClaim"]["claimName"] = "replacement-volume"
    with pytest.raises(GateError, match="volume"):
        verify_restored_identity(previous, observed)
    observed = copy.deepcopy(previous)
    observed[0]["spec"]["template"]["spec"]["containers"][0]["image"] = "wrong-image"
    with pytest.raises(GateError, match="images"):
        release_identity(observed, verified=True)
