"""Promote an exact CI-verified source commit to EXISTING private AWS resources.

No infrastructure creation, scaling, public networking, or database downgrade.
Credentials remain in memory and a temporary Docker config removed on exit.
"""

import argparse
import base64
import copy
import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import boto3

KINDS = ("api", "worker", "migration", "retention", "generation")
SCHEDULED = ("retention", "generation")
REPOSITORY = "ZiyFaw/language-learning"


@dataclass(frozen=True)
class DeploymentConfig:
    environment: str
    region: str
    account: str
    role_arn: str
    cluster: str
    subnets: tuple[str, ...]
    security_group: str
    task_definitions: dict[str, str]

    @classmethod
    def parse(cls, raw: dict, environment: str):
        expected = {"region", "role_arn", "cluster", "subnets", "security_group", "task_definitions"}
        if set(raw) != expected or environment not in {"staging", "production"}:
            raise ValueError("Invalid deployment configuration fields/environment")
        region = raw["region"]
        if not isinstance(region, str) or not re.fullmatch(r"[a-z]{2}(?:-[a-z]+)+-\d", region):
            raise ValueError("Invalid AWS region")
        role = re.fullmatch(
            rf"arn:aws:iam::(\d{{12}}):role/language-learning-{environment}-github-deploy", raw["role_arn"]
        )
        if role is None or raw["cluster"] != f"language-learning-{environment}":
            raise ValueError("Role/cluster must match the configured environment")
        subnets = raw["subnets"]
        if (
            not isinstance(subnets, list)
            or not 2 <= len(subnets) <= 6
            or not all(re.fullmatch(r"subnet-[a-f0-9]{8,17}", x) for x in subnets)
        ):
            raise ValueError("Expected existing private subnet identifiers")
        if not re.fullmatch(r"sg-[a-f0-9]{8,17}", raw["security_group"]):
            raise ValueError("Expected existing task security group")
        cfg = cls(
            environment,
            region,
            role[1],
            raw["role_arn"],
            raw["cluster"],
            tuple(subnets),
            raw["security_group"],
            raw["task_definitions"],
        )
        if set(cfg.task_definitions) != set(KINDS):
            raise ValueError("All five existing task templates are required")
        for kind, arn in cfg.task_definitions.items():
            cfg.validate_task(kind, arn)
        return cfg

    def validate_task(self, kind: str, arn: str) -> None:
        if kind not in KINDS or not re.fullmatch(
            rf"arn:aws:ecs:{self.region}:{self.account}:task-definition/{self.cluster}-{kind}:\d+", arn
        ):
            raise ValueError("Task definition is outside the configured family/account/region")

    @property
    def registry(self):
        return f"{self.account}.dkr.ecr.{self.region}.amazonaws.com"


def oidc_session(config):
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise ValueError("Deployment is restricted to the verified private repository")
    url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    if not url.startswith("https://"):
        raise ValueError("OIDC token request must use TLS")
    request = Request(
        url + "&" + urlencode({"audience": "sts.amazonaws.com"}),
        headers={"Authorization": "Bearer " + os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]},
    )
    with urlopen(request, timeout=20) as response:
        token = json.load(response)["value"]
    sts = boto3.client("sts", region_name=config.region)
    credentials = sts.assume_role_with_web_identity(
        RoleArn=config.role_arn,
        RoleSessionName="language-learning-" + os.environ["GITHUB_RUN_ID"],
        WebIdentityToken=token,
        DurationSeconds=3600,
    )["Credentials"]
    return boto3.Session(
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"],
        region_name=config.region,
    )


def template_request(definition, kind, image, config, allowed_fields):
    config.validate_task(kind, definition["taskDefinitionArn"])
    result = {k: copy.deepcopy(v) for k, v in definition.items() if k in allowed_fields and k != "tags"}
    if result.get("networkMode") != "awsvpc" or result.get("requiresCompatibilities") != ["FARGATE"]:
        raise ValueError("Expected existing Fargate private-network task template")
    containers = result["containerDefinitions"]
    if len(containers) != 1 or containers[0]["name"] != "application":
        raise ValueError("Unexpected application container topology")
    if not containers[0].get("readonlyRootFilesystem") or containers[0].get("user") != "10001:10001":
        raise ValueError("Deployment must retain nonroot/read-only runtime")
    containers[0]["image"] = image
    result["tags"] = [
        {"key": key, "value": value}
        for key, value in {
            "Project": "language-learning",
            "Environment": config.environment,
            "RepositoryID": "1445234196",
            "ManagedBy": "GitHubActions",
        }.items()
    ]
    return result


