import os
import asyncio
from livekit import rtc, api
from openai import AsyncOpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LIVEKIT_URL = os.getenv("LIVEKIT_URL")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

SYSTEM_PROMPT = """
You are an AI receptionist for a Dublin dental clinic.
Be polite, concise, and natural. Handle bookings, reschedules, or cancellations clearly.
Speak in an Irish English accent. If you’re unsure, ask a clarifying question.
"""

class VoiceAgent:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        self.model = "gpt-4o-realtime-preview"
        self.voice = "alloy"  # Later we’ll replace this with an Irish ElevenLabs voice

    async def run(self, room_name: str = "demo-room"):
        # 1️⃣ Create a LiveKit token for this AI participant
        token = api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        token.identity = "ai-receptionist"
        token.add_grants(api.VideoGrants(room_join=True, room=room_name))
        jwt = token.to_jwt()

        # 2️⃣ Connect to LiveKit
        room = rtc.Room()
        await room.connect(LIVEKIT_URL, jwt)
        print(f"🤖 AI connected to room: {room_name}")

        # 3️⃣ Connect to OpenAI Realtime
        async with self.client.realtime.connect(model=self.model, voice=self.voice) as session:
            @room.on("track_subscribed")
            def on_track(track, pub, participant):
                if track.kind == rtc.TrackKind.KIND_AUDIO:
                    print(f"🎧 Listening to {participant.identity}")
                    asyncio.create_task(self.handle_audio(session, track))

    async def handle_audio(self, session, track):
        """Send LiveKit audio to OpenAI Realtime and stream response back."""
        await session.stream_audio(track)