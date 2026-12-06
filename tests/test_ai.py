import json
from types import SimpleNamespace

import pytest

from services import ai_service

VALID_AI_RESPONSE = {
    "category": "Road Damage",
    "priority": "High",
    "summary": "A damaged road requires repair.",
    "suggested_department": "Public Works Department",
    "confidence": 0.92,
    "reasoning": "The complaint describes road damage.",
    "safety_flag": False,
    "safety_reason": "",
}

VALID_BRIEFING_RESPONSE = {
    "executive_summary": "5 total complaints recorded with 2 open critical issues.",
    "key_risks": ["Unresolved road damage on MG Road."],
    "recommended_actions": ["Assign Public Works team to critical potholes."],
    "resource_focus": "Prioritize Public Works / Roads Department.",
}


class FakeGeminiModels:
    """Mock Gemini model response without making an API request."""

    def __init__(self, response_text):
        self.response_text = response_text

    def generate_content(self, **kwargs):
        return SimpleNamespace(text=self.response_text)


class FakeGeminiClient:
    def __init__(self, response_text):
        self.models = FakeGeminiModels(response_text)


def test_analyze_issue_returns_valid_result(monkeypatch):
    fake_client = FakeGeminiClient(json.dumps(VALID_AI_RESPONSE))
    monkeypatch.setattr(ai_service, "_get_gemini_client", lambda: fake_client)

    result = ai_service.analyze_issue(
        title="Large pothole on main road",
        description="There is a large pothole causing traffic problems.",
        location="Indore",
    )

    assert result["category"] == "Road Damage"
    assert result["priority"] == "High"
    assert result["summary"]
    assert result["suggested_department"]
    assert isinstance(result["confidence"], float)
    assert isinstance(result["safety_flag"], bool)


def test_analyze_issue_handles_fenced_json(monkeypatch):
    fenced = f"```json\n{json.dumps(VALID_AI_RESPONSE)}\n```"
    fake_client = FakeGeminiClient(fenced)
    monkeypatch.setattr(ai_service, "_get_gemini_client", lambda: fake_client)

    result = ai_service.analyze_issue(
        title="Pothole",
        description="Deep pothole near intersection.",
        location="Indore",
    )
    assert result["category"] == "Road Damage"


def test_analyze_issue_rejects_invalid_json(monkeypatch):
    fake_client = FakeGeminiClient("This is not valid JSON.")
    monkeypatch.setattr(ai_service, "_get_gemini_client", lambda: fake_client)

    with pytest.raises(ai_service.AIServiceError):
        ai_service.analyze_issue(
            title="Water leakage",
            description="Water is leaking from a public pipeline.",
            location="Indore",
        )


def test_analyze_issue_handles_empty_response(monkeypatch):
    fake_client = FakeGeminiClient("")
    monkeypatch.setattr(ai_service, "_get_gemini_client", lambda: fake_client)

    with pytest.raises(ai_service.AIServiceError):
        ai_service.analyze_issue(
            title="Broken streetlight",
            description="The streetlight is not working.",
            location="Indore",
        )


def test_generate_admin_briefing_success(monkeypatch):
    fake_client = FakeGeminiClient(json.dumps(VALID_BRIEFING_RESPONSE))
    monkeypatch.setattr(ai_service, "_get_gemini_client", lambda: fake_client)

    briefing = ai_service.generate_admin_briefing(
        summary_stats={"total_issues": 5, "resolved_issues": 1},
        recent_issues=[{"tracking_id": "CC-123", "title": "Pothole", "status": "Submitted"}],
    )
    assert "executive_summary" in briefing
    assert len(briefing["recommended_actions"]) == 1


def test_generate_admin_briefing_empty_stats_raises():
    with pytest.raises(ai_service.AIServiceError):
        ai_service.generate_admin_briefing({"total_issues": 0}, [])
