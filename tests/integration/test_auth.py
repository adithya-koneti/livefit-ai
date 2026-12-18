from fastapi.testclient import TestClient

from app.main import app


def test_signup_login_and_logout(test_client):
    anonymous_client = TestClient(app)
    credentials = {"email": "Trainer@Example.com", "password": "secure-passphrase"}

    signup = anonymous_client.post("/api/v1/auth/signup", json=credentials)
    duplicate = anonymous_client.post(
        "/api/v1/auth/signup",
        json={"email": "trainer@example.com", "password": "another-passphrase"},
    )
    login = anonymous_client.post(
        "/api/v1/auth/login",
        json={"email": "TRAINER@example.com", "password": credentials["password"]},
    )
    rejected_login = anonymous_client.post(
        "/api/v1/auth/login",
        json={"email": credentials["email"], "password": "incorrect-password"},
    )
    unregistered_login = anonymous_client.post(
        "/api/v1/auth/login",
        json={"email": "new-trainer@example.com", "password": "secure-passphrase"},
    )

    assert signup.status_code == 201
    assert signup.json()["email"] == "trainer@example.com"
    assert duplicate.status_code == 409
    assert login.status_code == 200
    assert login.json()["user_id"] == signup.json()["user_id"]
    assert rejected_login.status_code == 401
    assert unregistered_login.status_code == 401
    assert unregistered_login.json()["detail"] == rejected_login.json()["detail"]
    assert "create an account" in unregistered_login.json()["detail"]

    account_client = TestClient(
        app,
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    logout = account_client.post("/api/v1/auth/logout")

    assert logout.status_code == 204
    assert account_client.get("/api/v1/sessions").status_code == 401


def test_workout_sessions_are_private_and_require_authentication(test_client):
    anonymous_client = TestClient(app)
    created = test_client.post(
        "/api/v1/sessions",
        json={"mode": "live", "exercise": "bicep_curl"},
    )
    signup = anonymous_client.post(
        "/api/v1/auth/signup",
        json={"email": "private@example.com", "password": "secure-passphrase"},
    )
    account_client = TestClient(
        app,
        headers={"Authorization": f"Bearer {signup.json()['access_token']}"},
    )

    assert anonymous_client.get("/api/v1/sessions").status_code == 401
    assert created.status_code == 201
    assert account_client.get(f"/api/v1/sessions/{created.json()['id']}").status_code == 404
    assert account_client.get("/api/v1/sessions").json() == []
