class InstrumentRouter:
    def route(self, intel: dict) -> str:
        symbol = intel.get("symbol", "")

        if symbol in ("NIFTY", "BANKNIFTY", "FINNIFTY"):
            return "INDEX_FNO"

        if symbol.endswith(("EQ", "STOCK")):
            return "EQUITY_FNO"

        if symbol in ("GOLD", "SILVER", "CRUDE"):
            return "COMMODITY_FNO"

        return "UNKNOWN"
