from content.jobs import GenerationWorker
from content.demo import load_demo
from content.provider import GenerationUnavailable


def payload():
    entries, assets = load_demo()
    asset = assets[5].model_copy(update={"status": "draft"})
    brief = {
        "id": "brief",
        "version": 1,
        "sense_id": asset.sense_id,
        "usage_pattern_id": asset.usage_pattern_id,
        "skill": asset.skill,
        "scenario": "scenario",
        "allowed_lexeme_ids": ["demo-like"],
        "prerequisite_ids": [],
        "max_characters": 100,
        "approved_job_id": "job",
        "source_license": "project-development-only",
    }
    return {
        "id": "job",
        "lease_token": "lease-1",
        "payload": {"brief": brief, "lexemes": [e.model_dump(mode="json") for e in entries]},
    }, asset


class Store:
    def __init__(self):
        self.job, self.asset = payload()
        self.completed = []
        self.retries = []

    def claim(self, *args, **kwargs):
        job = self.job
        self.job = None
        return job

    def complete(self, *args):
        self.completed.append(args)

    def retry(self, *args):
        self.retries.append(args)


def test_claim_commit_and_duplicate_delivery_no_second_provider_call():
    store = Store()

    class Provider:
        calls = 0

        def generate(self, brief):
            self.calls += 1
            assert brief.target_form == "喜欢"
            assert brief.sense_description == "to like"
            assert brief.allowed_forms["demo-like"] == ["喜欢", "喜歡"]
            return store.asset.model_dump(mode="json")

    provider = Provider()
    worker = GenerationWorker(store, provider)
    assert worker.run_once() and not worker.run_once()
    assert provider.calls == 1 and len(store.completed) == 1
    receipt = store.completed[0]
    assert receipt[0:2] == ("job", "lease-1")
    assert receipt[2]["status"] == "draft" and receipt[2]["provenance"]["approved_job_id"] == "job"
    assert receipt[3] == []


def test_provider_failure_preserves_pending_for_repository_retry():
    store = Store()

    class Provider:
        def generate(self, brief):
            raise GenerationUnavailable("secret provider body")

    assert GenerationWorker(store, Provider()).run_once()
    assert store.retries == [("job", "lease-1", "provider_unavailable")]
    assert store.completed == []


def test_claim_must_bind_approval_receipt():
    store = Store()
    store.job["payload"]["brief"]["approved_job_id"] = "other-job"

    class Provider:
        def generate(self, brief):
            raise AssertionError("must not call provider")

    GenerationWorker(store, Provider()).run_once()
    assert store.retries == [("job", "lease-1", "invalid_generation_evidence")]
