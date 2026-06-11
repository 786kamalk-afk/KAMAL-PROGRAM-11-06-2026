import pyttsx3
from datetime import datetime

class VoiceMorningBrief:
    """
    Hinglish voice briefing before market open.
    Read-only. No execution.
    """

    def __init__(self, plan: dict):
        self.plan = plan
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 165)  # calm trader pace
        self.engine.setProperty("volume", 1.0)

    def speak(self):
        text = self._build_text()
        self.engine.say(text)
        self.engine.runAndWait()

    def _build_text(self):
        lines = []

        lines.append("Good morning trader.")
        lines.append(f"Aaj ki date {datetime.now().strftime('%d %B')} hai.")

        regime = self.plan.get("regime", "")
        expiry = self.plan.get("expiry", "")
        bias = self.plan.get("bias", "")
        if_then = self.plan.get("if_then", [])

        if regime:
            lines.append(f"Market regime aaj {regime} lag raha hai.")

        if expiry:
            lines.append(f"Expiry context: {expiry}.")

        if bias:
            lines.append(f"Aaj ka bias: {bias}.")

        if if_then:
            lines.append("Aaj ke important rules sun lo.")
            for r in if_then:
                lines.append(f"Agar {r['if']}, to {r['then']}.")

        lines.append("Yaad rakho. Wait karna bhi ek trade hota hai.")
        lines.append("Over trade nahi karna. Capital bachana priority hai.")
        lines.append("All the best. Scan on, action tabhi jab edge mile.")

        return " ".join(lines)
