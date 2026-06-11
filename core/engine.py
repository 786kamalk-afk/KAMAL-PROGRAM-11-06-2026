def run_engine():
    from core.orchestrator import Orchestrator

    orchestrator = Orchestrator()

    print("🚀 ENGINE STARTED")

    while True:
        orchestrator.run_cycle()