# =========================================================
# FILE: src/ai/governance/execution_governance_hub.py
# =========================================================
# 🔥 FINAL FIXED VERSION
# ✅ NO IMPORT from execution/*
# ✅ ONLY basic validation
# ✅ Returns {"approved": bool, "reason": str}

class ExecutionGovernanceHub:
    """
    Simple governance hub – no circular imports, no heavy dependencies.
    Only validates required fields and basic sanity.
    """

    def validate_execution(self, trade: dict):
        """
        Validate trade plan before execution.
        trade dict must contain: symbol, side, quantity, price
        """
        required_fields = ["symbol", "side", "quantity", "price"]

        for field in required_fields:
            if field not in trade:
                return {
                    "approved": False,
                    "reason": f"Missing field: {field}"
                }

        # Basic validation
        if trade["quantity"] <= 0:
            return {"approved": False, "reason": "Invalid quantity (must be > 0)"}

        if trade["price"] <= 0:
            return {"approved": False, "reason": "Invalid price (must be > 0)"}

        # Optional: side check
        if trade["side"] not in ["BUY", "SELL"]:
            return {"approved": False, "reason": "Side must be BUY or SELL"}

        return {
            "approved": True,
            "reason": "Approved by governance"
        }


# 🔥 SINGLETON (safe to import anywhere)
execution_governance_hub = ExecutionGovernanceHub()