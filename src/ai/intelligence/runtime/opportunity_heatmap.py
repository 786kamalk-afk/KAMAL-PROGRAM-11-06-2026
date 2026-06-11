from collections import deque, defaultdict
from datetime import datetime
from ai.intelligence.debug_imports import trace


class OpportunityHeatmap:
    """
    Background-only. No execution.
    Maintains rolling heat by time & strike bucket.
    WITH ADAPTIVE EDGE BOOST SYSTEM
    """

    def __init__(self, window=120):
        self.window = window
        self.timeline = deque(maxlen=window)  # [(ts, snapshot)]
        self.heat = defaultdict(float)         # {(bucket, minute): heat}
        
        # 🆕 ADDED: Edge boost tracking system
        self.zone_heat = {}    # key: (atm, strike) -> cumulative score
        self.zone_hits = {}    # key: (atm, strike) -> hit count
        self.last_decay_time = datetime.now()
        
        print("🔥 HEATMAP WITH EDGE BOOST INITIALIZED")

    def _bucket_strike(self, atm, strike):
        # bucket by relative distance
        return int((strike - atm) / 50)  # adjust step if needed

    def ingest(self, *, ts, atm, strikes, signals):
        """
        signals: dict with keys:
        edge_strength, crowd_pain, theta_accel, iv_lie, expiry_gravity, session_score
        """
        snapshot = {
            "ts": ts,
            "atm": atm,
            "signals": signals,
            "strikes": strikes
        }
        self.timeline.append(snapshot)

        for s in strikes:
            b = self._bucket_strike(atm, s)
            heat = (
                0.30 * signals.get("edge_strength", 0) +
                0.20 * signals.get("crowd_pain", 0) +
                0.20 * signals.get("theta_accel", 0) +
                0.15 * signals.get("iv_lie", 0) +
                0.10 * signals.get("expiry_gravity", 0) +
                0.05 * signals.get("session_score", 0)
            )
            key = (b, ts.strftime("%H:%M"))
            self.heat[key] = round(100 * heat, 2)
            
            # 🆕 ADDED: Zone-based heat tracking for edge boost
            zone_key = (atm, s)
            edge_strength = signals.get("edge_strength", 0)
            
            # Only track if edge exists
            if edge_strength > 0.3:
                self.zone_heat[zone_key] = self.zone_heat.get(zone_key, 0) + edge_strength * 10
                self.zone_hits[zone_key] = self.zone_hits.get(zone_key, 0) + 1

        trace("HEATMAP", "Ingested snapshot", {
            "time": ts.strftime("%H:%M"),
            "buckets": list({self._bucket_strike(atm, s) for s in strikes}),
            "edge_strength": signals.get("edge_strength", 0)
        })
        
        # 🆕 ADDED: Apply decay periodically
        self._apply_decay_if_needed(ts)

    def top_zones(self, threshold=70):
        """Return hot zones crossing threshold."""
        zones = [
            {"bucket": b, "minute": m, "heat": h}
            for (b, m), h in self.heat.items() if h >= threshold
        ]
        zones.sort(key=lambda x: x["heat"], reverse=True)
        return zones[:5]

    # 🆕 ADDED: DECAY SYSTEM
    def _apply_decay_if_needed(self, current_time):
        """Apply decay to heatmap data periodically"""
        time_diff = (current_time - self.last_decay_time).total_seconds()
        
        # Decay every 60 seconds
        if time_diff > 60:
            self.decay(rate=0.95)
            self.last_decay_time = current_time

    def decay(self, rate=0.95):
        """
        Apply decay to heatmap scores
        rate: decay factor (0.95 = 5% decay)
        """
        decayed_keys = []
        
        for k in list(self.zone_heat.keys()):
            self.zone_heat[k] *= rate
            
            # Remove if too low
            if self.zone_heat[k] < 1.0:
                decayed_keys.append(k)
        
        # Clean up decayed zones
        for k in decayed_keys:
            self.zone_heat.pop(k, None)
            self.zone_hits.pop(k, None)
        
        trace("HEATMAP", f"Applied decay ({rate})", {
            "remaining_zones": len(self.zone_heat),
            "decayed_zones": len(decayed_keys)
        })

    # 🆕 ADDED: EDGE BOOST SYSTEM
    def boost_if_repeated(self, min_hits=3):
        """
        Calculate edge boost based on repeated opportunities
        Returns: boost value (0.0 to 0.05 max per cycle)
        """
        if not self.zone_hits:
            return 0.0
        
        total_boost = 0.0
        boosted_zones = []
        
        for zone_key, hit_count in self.zone_hits.items():
            if hit_count >= min_hits:
                heat_value = self.zone_heat.get(zone_key, 0)
                
                # Calculate boost based on heat and hits
                zone_boost = min(0.02 * (hit_count - min_hits + 1), 0.05)
                zone_boost = min(zone_boost, heat_value / 100)  # Cap by heat
                
                total_boost = max(total_boost, zone_boost)
                boosted_zones.append({
                    "zone": zone_key,
                    "hits": hit_count,
                    "heat": heat_value,
                    "boost": zone_boost
                })
        
        # Hard cap at 0.05 per cycle
        total_boost = min(total_boost, 0.05)
        
        if total_boost > 0:
            trace("HEATMAP_BOOST", f"Applying boost: {total_boost:.3f}", {
                "boosted_zones": len(boosted_zones),
                "total_zones": len(self.zone_hits),
                "max_boost": 0.05
            })
        
        return round(total_boost, 3)

    def get_boost_stats(self):
        """Get statistics about heatmap boost system"""
        total_zones = len(self.zone_hits)
        high_hit_zones = sum(1 for h in self.zone_hits.values() if h >= 3)
        
        return {
            "total_tracked_zones": total_zones,
            "zones_with_3+_hits": high_hit_zones,
            "max_possible_boost": 0.05,
            "current_max_boost": self.boost_if_repeated(min_hits=3),
            "avg_hits": sum(self.zone_hits.values()) / total_zones if total_zones > 0 else 0
        }