class Deployer:
    def __init__(self, config, session):
        self.config = config
        self.ecs = session.client("ecs")
        self.scheduler = session.client("scheduler")
        self.elb = session.client("elbv2")
        self.ecr = session.client("ecr")

    def services(self):
        result = self.ecs.describe_services(cluster=self.config.cluster, services=["api", "worker"])
        if result.get("failures") or len(result["services"]) != 2:
            raise ValueError("Both existing services must be configured before deployment")
        services = {x["serviceName"]: x for x in result["services"]}
        for kind, service in services.items():
            self.config.validate_task(kind, service["taskDefinition"])
            if service["desiredCount"] < 1:
                raise ValueError(
                    "Existing approved service capacity must be configured; deployment never scales"
                )
            net = service["networkConfiguration"]["awsvpcConfiguration"]
            if net.get("assignPublicIp") != "DISABLED" or set(net["subnets"]) != set(self.config.subnets):
                raise ValueError("Service must retain the configured private networking")
            if set(net["securityGroups"]) != {self.config.security_group}:
                raise ValueError("Unexpected service security group")
        return services

    def schedule(self, kind):
        schedule = self.scheduler.get_schedule(Name=f"{self.config.cluster}-{kind}", GroupName="default")
        target = schedule["Target"]
        ecs = target["EcsParameters"]
        self.config.validate_task(kind, ecs["TaskDefinitionArn"])
        if target["Arn"] != (
            f"arn:aws:ecs:{self.config.region}:{self.config.account}:cluster/{self.config.cluster}"
        ) or target["RoleArn"] != (
            f"arn:aws:iam::{self.config.account}:role/{self.config.cluster}-scheduler"
        ):
            raise ValueError("Schedule must use the configured cluster and scheduler role")
        if ecs.get("LaunchType") != "FARGATE" or ecs.get("TaskCount") != 1:
            raise ValueError("Schedule must retain the existing single-task Fargate capacity")
        net = ecs["NetworkConfiguration"]["awsvpcConfiguration"]
        if (
            net.get("AssignPublicIp") != "DISABLED"
            or set(net["Subnets"]) != set(self.config.subnets)
            or set(net["SecurityGroups"]) != {self.config.security_group}
        ):
            raise ValueError("Schedule must retain the configured private networking")
        return schedule

    def replace_schedule_task(self, kind, arn):
        self.config.validate_task(kind, arn)
        schedule = self.schedule(kind)
        fields = self.scheduler.meta.service_model.operation_model("UpdateSchedule").input_shape.members
        update = {k: copy.deepcopy(v) for k, v in schedule.items() if k in fields}
        update["Target"]["EcsParameters"]["TaskDefinitionArn"] = arn
        # State, recurrence, retries, dead-letter target and private network are preserved.
        self.scheduler.update_schedule(**update)

    def check_health(self, expected=None):
        self.ecs.get_waiter("services_stable").wait(
            cluster=self.config.cluster,
            services=["api", "worker"],
            WaiterConfig={"Delay": 10, "MaxAttempts": 60},
        )
        services = self.services()
        for kind, service in services.items():
            if expected is not None and service["taskDefinition"] != expected[kind]:
                raise RuntimeError("Service rolled back or changed from the requested task revision")
            if service["runningCount"] != service["desiredCount"] or service["pendingCount"]:
                raise RuntimeError("Service did not reach its existing desired capacity")
        api = services["api"]
        if len(api.get("loadBalancers", [])) != 1:
            raise ValueError("API must use the existing internal health-checked load balancer")
        targets = self.elb.describe_target_health(TargetGroupArn=api["loadBalancers"][0]["targetGroupArn"])
        healthy = sum(t["TargetHealth"]["State"] == "healthy" for t in targets["TargetHealthDescriptions"])
        if healthy < api["desiredCount"]:
            raise RuntimeError("Internal API readiness targets are unhealthy")

    def migrate(self, arn, started=None):
        self.config.validate_task("migration", arn)
        run = self.ecs.run_task(
            cluster=self.config.cluster,
            taskDefinition=arn,
            launchType="FARGATE",
            count=1,
            networkConfiguration={
                "awsvpcConfiguration": {
                    "subnets": list(self.config.subnets),
                    "securityGroups": [self.config.security_group],
                    "assignPublicIp": "DISABLED",
                }
            },
        )
        if run.get("failures") or len(run.get("tasks", [])) != 1:
            raise RuntimeError("Migration task did not start")
        task_arn = run["tasks"][0]["taskArn"]
        if started is not None:
            started(task_arn)
        self.ecs.get_waiter("tasks_stopped").wait(
            cluster=self.config.cluster, tasks=[task_arn], WaiterConfig={"Delay": 6, "MaxAttempts": 100}
        )
        result = self.ecs.describe_tasks(cluster=self.config.cluster, tasks=[task_arn])
        if result.get("failures") or len(result.get("tasks", [])) != 1:
            raise RuntimeError("Migration result is unavailable; do not deploy")
        containers = result["tasks"][0].get("containers", [])
        if len(containers) != 1 or containers[0].get("exitCode") != 0:
            raise RuntimeError("Migration failed; services were not updated")
        return task_arn

    def rollback(self, receipt):
        if receipt.get("repository") != REPOSITORY or receipt.get("environment") != self.config.environment:
            raise ValueError("Rollback receipt belongs to another repository/environment")
        self.services()
        previous = receipt["previous"]
        if set(previous) != {"api", "worker", "retention", "generation"}:
            raise ValueError("Incomplete rollback receipt")
        for kind, arn in previous.items():
            self.config.validate_task(kind, arn)
            definition = self.ecs.describe_task_definition(taskDefinition=arn)["taskDefinition"]
            image = definition["containerDefinitions"][0]["image"]
            if not re.fullmatch(
                re.escape(self.config.registry)
                + r"/language-learning-"
                + self.config.environment
                + r"-(api|worker)@sha256:[a-f0-9]{64}",
                image,
            ):
                raise ValueError("Rollback must use an existing immutable digest in the approved registry")
        # Validate both scheduled workers before changing either running service. This
        # preflight also applies when a failed deployment invokes rollback automatically.
        for kind in SCHEDULED:
            self.schedule(kind)
        for kind in ("api", "worker"):
            self.ecs.update_service(cluster=self.config.cluster, service=kind, taskDefinition=previous[kind])
        for kind in SCHEDULED:
            self.replace_schedule_task(kind, previous[kind])
        self.check_health(previous)

    def build_and_push(self, commit, run_id):
        tag = f"sha-{commit}-{run_id}"
        images = {}
        with tempfile.TemporaryDirectory(prefix="language-docker-auth-") as directory:
            env = dict(os.environ, DOCKER_CONFIG=directory)
            authorization = self.ecr.get_authorization_token(registryIds=[self.config.account])[
                "authorizationData"
            ][0]
            if authorization["proxyEndpoint"] != "https://" + self.config.registry:
                raise ValueError("Unexpected ECR authorization endpoint")
            user, password = base64.b64decode(authorization["authorizationToken"]).decode().split(":", 1)
            subprocess.run(
                ["docker", "login", "--username", user, "--password-stdin", self.config.registry],
                input=password,
                text=True,
                env=env,
                check=True,
            )
            local = "language-learning-release:" + tag
            subprocess.run(
                [
                    "docker",
                    "build",
                    "--pull",
                    "--label",
                    f"org.opencontainers.image.revision={commit}",
                    "-t",
                    local,
                    ".",
                ],
                env=env,
                check=True,
            )
            for kind in ("api", "worker"):
                repository = f"{self.config.cluster}-{kind}"
                ref = f"{self.config.registry}/{repository}:{tag}"
                existing = None
                try:
                    existing = self.ecr.describe_images(
                        repositoryName=repository, imageIds=[{"imageTag": tag}]
                    )["imageDetails"][0]
                except self.ecr.exceptions.ImageNotFoundException:
                    pass
                if existing is None:
                    subprocess.run(["docker", "tag", local, ref], env=env, check=True)
                    subprocess.run(["docker", "push", ref], env=env, check=True)
                    existing = self.ecr.describe_images(
                        repositoryName=repository, imageIds=[{"imageTag": tag}]
                    )["imageDetails"][0]
                digest = existing["imageDigest"]
                if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
                    raise ValueError("Registry did not return an immutable digest")
                images[kind] = f"{self.config.registry}/{repository}@{digest}"
        if images["api"].split("@", 1)[1] != images["worker"].split("@", 1)[1]:
            raise ValueError("API and worker must promote the same built image")
        return images

    def deploy(self, commit, run_id, report):
        services = self.services()
        previous = {kind: services[kind]["taskDefinition"] for kind in ("api", "worker")}
        previous.update(
            {kind: self.schedule(kind)["Target"]["EcsParameters"]["TaskDefinitionArn"] for kind in SCHEDULED}
        )
        receipt = {
            "repository": REPOSITORY,
            "environment": self.config.environment,
            "commit": commit,
            "run_id": run_id,
            "previous": previous,
            "state": "preparing",
        }
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(receipt, indent=2) + "\n")
        images = self.build_and_push(commit, run_id)
        new = {}
        fields = self.ecs.meta.service_model.operation_model("RegisterTaskDefinition").input_shape.members
        for kind in KINDS:
            template = self.ecs.describe_task_definition(taskDefinition=self.config.task_definitions[kind])[
                "taskDefinition"
            ]
            image = images["api" if kind in {"api", "migration"} else "worker"]
            request = template_request(template, kind, image, self.config, fields)
            new[kind] = self.ecs.register_task_definition(**request)["taskDefinition"]["taskDefinitionArn"]
        receipt.update(images=images, new=new)
        report.write_text(json.dumps(receipt, indent=2) + "\n")

        def migration_started(task_arn):
            receipt["migration_task"] = task_arn
            receipt["state"] = "migrating"
            report.write_text(json.dumps(receipt, indent=2) + "\n")

        try:
            receipt["migration_task"] = self.migrate(new["migration"], started=migration_started)
        except Exception:
            receipt["state"] = "migration_failed_or_unconfirmed"
            report.write_text(json.dumps(receipt, indent=2) + "\n")
            raise
        try:
            for kind in ("api", "worker"):
                self.ecs.update_service(cluster=self.config.cluster, service=kind, taskDefinition=new[kind])
            self.check_health(new)
            for kind in SCHEDULED:
                self.replace_schedule_task(kind, new[kind])
            receipt["state"] = "deployed"
        except Exception:
            receipt["state"] = "rollout_failed"
            try:
                self.rollback(receipt)
                receipt["state"] = "application_rolled_back"
            finally:
                report.write_text(json.dumps(receipt, indent=2) + "\n")
            raise
        report.write_text(json.dumps(receipt, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["deploy", "rollback"])
    parser.add_argument("--environment", choices=["staging", "production"], required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    config = DeploymentConfig.parse(json.loads(os.environ["DEPLOY_CONFIG_JSON"]), args.environment)
    commit, run_id = os.environ["GITHUB_SHA"], os.environ["GITHUB_RUN_ID"]
    if not re.fullmatch(r"[a-f0-9]{40}", commit) or not run_id.isdigit():
        raise ValueError("Invalid source commit/run identity")
    deployer = Deployer(config, oidc_session(config))
    if args.mode == "deploy":
        deployer.deploy(commit, run_id, args.report)
    else:
        if args.receipt is None:
            raise ValueError("Rollback requires a prior deployment receipt")
        receipt = json.loads(args.receipt.read_text())
        deployer.rollback(receipt)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(
            json.dumps({"state": "application_rolled_back", "source_receipt": receipt}, indent=2) + "\n"
        )


if __name__ == "__main__":
    main()
