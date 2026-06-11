from enum import Enum
from datetime import datetime, time

class MarketMode(Enum):
    SCAN = "SCAN"       # Background intelligence
    ACTION = "ACTION"   # Execution allowed
    SILENT = "SILENT"   # UI / Voice muted (scan still ON)

MARKET_OPEN = time(9, 15)
MARKET_CLOSE = time(15, 30)

def current_market_phase():
    now = datetime.now().time()
    if now < MARKET_OPEN:
        return "PRE"
    if MARKET_OPEN <= now <= MARKET_CLOSE:
        return "LIVE"
    return "POST"


# 🔴 PATCH-6 ADDED
class AIModeGovernor:
    pass