import logging
from app.core.config import get_settings
from app.providers.avatar.beyond_presence import BeyondPresenceProvider

logger = logging.getLogger(__name__)


class AvatarService:
    def __init__(self):
        settings = get_settings()
        self.enabled = settings.beyond_presence_enabled
        self.provider = BeyondPresenceProvider(
            settings.beyond_presence_api_key,
            settings.beyond_presence_agent_id,
        )

    def create(self) -> dict:
        if not self.enabled:
            return {"status": "unavailable", "detail": "Beyond Presence is disabled"}
        try:
            return self.provider.create()
        except Exception as exc:
            logger.warning("Avatar provider unavailable: %s", exc)
            return {"status": "fallback", "detail": str(exc)}

    def verify_api_key(self) -> dict:
        if not self.provider.api_key:
            return {"configured": False, "valid": None, "detail": "API key is not configured"}
        try:
            valid = self.provider.verify_api_key()
            return {
                "configured": True,
                "valid": valid,
                "detail": "API key is valid" if valid else "API key was rejected",
            }
        except Exception as exc:
            logger.warning("Beyond Presence API key verification failed: %s", exc)
            return {"configured": True, "valid": None, "detail": "Could not verify API key"}
