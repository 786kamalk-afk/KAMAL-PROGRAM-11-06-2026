"""
CAPITAL MOOD GOVERNOR 🧠
Controls overall emotional bias of the Money Memory Brain system.

Mood is derived from recent performance, volatility regime, and trade success rate.
Used by the Pre-Market Thinker (3️⃣ Wiring) to decide aggression level and exposure.
"""

from datetime import datetime, timedelta
import random

class CapitalMoodGovernor:
    def __init__(self):
        # Default states
        self.current_mood = "NORMAL"
        self.last_update = datetime.now()
        self.success_streak = 0
        self.failure_streak = 0
        self.pnl_history = []

    def update_mood(self, pnl):
        """Update internal mood based on recent PnL and streaks."""
        self.pnl_history.append(pnl)
        if pnl > 0:
            self.success_streak += 1
            self.failure_streak = 0
        else:
            self.failure_streak += 1
            self.success_streak = 0

        # Mood logic
        if self.success_streak >= 3:
            self.current_mood = "AGGRESSIVE"
        elif self.failure_streak >= 3:
            self.current_mood = "CAUTIOUS"
        else:
            self.current_mood = "NORMAL"

        self.last_update = datetime.now()

    def get_mood(self):
        """
        Returns the current mood safely.
        Possible values: 'NORMAL', 'AGGRESSIVE', 'CAUTIOUS'
        """
        return self.current_mood

    def randomize_mood(self):
        """Used in simulation or reset — applies slight randomness."""
        self.current_mood = random.choice(["NORMAL", "CAUTIOUS", "AGGRESSIVE"])
        return self.current_mood

    def summarize(self):
        """Return human-readable diagnostic summary."""
        return {
            "current_mood": self.current_mood,
            "success_streak": self.success_streak,
            "failure_streak": self.failure_streak,
            "last_update": self.last_update.strftime("%Y-%m-%d %H:%M:%S"),
            "sample_pnl": self.pnl_history[-3:] if len(self.pnl_history) > 0 else [],
        }


if __name__ == "__main__":
    mood = CapitalMoodGovernor()
    print("🧠 Initial Mood:", mood.get_mood())
    for pnl in [200, -100, 150, 300, 400]:
        mood.update_mood(pnl)
        print("→ Mood after PnL", pnl, "=", mood.get_mood())
    print(mood.summarize())
