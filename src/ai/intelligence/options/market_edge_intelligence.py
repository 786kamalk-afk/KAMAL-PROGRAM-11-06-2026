class MarketEdgeIntelligence:

    def __init__(self):
        pass

    def analyze(self, context):
        try:
            edge_score = 0.0

            iv = self._iv_logic(context)
            pcr = self._pcr_logic(context)
            gamma = self._gamma_logic(context)
            event = self._event_logic(context)

            # 🔥 FINAL EDGE SCORE
            edge_score = (
                iv * 0.25 +
                pcr * 0.25 +
                gamma * 0.30 +
                event * 0.20
            )

            return {
                "edge_score": round(edge_score, 3),
                "iv_score": iv,
                "pcr_score": pcr,
                "gamma_score": gamma,
                "event_score": event
            }

        except Exception as e:
            return {"edge_score": 0.0, "error": str(e)}

    # =========================

    def _iv_logic(self, context):
        iv = context.get("iv", 0.2)

        if iv > 0.25:
            return 0.7   # premium high → selling edge
        elif iv < 0.15:
            return 0.6   # cheap options → buying edge
        return 0.5

    # =========================

    def _pcr_logic(self, context):
        pcr = context.get("pcr", 1.0)

        if pcr > 1.2:
            return 0.7   # bullish
        elif pcr < 0.8:
            return 0.3   # bearish
        return 0.5

    # =========================

    def _gamma_logic(self, context):
        gamma = context.get("gamma", {})

        if gamma.get("strong_wall"):
            return 0.7

        if gamma.get("neutral"):
            return 0.5

        return 0.4

    # =========================

    def _event_logic(self, context):
        event = context.get("event", False)

        if event:
            return 0.3   # risky
        return 0.6