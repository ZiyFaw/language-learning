import json
import httpx
import pytest
from content.provider import OpenAICandidateGenerator, GenerationUnavailable
from content.demo import load_demo
from content.generation import GenerationBrief
from content.validation import asset_checksum


def test_live_adapter_contract_and_redacted_failure():
    _, assets = load_demo()
    asset = assets[5].model_copy(update={"status": "draft", "demo": False})
    brief = GenerationBrief(
        id="brief",
        version=1,
        sense_id=asset.sense_id,
        usage_pattern_id=asset.usage_pattern_id,
        skill=asset.skill,
        scenario="scenario",
        allowed_lexeme_ids=["demo-like"],
        prerequisite_ids=[],
        max_characters=100,
        approved_job_id="approved-job",
        source_license="original-authorized",
        target_form="喜欢",
        sense_description="to like",
    )

    def respond(request):
        payload = json.loads(request.content)
        assert payload["store"] is False
        assert payload["response_format"]["json_schema"]["name"] == "ContentCandidate"
        assert request.headers["authorization"] == "Bearer test-key"
        return httpx.Response(200, json={"choices": [{"message": {"content": asset.model_dump_json()}}]})

    adapter = OpenAICandidateGenerator(
        api_key="test-key", model="pinned", transport=httpx.MockTransport(respond)
    )
    result = adapter.generate(brief)
    assert result["provenance"]["approved_job_id"] == "approved-job"
    assert result["status"] == "draft"
    asset = type(asset).model_validate(result)
    assert asset.checksum == asset_checksum(asset)
    failing = OpenAICandidateGenerator(
        api_key="test-key",
        model="pinned",
        transport=httpx.MockTransport(lambda request: httpx.Response(500, text="SENSITIVE provider input")),
    )
    with pytest.raises(GenerationUnavailable) as error:
        failing.generate(brief)
    assert "SENSITIVE" not in str(error.value)
