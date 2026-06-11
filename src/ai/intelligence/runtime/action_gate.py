from src.intelligence.debug_imports import trace

def allow_action(scan_output, capital_state, expiry_state):
    """
    Converts POSSIBILITY → PERMISSION
    """

    if scan_output["hunt_mode"] != "ATTACK":
        trace("ACTION_GATE", "Blocked: not ATTACK mode")
        return False

    if scan_output["danger"]:
        trace("ACTION_GATE", "Blocked: danger zone")
        return False

    if capital_state.get("drawdown_pct", 0) > 0.03:
        trace("ACTION_GATE", "Blocked: capital stress")
        return False

    if not expiry_state.get("trade_allowed", True):
        trace("ACTION_GATE", "Blocked: expiry rules")
        return False

    trace("ACTION_GATE", "ACTION PERMITTED")
    return True
