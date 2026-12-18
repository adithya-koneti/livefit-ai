from fastapi.testclient import TestClient
from app.main import app


def test_health(test_client):
    response = test_client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_get_session(test_client):
    created = test_client.post("/api/v1/sessions", json={"mode": "live", "exercise": "bodyweight_squat"})
    assert created.status_code == 201
    session_id = created.json()["id"]
    fetched = test_client.get(f"/api/v1/sessions/{session_id}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == session_id


def test_unknown_session(test_client):
    response = test_client.get("/api/v1/sessions/missing")
    assert response.status_code == 404


def test_chat_endpoint_returns_and_persists_local_fallback(test_client, monkeypatch):
    from app.services import coach_service

    monkeypatch.setattr(
        coach_service,
        "get_settings",
        lambda: type(
            "Settings",
            (),
            {"groq_api_key": "", "groq_model": "test-model"},
        )(),
    )
    created = test_client.post(
        "/api/v1/sessions",
        json={"mode": "live", "exercise": "bicep_curl"},
    )
    session_id = created.json()["id"]

    try:
        response = test_client.post(
            f"/api/v1/sessions/{session_id}/chat",
            json={"message": "What should I focus on?"},
        )
        history = test_client.get(f"/api/v1/sessions/{session_id}/chat")
    finally:
        test_client.delete(f"/api/v1/sessions/{session_id}")

    assert response.status_code == 200
    assert response.json()["provider"] == "fallback"
    assert "bicep curl" in response.json()["message"]
    assert history.json()[-1]["provider"] == "fallback"
    assert history.json()[-1]["model"] is None


def test_chat_endpoint_responds_to_the_current_question(test_client, monkeypatch):
    from app.services import coach_service

    monkeypatch.setattr(
        coach_service,
        "get_settings",
        lambda: type(
            "Settings",
            (),
            {"groq_api_key": "", "groq_model": "test-model"},
        )(),
    )
    created = test_client.post(
        "/api/v1/sessions",
        json={"mode": "live", "exercise": "bodyweight_squat"},
    )
    session_id = created.json()["id"]

    greeting = test_client.post(
        f"/api/v1/sessions/{session_id}/chat",
        json={"message": "hi"},
    )
    technique = test_client.post(
        f"/api/v1/sessions/{session_id}/chat",
        json={"message": "How do I perform overhead tricep extensions?"},
    )

    assert greeting.status_code == 200
    assert "Hi!" in greeting.json()["message"]
    assert "bodyweight squat" not in greeting.json()["message"]
    assert technique.status_code == 200
    assert "overhead triceps extension" in technique.json()["message"].lower()
    assert "elbows" in technique.json()["message"]
    assert "feet planted" not in technique.json()["message"]


def test_create_session_accepts_supported_arm_exercises(test_client):
    for exercise in (
        "bicep_curl",
        "overhead_triceps_extension",
        "shoulder_press",
        "lateral_raise",
    ):
        response = test_client.post(
            "/api/v1/sessions",
            json={"mode": "live", "exercise": exercise},
        )

        assert response.status_code == 201
        assert response.json()["exercise"] == exercise


def test_create_session_rejects_unsupported_exercise(test_client):
    response = test_client.post(
        "/api/v1/sessions",
        json={"mode": "live", "exercise": "made_up_exercise"},
    )

    assert response.status_code == 422


def test_live_finish_saves_summary_and_is_idempotent(test_client):
    from threading import Lock

    from app.api.routes import live

    created = test_client.post(
        "/api/v1/sessions",
        json={"mode": "live", "exercise": "bodyweight_squat"},
    )
    session_id = created.json()["id"]

    class Squat:
        rep_count = 2
        rep_observations = [
            {"minimum_knee_angle": 110},
            {"minimum_knee_angle": 130},
        ]

    class Counter:
        squat = Squat()
        rep_count = 2
        rep_observations = Squat.rep_observations

    class Pose:
        closed = False

        def close(self):
            self.closed = True

    pose = Pose()
    live.live_state[session_id] = {
        "counter": Counter(),
        "pose": pose,
        "sampled_frames": 4,
        "usable_frames": 3,
        "last_features": {"left_knee_angle": 110},
        "lock": Lock(),
    }

    try:
        first = test_client.post(f"/api/v1/sessions/{session_id}/finish")
        second = test_client.post(f"/api/v1/sessions/{session_id}/finish")
        analysis = test_client.get(f"/api/v1/sessions/{session_id}/analysis")
    finally:
        live.live_state.pop(session_id, None)

    assert first.status_code == 200
    assert first.json()["rep_count"] == 2
    assert second.status_code == 200
    assert second.json()["rep_count"] == 2
    assert analysis.json()["rep_count"] == 2
    assert analysis.json()["observations"][0]["count"] == 1
    assert pose.closed


def test_live_state_reuses_pose_processor(test_client, monkeypatch):
    from app.api.routes import live

    session_id = "live-state-reuse-test"
    created_states = []
    monkeypatch.setattr(
        live,
        "create_live_state",
        lambda exercise: created_states.append({"exercise": exercise}) or created_states[-1],
    )

    try:
        first = live.get_live_state(session_id, "bodyweight_squat")
        second = live.get_live_state(session_id, "bodyweight_squat")
    finally:
        live.live_state.pop(session_id, None)

    assert first is second
    assert len(created_states) == 1


def test_failed_recorded_analysis_is_logged_and_reported(test_client, monkeypatch, caplog):
    import logging

    from app.api.routes import analysis

    created = test_client.post(
        "/api/v1/sessions",
        json={"mode": "recorded", "exercise": "bodyweight_squat"},
    )
    session_id = created.json()["id"]

    class FailedAnalysis:
        def analyze_video(self, path, exercise):
            raise RuntimeError("decoder failure")

    monkeypatch.setattr(analysis, "AnalysisService", FailedAnalysis)
    with caplog.at_level(logging.ERROR, logger="app.api.routes.analysis"):
        analysis.process_recorded(session_id, "missing-video.mp4")

    response = test_client.get(f"/api/v1/sessions/{session_id}/analysis")
    test_client.delete(f"/api/v1/sessions/{session_id}")

    assert "Recorded analysis failed" in caplog.text
    assert "decoder failure" in caplog.text
    assert response.status_code == 200
    assert response.json()["status"] == "failed"
    assert "API terminal logs" in response.json()["message"]


def test_app_startup_recovers_interrupted_recorded_analysis(test_client, test_session_factory):
    from app.repositories.database import WorkoutSession

    created = test_client.post(
        "/api/v1/sessions",
        json={"mode": "recorded", "exercise": "bodyweight_squat"},
    )
    session_id = created.json()["id"]
    db = test_session_factory()
    try:
        row = db.query(WorkoutSession).filter_by(id=session_id).first()
        row.status = "processing"
        db.commit()
    finally:
        db.close()

    with TestClient(app, headers=dict(test_client.headers)) as startup_client:
        response = startup_client.get(f"/api/v1/sessions/{session_id}/analysis")
        startup_client.delete(f"/api/v1/sessions/{session_id}")

    assert response.json()["status"] == "failed"
