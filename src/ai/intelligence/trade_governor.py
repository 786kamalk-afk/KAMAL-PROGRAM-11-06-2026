class TradeGovernor:
    """
    Capital & Regime Protection Brain
    """
    
    def __init__(self):
        pass
    
    def allow_trade(self, ctx: dict) -> (bool, str):
        # 🆕 NEW: COMMODITY_FNO BLOCK ADDED AT THE VERY TOP
        if ctx.get("segment") == "COMMODITY_FNO":
            if ctx.get("commodity_event_risk"):
                return False, "COMMODITY_EVENT_RISK"
            if ctx.get("inventory_data", {}).get("critical_level"):
                return False, "COMMODITY_INVENTORY_RISK"
        
        # EXISTING EQUITY_FNO block
        if ctx.get("segment") == "EQUITY_FNO":
            if ctx.get("event_risk"):
                return False, "EQUITY_EVENT_RISK"
        
        # 🆕 ADDING INDEX_OPTIONS BLOCK
        if ctx.get("segment") == "INDEX_OPTIONS":
            # Index options specific checks
            if ctx.get("index_volatility_shock"):
                return False, "INDEX_VOL_SHOCK"
            if ctx.get("global_market_closure"):
                return False, "GLOBAL_MARKET_CLOSED"
        
        # 🆕 ADDING FUTURES BLOCK
        if ctx.get("segment") == "FUTURES":
            # Futures specific checks
            if ctx.get("rollover_risk"):
                return False, "ROLLOVER_RISK"
            if ctx.get("contango_backwardation", "normal") == "extreme":
                return False, "TERM_STRUCTURE_RISK"
            if ctx.get("margin_requirement_change"):
                return False, "MARGIN_CHANGE_RISK"

        # Common checks for all segments
        if ctx.get("confidence", 0) < 55:
            return False, "LOW_CONFIDENCE"

        if ctx.get("drawdown_state") == "DANGER":
            return False, "CAPITAL_PROTECTION"

        if ctx.get("event_risk") in ["RBI", "BUDGET", "GLOBAL_EVENT"]:
            return False, "EVENT_RISK"

        if ctx.get("instrument_type") == "OPTIONS":
            if ctx.get("days_to_expiry") is not None and ctx.get("days_to_expiry") <= 1:
                return False, "EXPIRY_DAY_RISK"

        return True, "TRADE_ALLOWED"
    
    def allow(self, brain_out: dict) -> bool:
        if brain_out.get("danger_zone"):
            return False
        if brain_out.get("silent_mode"):
            return False
        return True