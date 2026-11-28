"""AWS deployment safety/ordering tests; no credentials or network calls."""

from copy import deepcopy
from types import SimpleNamespace

import pytest

from scripts.ops.deploy_backend import DeploymentConfig, Deployer, KINDS, template_request


def raw_config():
    prefix = "arn:aws:ecs:us-east-1:123456789012:task-definition/language-learning-staging-"
    return {
        "region": "us-east-1",
        "role_arn": "arn:aws:iam::123456789012:role/language-learning-staging-github-deploy",
        "cluster": "language-learning-staging",
        "subnets": ["subnet-12345678", "subnet-87654321"],
        "security_group": "sg-12345678",
        "task_definitions": {kind: prefix + kind + ":1" for kind in KINDS},
    }


def test_config_rejects_cross_environment_account_family_and_shell_text():
    assert DeploymentConfig.parse(raw_config(), "staging").account == "123456789012"
    for field, value in [
        ("cluster", "other-cluster"),
        ("role_arn", "arn:aws:iam::123456789012:role/admin"),
        ("region", "us-east-1;echo bad"),
        ("subnets", ["subnet-12345678"]),
    ]:
        bad = raw_config() | {field: value}
        with pytest.raises(ValueError):
            DeploymentConfig.parse(bad, "staging")
    bad = raw_config()
    bad["task_definitions"]["api"] = bad["task_definitions"]["api"].replace("123456789012", "111111111111")
    with pytest.raises(ValueError):
        DeploymentConfig.parse(bad, "staging")
    with pytest.raises(ValueError):
        DeploymentConfig.parse(raw_config(), "production")


def definition(config, kind):
    return {
        "taskDefinitionArn": config.task_definitions[kind],
        "family": config.cluster + "-" + kind,
        "networkMode": "awsvpc",
        "requiresCompatibilities": ["FARGATE"],
        "containerDefinitions": [
            {
                "name": "application",
                "readonlyRootFilesystem": True,
                "user": "10001:10001",
                "image": "old",
                "environment": [{"name": "DEMO_CONTENT", "value": "false"}],
            }
        ],
        "revision": 1,
    }


def test_task_promotion_only_changes_digest_and_required_tags():
    config = DeploymentConfig.parse(raw_config(), "staging")
    old = definition(config, "api")
    original = deepcopy(old)
    fields = {"family", "networkMode", "requiresCompatibilities", "containerDefinitions"}
    new = template_request(old, "api", "registry/image@sha256:" + "0" * 64, config, fields)
    assert old == original
    assert "revision" not in new
    assert new["containerDefinitions"][0]["environment"] == original["containerDefinitions"][0]["environment"]
    assert {t["key"]: t["value"] for t in new["tags"]} == {
        "Project": "language-learning",
        "Environment": "staging",
        "RepositoryID": "1445234196",
        "ManagedBy": "GitHubActions",
    }
    old["containerDefinitions"][0]["user"] = "0"
    with pytest.raises(ValueError):
        template_request(old, "api", "image", config, fields)


class FakeECS:
    def __init__(self, config, events):
        self.config, self.events = config, events
        fields = {"family", "networkMode", "requiresCompatibilities", "containerDefinitions"}
        self.meta = SimpleNamespace(
            service_model=SimpleNamespace(
                operation_model=lambda _: SimpleNamespace(input_shape=SimpleNamespace(members=fields))
            )
        )

    def describe_task_definition(self, taskDefinition):
        kind = next(k for k, arn in self.config.task_definitions.items() if arn == taskDefinition)
        return {"taskDefinition": definition(self.config, kind)}

    def register_task_definition(self, **request):
        kind = request["family"].removeprefix(self.config.cluster + "-")
        self.events.append("register:" + kind)
        return {"taskDefinition": {"taskDefinitionArn": self.config.task_definitions[kind][:-1] + "2"}}

    def update_service(self, **request):
        self.events.append("update:" + request["service"])
        assert set(request) == {"cluster", "service", "taskDefinition"}  # Never scales or alters networking.


