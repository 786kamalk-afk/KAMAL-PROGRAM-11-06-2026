# strategy_brain/entry_exit_planner.py

class EntryExitPlanner:

    def plan(self, structure: dict, context: dict) -> dict:
        return {
            "entry": context.get("price"),
            "stoploss": context.get("support"),
            "target": context.get("resistance")
        }
