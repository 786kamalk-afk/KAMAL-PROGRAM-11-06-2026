class KillSwitch:
    def __init__(self):
        self.active = False

    def enable(self, reason="manual"):
        self.active = True
        print(f"[KILL SWITCH] ENABLED — {reason}")

    def disable(self):
        self.active = False
        print("[KILL SWITCH] DISABLED")

    def allow(self):
        return not self.active
