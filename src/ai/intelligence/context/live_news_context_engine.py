from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime, timedelta


@dataclass
class NewsContext:
    event_risk: str                 # LOW / MEDIUM / HIGH
    event_type: str                 # RBI / EARNINGS / MACRO / GEO / NONE
    volatility_bias: str            # UP / DOWN / NEUTRAL
    execution_hint: str             # NORMAL / CAUTION / AVOID
    time_to_event_min: Optional[int]
    headline_severity: str           # SOFT / HARD


class LiveNewsContextEngine:
    """
    Converts live news & scheduled events into execution context.
    """

    HIGH_IMPACT_KEYWORDS = {
        "RBI": ["rbi", "repo", "policy", "rate decision"],
        "FED": ["fed", "fomc", "powell"],
        "MACRO": ["inflation", "cpi", "gdp", "jobs"],
        "GEO": ["war", "conflict", "sanction"],
        "EARNINGS": ["results", "earnings", "profit", "loss"]
    }

    def evaluate(
        self,
        *,
        headlines: List[str],
        scheduled_events: List[Dict],   # [{type, time}]
        now: Optional[datetime] = None
    ) -> NewsContext:

        now = now or datetime.utcnow()

        # ---- Scheduled Event Check ----
        nearest_event = None
        min_minutes = None
        for ev in scheduled_events:
            ev_time = ev.get("time")
            if not ev_time:
                continue
            minutes = int((ev_time - now).total_seconds() / 60)
            if minutes >= 0 and (min_minutes is None or minutes < min_minutes):
                min_minutes = minutes
                nearest_event = ev

        # ---- Headline Scan ----
        severity = "SOFT"
        detected_type = "NONE"
        for h in headlines[:10]:  # cap scan
            h_low = h.lower()
            for etype, keys in self.HIGH_IMPACT_KEYWORDS.items():
                if any(k in h_low for k in keys):
                    detected_type = etype
                    severity = "HARD"
                    break
            if severity == "HARD":
                break

        # ---- Risk Assessment ----
        event_risk = "LOW"
        execution = "NORMAL"
        vol_bias = "NEUTRAL"

        if min_minutes is not None and min_minutes <= 60:
            event_risk = "HIGH"
            execution = "AVOID"
            vol_bias = "UP"
        elif severity == "HARD":
            event_risk = "MEDIUM"
            execution = "CAUTION"
            vol_bias = "UP"

        return NewsContext(
            event_risk=event_risk,
            event_type=detected_type,
            volatility_bias=vol_bias,
            execution_hint=execution,
            time_to_event_min=min_minutes,
            headline_severity=severity
        )
