# src/ai/intelligence/options/price_path_rate_attractor_engine.py

from datetime import datetime
from typing import Dict, List, Tuple
import math


class PricePathRateAttractorEngine:
    """
    PRICE-PATH & RATE-ATTRACTOR INTELLIGENCE (v1.0)

    ROLE:
    - Predict next-session RATE ZONES (not direction)
    - Identify STRIKE PRESSURE + PREMIUM TRAPS
    - Provide TIME-WINDOW coupling
    - NO execution, NO sizing, NO final decisions

    OUTPUT feeds:
    - PreMarketPlanningEngine
    - MarketIntentEngine
    - Master Agent (planning memory)
    """

    VERSION = "1.0"

    def __init__(self):
        self.generated_at = datetime.now().isoformat()

    # =====================================================
    # MAIN ENTRY
    # =====================================================
    def analyze(
        self,
        symbol: str,
        spot_close: float,
        prev_day_profile: Dict,        # VAH, VAL, POC, IBH, IBL
        vwap_context: Dict,            # prev_vwap, dev_bands
        oi_snapshot: Dict,             # strike -> {ce_oi, pe_oi, change}
        iv_context: Dict,              # iv_rank, iv_trend
        expiry_context: Dict,          # days_to_expiry, weekly/monthly
        calendar_context: Dict         # holiday, event, expiry_shift
    ) -> Dict:

        # -----------------------------
        # 1) BUILD RATE BUCKETS
        # -----------------------------
        buckets = self._build_rate_buckets(
            spot_close,
            prev_day_profile,
            vwap_context
        )

        # -----------------------------
        # 2) STRIKE–RATE COUPLING
        # -----------------------------
        strike_pressure = self._strike_pressure_map(
            buckets, oi_snapshot, expiry_context
        )

        # -----------------------------
        # 3) ATTRACTOR SCORING
        # -----------------------------
        attractors = []
        for b in buckets:
            score, reasons = self._score_bucket(
                bucket=b,
                strike_pressure=strike_pressure,
                iv_context=iv_context,
                expiry_context=expiry_context,
                calendar_context=calendar_context
            )
            if score >= 0.45:
                attractors.append({
                    "rate_zone": b["zone"],
                    "score": round(score, 2),
                    "expected_behavior": b["behavior"],
                    "best_time_window": b["time_window"],
                    "strike_pressure": strike_pressure.get(b["zone"], []),
                    "invalidate_if": b["invalidate_if"],
                    "reasons": reasons
                })

        return {
            "engine": "PricePathRateAttractorEngine",
            "version": self.VERSION,
            "symbol": symbol,
            "generated_at": self.generated_at,
            "attractors": sorted(attractors, key=lambda x: x["score"], reverse=True),
            "notes": "Rate zones are probabilistic magnets, not trade signals."
        }

    # =====================================================
    # RATE BUCKETS (FISH-TRAP ZONES)
    # =====================================================
    def _build_rate_buckets(
        self,
        spot: float,
        profile: Dict,
        vwap_ctx: Dict
    ) -> List[Dict]:

        vah = profile.get("VAH")
        val = profile.get("VAL")
        poc = profile.get("POC")
        prev_vwap = vwap_ctx.get("prev_vwap")

        step = self._round_step(spot)

        buckets = []

        def zone(low, high, behavior, tw, inv):
            buckets.append({
                "zone": f"{int(low)}-{int(high)}",
                "low": low,
                "high": high,
                "behavior": behavior,
                "time_window": tw,
                "invalidate_if": inv
            })

        # VALUE AREA MAGNET
        if val and vah:
            zone(
                val, vah,
                behavior="value_reversion / premium_decay",
                tw="09:45-11:30",
                inv="sustained acceptance outside value"
            )

        # VWAP MAGNET
        if prev_vwap:
            zone(
                prev_vwap - step,
                prev_vwap + step,
                behavior="auction_balance / trap_zone",
                tw="09:30-10:30",
                inv="trend acceptance away from vwap"
            )

        # ABOVE VAH (FAKE BREAKOUT ZONE)
        if vah:
            zone(
                vah + step,
                vah + 3 * step,
                behavior="false_breakout_sell_zone",
                tw="10:00-12:00",
                inv="strong volume acceptance above"
            )

        # BELOW VAL (STOP HUNT ZONE)
        if val:
            zone(
                val - 3 * step,
                val - step,
                behavior="stop_hunt_then_revert",
                tw="09:30-11:00",
                inv="trend continuation below value"
            )

        return buckets

    # =====================================================
    # STRIKE PRESSURE MAP
    # =====================================================
    def _strike_pressure_map(
        self,
        buckets: List[Dict],
        oi: Dict,
        expiry_ctx: Dict
    ) -> Dict[str, List[str]]:

        pressure = {}

        for b in buckets:
            z_low, z_high = b["low"], b["high"]
            strikes_in_zone = []

            for strike, data in oi.items():
                try:
                    s = float(strike)
                except:
                    continue

                if abs(s - ((z_low + z_high) / 2)) <= self._round_step(s) * 2:
                    ce = data.get("ce_oi", 0)
                    pe = data.get("pe_oi", 0)
                    change = data.get("change", 0)

                    if ce + pe > 0 and abs(change) > 0:
                        strikes_in_zone.append(strike)

            if strikes_in_zone:
                pressure[b["zone"]] = strikes_in_zone

        return pressure

    # =====================================================
    # ATTRACTOR SCORING
    # =====================================================
    def _score_bucket(
        self,
        bucket: Dict,
        strike_pressure: Dict,
        iv_context: Dict,
        expiry_context: Dict,
        calendar_context: Dict
    ) -> Tuple[float, List[str]]:

        score = 0.0
        reasons = []

        # Strike gravity
        if bucket["zone"] in strike_pressure:
            score += 0.25
            reasons.append("Strike OI gravity present")

        # IV behavior
        if iv_context.get("iv_rank", 50) > 60:
            score += 0.15
            reasons.append("High IV favors traps")
        if iv_context.get("iv_trend") == "falling":
            score += 0.10
            reasons.append("IV compression tailwind")

        # Expiry pressure
        if expiry_context.get("days_to_expiry", 5) <= 2:
            score += 0.20
            reasons.append("Near expiry magnet behavior")

        # Calendar distortion
        if calendar_context.get("holiday_tomorrow"):
            score += 0.10
            reasons.append("Holiday distortion (thin liquidity)")
        if calendar_context.get("event_risk"):
            score -= 0.15
            reasons.append("Event risk (avoid overconfidence)")

        return score, reasons

    # =====================================================
    # HELPERS
    # =====================================================
    def _round_step(self, price: float) -> float:
        if price >= 30000:
            return 100
        elif price >= 15000:
            return 50
        return 25
