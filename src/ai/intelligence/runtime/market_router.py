from datetime import datetime
import random


class MarketRouter:

    def __init__(self, live_adapter=None, logged_in=False):
        self.live_adapter = live_adapter
        self.logged_in = logged_in

    def get_active_market(self):
        now = datetime.now()
        hour = now.hour
        minute = now.minute

        # NSE
        if (hour > 9 or (hour == 9 and minute >= 15)) and \
           (hour < 15 or (hour == 15 and minute <= 30)):
            return "NSE"

        # MCX
        if 9 <= hour <= 23:
            return "MCX"

        return "CLOSED"

    def get_snapshot(self):

        if self.live_adapter and self.logged_in:
            try:
                market = self.get_active_market()

                if market == "NSE" and hasattr(self.live_adapter, "get_market_snapshot_nse"):
                    return self.live_adapter.get_market_snapshot_nse("NIFTY")

                if market == "MCX" and hasattr(self.live_adapter, "get_market_snapshot_mcx"):
                    return self.live_adapter.get_market_snapshot_mcx("GOLD")

            except Exception as e:
                print(f"⚠️ Live fetch failed: {e}")

        # fallback mock
        return self._mock_snapshot()

    def _mock_snapshot(self):
        spot = random.uniform(18000, 18500)
        return {
            "symbol": "MOCK",
            "spot": spot,
            "open": spot - 40,
            "high": spot + 60,
            "low": spot - 50,
            "close": spot,
            "volume": random.randint(100000, 500000),
            "data_source": "MOCK",
            "segment": "UNKNOWN"
        }
