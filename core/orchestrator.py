class Orchestrator:

    def __init__(self):
        from src.ai.intelligence.runtime.scan_loop import ScanLoop
        self.scan_loop = ScanLoop()

    def run_cycle(self):
        print("\n🧠 ORCHESTRATOR: Starting cycle")

        result = self.scan_loop.run_scan_cycle()

        print("🧠 ORCHESTRATOR: Cycle complete")

        return result