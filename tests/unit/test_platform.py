"""Offline Phase5 gates and recovery; fake executor never invokes infrastructure."""

import copy
import json
from pathlib import Path

import pytest

from scd_shared.delivery import DeliveryFailure, rollout, validate_release
from scd_shared.netcheck import check, paired
from scd_shared.platform import (
    GateError,
    branch_gate,
    compare_nightly,
    full_gate,
    inventory,
    local_path,
)
from scd_shared.resources import quantity, summarize

ROOT = Path(__file__).resolve().parents[2]
SHA = "a" * 40


def deployment():
    return {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {
            "name": "gateway",
            "namespace": "idea-validator",
            "labels": {"scd.stage": "application"},
        },
        "spec": {
            "template": {
                "spec": {
                    "containers": [
                        {
                            "name": "gateway",
                            "image": "scd/gateway:" + SHA,
                            "resources": {
                                "requests": {"cpu": "50m"},
                                "limits": {"memory": "128Mi"},
                            },
                            "startupProbe": {"httpGet": {}},
                            "readinessProbe": {"httpGet": {}},
                            "livenessProbe": {"httpGet": {}},
                        }
                    ]
                }
            }
        },
    }


def test_owned_inventory_is_explicit_replay_and_full_is_blocked():
    plan = inventory(ROOT, "owned-replay")
    assert len(plan["images"]) == 6 and plan["live_acceptance"] is False
    with pytest.raises(GateError, match="missing"):
        inventory(ROOT, "full")


@pytest.mark.parametrize("branch", ["member-1", "member-2", "feature/test", "dev;echo bad"])
def test_non_release_branches_cannot_promote(branch):
    with pytest.raises(GateError):
        branch_gate(branch, SHA, False)
    assert branch_gate(branch, SHA, True) == "VALIDATION_ONLY"


def test_exact_main_sha_and_two_humans_required():
    assert branch_gate("dev", SHA, False) == "DEV_INTEGRATION"
    for approval in (
        None,
        {"release_main_sha": SHA, "accepted_dev_sha": "b" * 40, "approvers": ["one", "one"]},
        {"release_main_sha": "b" * 40, "accepted_dev_sha": SHA, "approvers": ["one", "two"]},
    ):
        with pytest.raises(GateError):
            branch_gate("main", SHA, False, approval)
    assert (
        branch_gate(
            "main",
            SHA,
            False,
            {
                "release_main_sha": SHA,
                "accepted_dev_sha": "b" * 40,
                "approvers": ["Member1", "Mahrukh"],
            },
        )
        == "MAIN_RELEASE"
    )
    with pytest.raises(GateError):
        branch_gate("dev", "short-sha", True)


def test_full_report_rejects_stale_replay_missing_and_failed_checks():
    report = {
        "commit": SHA,
        "mode": "live",
        "model_artifact_sha256": "c" * 64,
        "checks": dict.fromkeys(
            ["retrieval", "behavior", "model", "budget", "security", "schema", "images"], "PASS"
        ),
    }
    full_gate(report, SHA)
    for changes in (
        {"mode": "replay"},
        {"commit": "b" * 40},
        {"checks": {}},
        {"model_artifact_sha256": ""},
    ):
        with pytest.raises(GateError):
            full_gate({**report, **changes}, SHA)
    report["checks"]["budget"] = "FAIL"
    with pytest.raises(GateError):
        full_gate(report, SHA)


def test_handoff_paths_cannot_escape_repository(tmp_path):
    with pytest.raises(GateError):
        local_path(tmp_path, "../credential")


class Fake:
    def __init__(self, fail=None):
        self.actions = []
        self.fail = fail

    def snapshot(self):
        self.actions.append("snapshot")
        return [deployment()]

    def dry_run(self, items):
        self.actions.append("dry_run")
        if self.fail == "dry_run":
            raise RuntimeError()

    def apply(self, items):
        self.actions.append("apply")
        if self.fail == "apply":
            raise RuntimeError()

    def wait(self, items):
        self.actions.append("wait")
        if self.fail == "wait":
            raise RuntimeError()

    def restore(self, previous, attempted):
        self.actions.append("restore")
        if self.fail == "restore":
            raise RuntimeError()


def test_green_delivery_waits_and_smokes():
    executor = Fake()
    report = rollout(executor, [deployment()], lambda: executor.actions.append("smoke"))
    assert report["status"] == "PASS" and report["rollback"] == "NOT_REQUIRED"
    assert executor.actions == ["snapshot", "dry_run", "apply", "wait", "smoke"]


def test_predeploy_failure_never_applies_or_rolls_back():
    executor = Fake("dry_run")
    with pytest.raises(DeliveryFailure) as error:
        rollout(executor, [deployment()], lambda: None)
    assert executor.actions == ["snapshot", "dry_run"]
    assert error.value.report["rollback"] == "NOT_REQUIRED"


