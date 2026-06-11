from typing import List, Dict, Any, Optional
from ai.intelligence.voice.voice_listener import VoiceListener
from ai.intelligence.voice.voice_command_router import VoiceCommandRouter
from ai.intelligence.copilot.trader_copilot import TraderCopilot


class VoiceCopilot:
    def __init__(self, program_ai):
        self.listener = VoiceListener()
        self.router = VoiceCommandRouter()
        self.copilot = TraderCopilot(program_ai)

    def listen_and_respond(self, market_context):
        voice_text = self.listener.listen()

        if voice_text.startswith("[VOICE_ERROR]"):
            return {"status": "ERROR", "message": voice_text}

        intent = self.router.route(voice_text)

        if intent == "NO_TRADE":
            return {
                "status": "SILENT_MODE",
                "message": "No trade mode activated by trader"
            }

        response = self.copilot.ask(
            voice_text,
            market_context
        )

        return {
            "status": "OK",
            "voice_text": voice_text,
            "intent": intent,
            "ai_response": response
        }
