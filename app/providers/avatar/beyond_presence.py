from urllib.parse import quote

import httpx
from app.providers.avatar.base import AvatarProvider


class BeyondPresenceProvider(AvatarProvider):
    API_BASE_URL = "https://api.bey.dev"
    MANAGED_AGENT_BASE_URL = "https://bey.chat"

    def __init__(self, api_key: str, agent_id: str):
        self.api_key = api_key
        self.agent_id = agent_id.strip()

    def create(self) -> dict:
        if not self.agent_id:
            raise RuntimeError("Beyond Presence agent ID is not configured")
        if not self.agent_id.replace("-", "").isalnum():
            raise RuntimeError("Beyond Presence agent ID contains unsupported characters")
        agent_id = quote(self.agent_id, safe="")
        return {
            "status": "ready",
            "embed_url": f"{self.MANAGED_AGENT_BASE_URL}/{agent_id}",
            "detail": "Open the configured Beyond Presence managed agent.",
        }

    def verify_api_key(self) -> bool:
        if not self.api_key:
            raise RuntimeError("Beyond Presence API key is not configured")
        with httpx.Client(timeout=30) as client:
            response = client.get(
                f"{self.API_BASE_URL}/v1/auth/verify",
                headers={"x-api-key": self.api_key},
            )
            if response.status_code == 204:
                return True
            if response.status_code == 401:
                return False
            response.raise_for_status()
            return False