class RecordingDeployer(Deployer):
    def __init__(self, migration_ok=True, health_ok=True):
        self.config = DeploymentConfig.parse(raw_config(), "staging")
        self.events = []
        self.ecs = FakeECS(self.config, self.events)
        self.migration_ok, self.health_ok = migration_ok, health_ok

    def services(self):
        return {kind: {"taskDefinition": self.config.task_definitions[kind]} for kind in ("api", "worker")}

    def schedule(self, kind):
        return {"Target": {"EcsParameters": {"TaskDefinitionArn": self.config.task_definitions[kind]}}}

    def build_and_push(self, commit, run_id):
        self.events.append("build")
        return {"api": "immutable-api", "worker": "immutable-worker"}

    def migrate(self, arn, started=None):
        self.events.append("migrate")
        if started is not None:
            started("migration-task")
        if not self.migration_ok:
            raise RuntimeError("migration failed")
        return "migration-task"

    def check_health(self, expected=None):
        self.events.append("health")
        if not self.health_ok:
            raise RuntimeError("unhealthy rollout")

    def replace_schedule_task(self, kind, arn):
        self.events.append("schedule:" + kind)

    def rollback(self, receipt):
        assert receipt["previous"]["api"] == self.config.task_definitions["api"]
        self.events.append("rollback")


def test_failed_migration_never_updates_services_or_schedules(tmp_path):
    deployer = RecordingDeployer(migration_ok=False)
    with pytest.raises(RuntimeError, match="migration failed"):
        deployer.deploy("a" * 40, "123", tmp_path / "receipt.json")
    assert "migrate" in deployer.events
    assert not any(e.startswith(("update:", "schedule:")) for e in deployer.events)


def test_successful_migration_precedes_health_and_schedule_updates(tmp_path):
    deployer = RecordingDeployer()
    deployer.deploy("a" * 40, "123", tmp_path / "receipt.json")
    assert deployer.events.index("migrate") < deployer.events.index("update:api")
    assert deployer.events.index("health") < deployer.events.index("schedule:retention")


def test_unhealthy_rollout_restores_recorded_application_and_retains_receipt(tmp_path):
    deployer = RecordingDeployer(health_ok=False)
    report = tmp_path / "receipt.json"
    with pytest.raises(RuntimeError, match="unhealthy rollout"):
        deployer.deploy("a" * 40, "123", report)
    assert deployer.events[-1] == "rollback"
    assert '"state": "application_rolled_back"' in report.read_text()


def private_schedule(config):
    return {
        "Name": config.cluster + "-retention",
        "GroupName": "default",
        "State": "DISABLED",
        "ScheduleExpression": "rate(15 minutes)",
        "FlexibleTimeWindow": {"Mode": "OFF"},
        "Target": {
            "Arn": f"arn:aws:ecs:{config.region}:{config.account}:cluster/{config.cluster}",
            "RoleArn": f"arn:aws:iam::{config.account}:role/{config.cluster}-scheduler",
            "EcsParameters": {
                "TaskDefinitionArn": config.task_definitions["retention"],
                "LaunchType": "FARGATE",
                "TaskCount": 1,
                "NetworkConfiguration": {
                    "awsvpcConfiguration": {
                        "AssignPublicIp": "DISABLED",
                        "Subnets": list(config.subnets),
                        "SecurityGroups": [config.security_group],
                    }
                },
            },
        },
    }


def test_schedule_promotion_preserves_disabled_state_and_private_configuration():
    config = DeploymentConfig.parse(raw_config(), "staging")
    schedule = private_schedule(config)
    original = deepcopy(schedule)
    updates = []
    deployer = Deployer.__new__(Deployer)
    deployer.config = config
    deployer.scheduler = SimpleNamespace(
        get_schedule=lambda **kwargs: deepcopy(schedule),
        update_schedule=lambda **kwargs: updates.append(kwargs),
        meta=SimpleNamespace(
            service_model=SimpleNamespace(
                operation_model=lambda _: SimpleNamespace(input_shape=SimpleNamespace(members=set(schedule)))
            )
        ),
    )
    next_arn = config.task_definitions["retention"][:-1] + "2"
    deployer.replace_schedule_task("retention", next_arn)
    expected = deepcopy(original)
    expected["Target"]["EcsParameters"]["TaskDefinitionArn"] = next_arn
    assert updates == [expected]
    assert schedule == original