def test_postdeploy_failure_restores_and_stays_red():
    executor = Fake()
    calls = []

    def smoke():
        calls.append("smoke")
        if len(calls) == 1:
            raise RuntimeError()

    with pytest.raises(DeliveryFailure) as error:
        rollout(executor, [deployment()], smoke)
    assert "restore" in executor.actions and len(calls) == 2
    assert error.value.report["rollback"] == "PASS" and error.value.report["status"] == "FAILED"


def test_partial_apply_also_triggers_restore_and_recovery_failure_is_red():
    executor = Fake("apply")
    with pytest.raises(DeliveryFailure):
        rollout(executor, [deployment()], lambda: None)
    assert "restore" in executor.actions
    executor = Fake("wait")
    with pytest.raises(DeliveryFailure) as error:
        rollout(executor, [deployment()], lambda: None)
    assert error.value.report["rollback"] == "FAILED"


def test_no_verified_initial_release_cannot_claim_rollback():
    executor = Fake()
    executor.snapshot = lambda: []
    with pytest.raises(GateError):
        rollout(executor, [deployment()], lambda: None)
    assert "apply" not in executor.actions


def test_release_validation_blocks_secrets_wrong_namespace_tags_and_missing_probes():
    validate_release([deployment()])
    for key, value in (("namespace", "other"), ("namespace", "cicd")):
        item = deployment()
        item["metadata"][key] = value
        with pytest.raises(GateError):
            validate_release([item])
    for image in ("scd/gateway:latest", "scd/gateway:NOT_RENDERED"):
        item = deployment()
        item["spec"]["template"]["spec"]["containers"][0]["image"] = image
        with pytest.raises(GateError):
            validate_release([item])
    with pytest.raises(GateError):
        validate_release(
            [{"kind": "Secret", "metadata": {"namespace": "idea-validator", "name": "bad"}}]
        )
    item = deployment()
    item["spec"]["template"]["spec"]["containers"][0].pop("startupProbe")
    with pytest.raises(GateError):
        validate_release([item])


def test_nightly_requires_real_dataset_and_bounds_harmful_regressions():
    baseline = {
        "kind": "REAL_FULL_EVALUATION",
        "dataset_sha256": "b" * 64,
        "cases": 20,
        "metrics": {
            "accuracy": {"direction": "min", "value": 0.8, "tolerance": 0.02},
            "harmful_false_go": {"direction": "max", "value": 1, "tolerance": 0},
        },
    }
    current = {
        "kind": baseline["kind"],
        "dataset_sha256": baseline["dataset_sha256"],
        "cases": 20,
        "metrics": {"accuracy": 0.79, "harmful_false_go": 1},
    }
    assert compare_nightly(current, baseline)["status"] == "PASS"
    for name, value in (("accuracy", 0.7), ("accuracy", float("nan")), ("harmful_false_go", 2)):
        changed = copy.deepcopy(current)
        changed["metrics"][name] = value
        with pytest.raises(GateError):
            compare_nightly(changed, baseline)
    with pytest.raises(GateError):
        compare_nightly({**current, "kind": "SYNTHETIC"}, baseline)
    with pytest.raises(GateError):
        compare_nightly({**current, "dataset_sha256": "c" * 64}, baseline)


def test_resource_units_and_advice_are_not_applied():
    assert quantity("25000000n", True) == 25
    assert quantity("1", True) == 1000
    assert quantity("128Mi") == 128
    sample = {
        "items": [
            {
                "metadata": {"name": "gateway-1"},
                "containers": [{"name": "gateway", "usage": {"cpu": "50m", "memory": "40Mi"}}],
            }
        ]
    }
    result = summarize([sample] * 3)
    assert result["auto_applied"] is False and result["observed"][0]["peak_memory_mib"] == 40
    with pytest.raises(ValueError):
        summarize([sample])
    with pytest.raises(ValueError):
        summarize([{"items": []}] * 3)


def test_netcheck_dns_failure_is_not_proof_of_blocked_egress():
    def dns_fail(*args, **kwargs):
        raise OSError()

    def blocked(*args, **kwargs):
        raise TimeoutError()

    result = check("https://api.github.com", resolve=dns_fail, connect=blocked)
    assert result["status"] == "DNS_FAILURE"
    allowed = {"url": "https://api.github.com", "dns": True, "status": "REACHABLE"}
    assert not paired(result, allowed)
    result = check("https://api.github.com", resolve=lambda *a, **k: [1], connect=blocked)
    assert paired(result, allowed)
    assert not paired(result, {**allowed, "url": "https://example.org"})
    with pytest.raises(ValueError):
        check("http://api.github.com")
    with pytest.raises(ValueError):
        check("https://secret:token@api.github.com")


