from livekit import api
import os
import uuid
from datetime import timedelta


class LiveKitService:
    """Handles token generation for connecting users or AI agents to LiveKit rooms."""

    def __init__(self):
        self.api_key = os.getenv("LIVEKIT_API_KEY")
        self.api_secret = os.getenv("LIVEKIT_API_SECRET")
        self.url = os.getenv("LIVEKIT_URL")

    def create_token(self, identity: str | None = None, room_name: str = "demo-room"):
        """Generate a secure token to join a LiveKit room."""
        if not identity:
            identity = f"user-{uuid.uuid4().hex[:6]}"

        # Define permissions for joining a specific room
        grant = api.VideoGrants(room_join=True, room=room_name)

        #  Build the access token correctly
        token = api.AccessToken(self.api_key, self.api_secret)
        token.identity = identity
        token.ttl = timedelta(hours=1)  #  must be timedelta, not int
        token.grants = grant

        return {
            "token": token.to_jwt(),
            "url": self.url,
            "room": room_name,
            "identity": identity,
        }