@pytest.mark.parametrize("drift", ["public", "subnets", "security_group", "capacity", "cluster", "role"])
def test_schedule_rejects_network_capacity_and_identity_drift_before_mutation(drift):
    config = DeploymentConfig.parse(raw_config(), "staging")
    schedule = private_schedule(config)
    target = schedule["Target"]
    ecs = target["EcsParameters"]
    net = ecs["NetworkConfiguration"]["awsvpcConfiguration"]
    if drift == "public":
        net["AssignPublicIp"] = "ENABLED"
    elif drift == "subnets":
        net["Subnets"] = ["subnet-00000000"]
    elif drift == "security_group":
        net["SecurityGroups"] = ["sg-00000000"]
    elif drift == "capacity":
        ecs["TaskCount"] = 10
    elif drift == "cluster":
        target["Arn"] += "-other"
    else:
        target["RoleArn"] += "-other"
    updates = []
    deployer = Deployer.__new__(Deployer)
    deployer.config = config
    deployer.scheduler = SimpleNamespace(
        get_schedule=lambda **kwargs: schedule,
        update_schedule=lambda **kwargs: updates.append(kwargs),
    )
    with pytest.raises(ValueError, match="Schedule must"):
        deployer.replace_schedule_task("retention", config.task_definitions["retention"])
    assert updates == []


@pytest.mark.parametrize("drifted_kind", ["retention", "generation"])
def test_rollback_preflights_both_schedules_before_any_service_mutation(drifted_kind):
    config = DeploymentConfig.parse(raw_config(), "staging")
    events = []
    deployer = Deployer.__new__(Deployer)
    deployer.config = config
    deployer.services = lambda: {}
    deployer.ecs = SimpleNamespace(
        describe_task_definition=lambda **kwargs: {
            "taskDefinition": {
                "containerDefinitions": [
                    {"image": config.registry + "/language-learning-staging-worker@sha256:" + "a" * 64}
                ]
            }
        },
        update_service=lambda **kwargs: events.append("update:" + kwargs["service"]),
    )

    def get_schedule(**kwargs):
        kind = kwargs["Name"].removeprefix(config.cluster + "-")
        events.append("read:" + kind)
        schedule = private_schedule(config)
        schedule["Name"] = kwargs["Name"]
        schedule["Target"]["EcsParameters"]["TaskDefinitionArn"] = config.task_definitions[kind]
        if kind == drifted_kind:
            schedule["Target"]["EcsParameters"]["NetworkConfiguration"]["awsvpcConfiguration"][
                "AssignPublicIp"
            ] = "ENABLED"
        return schedule

    deployer.scheduler = SimpleNamespace(
        get_schedule=get_schedule,
        update_schedule=lambda **kwargs: events.append("update:schedule"),
    )
    receipt = {
        "repository": "ZiyFaw/language-learning",
        "environment": "staging",
        "previous": {
            kind: config.task_definitions[kind] for kind in ("api", "worker", "retention", "generation")
        },
    }
    with pytest.raises(ValueError, match="Schedule must retain the configured private networking"):
        deployer.rollback(receipt)
    assert events == ["read:retention"] + (["read:generation"] if drifted_kind == "generation" else [])


def test_automatic_rollback_rejects_schedule_drift_without_partial_service_rollback(tmp_path):
    deployer = RecordingDeployer()
    drifted = False

    def get_schedule(**kwargs):
        kind = kwargs["Name"].removeprefix(deployer.config.cluster + "-")
        schedule = private_schedule(deployer.config)
        schedule["Target"]["EcsParameters"]["TaskDefinitionArn"] = deployer.config.task_definitions[kind]
        if drifted and kind == "generation":
            schedule["Target"]["EcsParameters"]["TaskCount"] = 10
        return schedule

    def task_definition(**kwargs):
        kind = next(
            k for k, arn in deployer.config.task_definitions.items() if arn == kwargs["taskDefinition"]
        )
        task = definition(deployer.config, kind)
        task["containerDefinitions"][0]["image"] = (
            deployer.config.registry + "/language-learning-staging-worker@sha256:" + "a" * 64
        )
        return {"taskDefinition": task}

    def unhealthy(expected=None):
        nonlocal drifted
        drifted = True
        raise RuntimeError("unhealthy rollout")

    deployer.scheduler = SimpleNamespace(get_schedule=get_schedule)
    deployer.ecs.describe_task_definition = task_definition
    deployer.schedule = lambda kind: Deployer.schedule(deployer, kind)
    deployer.rollback = lambda receipt: Deployer.rollback(deployer, receipt)
    deployer.check_health = unhealthy
    report = tmp_path / "receipt.json"
    with pytest.raises(ValueError, match="Schedule must retain the existing single-task Fargate capacity"):
        deployer.deploy("a" * 40, "123", report)
    assert [event for event in deployer.events if event.startswith("update:")] == [
        "update:api",
        "update:worker",
    ]  # Only the initial rollout; rollback rejected drift before changing services again.
    assert '"state": "rollout_failed"' in report.read_text()