def test_ci_rbac_and_daemon_are_scoped_and_controller_has_no_executor():
    documents = [
        json.loads(v) for v in (ROOT / "infra/jenkins/k8s/identity.yaml").read_text().split("---")
    ]
    role = next(d for d in documents if d["kind"] == "Role")
    assert role["metadata"]["namespace"] == "idea-validator"
    assert not any("secrets" in r["resources"] or "*" in r["resources"] for r in role["rules"])
    assert not any(d["kind"] in {"ClusterRole", "ClusterRoleBinding"} for d in documents)
    workloads = [
        json.loads(v) for v in (ROOT / "infra/jenkins/k8s/workloads.yaml").read_text().split("---")
    ]
    agent = next(
        d
        for d in workloads
        if d["kind"] == "Deployment" and d["metadata"]["name"] == "jenkins-agent"
    )
    assert agent["spec"]["replicas"] == 0
    builder = agent["spec"]["template"]["spec"]["containers"][1]
    # Explicit dockerd avoids dind prepending its wildcard TCP listener.
    assert builder["args"][0] == "dockerd"
    assert "--host=tcp://127.0.0.1:2375" in builder["args"]
    assert "setNumExecutors(0)" in (ROOT / "infra/jenkins/00-executors.groovy").read_text()


def test_real_owned_workload_definitions_pass_release_validation_after_tagging():
    items = [
        json.loads(value) for value in (ROOT / "k8s/base/workloads.yaml").read_text().split("---")
    ]
    for item in items:
        item["metadata"]["namespace"] = "idea-validator"
        if item["kind"] == "Deployment":
            pod = item["spec"]["template"]["spec"]
            for container in pod["containers"] + pod.get("initContainers", []):
                container["image"] = container["image"].replace("NOT_RENDERED", SHA)
    assert validate_release(items) == items


def test_training_image_and_unbounded_jobs_cannot_be_deployed():
    item = deployment()
    item["spec"]["template"]["spec"]["containers"][0]["image"] = "ghcr.io/team/scd-finetune:" + SHA
    with pytest.raises(GateError, match="Colab"):
        validate_release([item])
    job = {
        "apiVersion": "batch/v1",
        "kind": "Job",
        "metadata": {
            "name": "evaluate",
            "namespace": "idea-validator",
            "labels": {"scd.stage": "application"},
        },
        "spec": deployment()["spec"],
    }
    with pytest.raises(GateError, match="bounded"):
        validate_release([job])


def test_ci_renderer_uses_pushed_digests_without_running_kubectl(tmp_path, monkeypatch):
    from scripts import platform_delivery as cli

    plan = inventory(ROOT, "owned-replay")
    manifest = {
        "commit": SHA,
        "images": {
            i["name"]: {"digest_ref": "ghcr.io/team/scd-" + i["name"] + "@sha256:" + "b" * 64}
            for i in plan["images"]
        },
    }
    (tmp_path / "image-manifest.json").write_text(json.dumps(manifest))
    monkeypatch.setattr(cli, "REPORTS", tmp_path)
    monkeypatch.setenv("BUILD_NUMBER", "7")
    items = [
        json.loads(value) for value in (ROOT / "k8s/base/workloads.yaml").read_text().split("---")
    ]
    for item in items:
        item["metadata"]["namespace"] = "idea-validator"

    def fake_command(args, **kwargs):
        assert args[:2] == ["kubectl", "kustomize"]
        overlay = json.loads((Path(args[2]) / "kustomization.yaml").read_text())
        assert all(not Path(resource).is_absolute() for resource in overlay["resources"])
        assert (Path(args[2]) / overlay["resources"][0]).resolve() == ROOT / "k8s/base"
        assert all(
            image["digest"] == "sha256:" + "b" * 64 and image["newTag"] == SHA
            for image in overlay["images"]
        )
        return "rendered"

    monkeypatch.setattr(cli, "command", fake_command)
    monkeypatch.setattr(cli, "kubectl", lambda *args, **kwargs: json.dumps({"items": items}))
    result = cli.render(plan, SHA)
    for item in result:
        if item["kind"] == "Deployment":
            assert item["spec"]["template"]["spec"]["imagePullSecrets"] == [
                {"name": "registry-auth"}
            ]


def test_sse_probe_reconnects_with_last_event_id_without_a_real_connection():
    from scripts.smoke_http import verify_events

    class Response:
        status_code = 200
        headers = {"content-type": "text/event-stream"}

        def __init__(self, values):
            self.values = values

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def iter_lines(self):
            for value in self.values:
                yield "id: run:" + str(value)

    class Client:
        def stream(self, method, path, headers):
            assert method == "GET" and path == "workflows/run/events"
            if headers:
                assert headers == {"Last-Event-ID": "run:3"}
                return Response([4, 5])
            return Response([1, 2, 3])

    assert verify_events(Client(), "run")["last_sequence"] == "run:5"
