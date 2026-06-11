import json
import os
from datetime import datetime


class MarketMemory:

    def __init__(self, memory_file="src/data/market_memory.json"):

        self.memory_file = memory_file
        self.memory = []

        self._load()

    def _load(self):

        if os.path.exists(self.memory_file):

            try:

                with open(self.memory_file, "r") as f:
                    self.memory = json.load(f)

            except Exception:
                self.memory = []

        else:

            self.memory = []

    def save(self):

        os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)

        with open(self.memory_file, "w") as f:
            json.dump(self.memory, f, indent=2)

    def record_market_snapshot(self, context):

        snapshot = {
            "timestamp": datetime.utcnow().isoformat(),
            "symbol": context.get("symbol"),
            "price": context.get("price"),
            "regime": context.get("regime"),
            "volatility": context.get("volatility"),
            "volume": context.get("volume")
        }

        self.memory.append(snapshot)

        if len(self.memory) > 5000:
            self.memory = self.memory[-5000:]

        self.save()

    def get_recent_memory(self, symbol=None, limit=100):

        if symbol:

            filtered = [m for m in self.memory if m["symbol"] == symbol]

            return filtered[-limit:]

        return self.memory[-limit:]