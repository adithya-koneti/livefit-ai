from types import SimpleNamespace

from app.services.coach_service import CoachService


def test_chat_uses_grounded_local_response_when_groq_is_not_configured(monkeypatch):
    monkeypatch.setattr(
        "app.services.coach_service.get_settings",
        lambda: SimpleNamespace(groq_api_key="", groq_model="test-model"),
    )
    service = CoachService()

    response = service.chat(
        "What should I improve?",
        {
            "exercise": "bicep_curl",
            "rep_count": 4,
            "tracking_quality": {"status": "usable"},
            "observations": [
                {"label": "Keep your upper arm close to your side."}
            ],
        },
        [],
    )

    assert response["provider"] == "fallback"
    assert "Keep your upper arm close to your side." in response["message"]
    assert "approximate visual estimates" in response["message"]


def test_chat_fallback_does_not_claim_form_was_assessed_with_poor_tracking(
    monkeypatch,
):
    monkeypatch.setattr(
        "app.services.coach_service.get_settings",
        lambda: SimpleNamespace(groq_api_key="", groq_model="test-model"),
    )
    service = CoachService()

    response = service.chat(
        "Was my form okay?",
        {
            "exercise": "shoulder_press",
            "rep_count": 0,
            "tracking_quality": {"status": "uncertain"},
            "observations": [],
        },
        [],
    )

    assert response["provider"] == "fallback"
    assert "couldn't reliably assess your form" in response["message"]


def test_chat_uses_fallback_when_configured_groq_provider_fails(monkeypatch):
    monkeypatch.setattr(
        "app.services.coach_service.get_settings",
        lambda: SimpleNamespace(groq_api_key="configured", groq_model="test-model"),
    )

    class FailedProvider:
        def __init__(self, api_key, model):
            pass

        def generate(self, system_prompt, user_prompt):
            raise RuntimeError("provider unavailable")

    monkeypatch.setattr("app.services.coach_service.GroqProvider", FailedProvider)
    response = CoachService().chat(
        "Any tips?",
        {
            "exercise": "bicep_curl",
            "rep_count": 2,
            "tracking_quality": {"status": "usable"},
            "observations": [],
        },
        [],
    )

    assert response["provider"] == "fallback"
    assert "General cue" in response["message"]
    assert "upper arms close to your sides" in response["message"]


def test_chat_fallback_answers_greetings_without_repeating_workout_cues(monkeypatch):
    monkeypatch.setattr(
        "app.services.coach_service.get_settings",
        lambda: SimpleNamespace(groq_api_key="", groq_model="test-model"),
    )

    response = CoachService().chat(
        "hi",
        {"exercise": "bodyweight_squat"},
        [],
    )

    assert response["provider"] == "fallback"
    assert "Hi!" in response["message"]
    assert "bodyweight squat" not in response["message"]


def test_chat_fallback_uses_exercise_named_in_technique_question(monkeypatch):
    monkeypatch.setattr(
        "app.services.coach_service.get_settings",
        lambda: SimpleNamespace(groq_api_key="", groq_model="test-model"),
    )

    response = CoachService().chat(
        "How do I perform overhead tricep extensions?",
        {
            "exercise": "bodyweight_squat",
            "rep_count": 0,
            "tracking_quality": {"status": "usable"},
            "observations": [],
        },
        [],
    )

    assert response["provider"] == "fallback"
    assert "overhead triceps extension" in response["message"].lower()
    assert "elbows" in response["message"]
    assert "feet planted" not in response["message"]


def test_chat_fallback_does_not_judge_form_without_completed_analysis(monkeypatch):
    monkeypatch.setattr(
        "app.services.coach_service.get_settings",
        lambda: SimpleNamespace(groq_api_key="", groq_model="test-model"),
    )

    response = CoachService().chat(
        "Did I do the form correctly?",
        {
            "status": "unavailable",
            "exercise": "bicep_curl",
        },
        [],
    )

    assert response["provider"] == "fallback"
    assert "can't confirm your bicep curl form" in response["message"]
    assert "completed analysis" in response["message"]
    assert "feet planted" not in response["message"]
