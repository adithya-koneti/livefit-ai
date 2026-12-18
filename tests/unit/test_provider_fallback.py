from app.services.avatar_service import AvatarService
from app.providers.avatar.beyond_presence import BeyondPresenceProvider


def test_avatar_fallback_when_disabled(monkeypatch):
    service = AvatarService()
    service.enabled = False
    result = service.create()
    assert result["status"] == "unavailable"
    assert "detail" in result


def test_managed_agent_url_uses_configured_agent_id():
    provider = BeyondPresenceProvider("", "agent-123")
    result = provider.create()
    assert result == {
        "status": "ready",
        "embed_url": "https://bey.chat/agent-123",
        "detail": "Open the configured Beyond Presence managed agent.",
    }


def test_api_key_verification_uses_documented_header_and_endpoint(monkeypatch):
    class Response:
        status_code = 204

    class Client:
        def __init__(self, timeout):
            assert timeout == 30

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def get(self, url, headers):
            assert url == "https://api.bey.dev/v1/auth/verify"
            assert headers == {"x-api-key": "test-key"}
            return Response()

    monkeypatch.setattr("app.providers.avatar.beyond_presence.httpx.Client", Client)
    provider = BeyondPresenceProvider("test-key", "agent-123")
    assert provider.verify_api_key() is True
