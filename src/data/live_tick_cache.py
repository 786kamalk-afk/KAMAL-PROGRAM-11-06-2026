class LiveTickCache:

    def __init__(self):
        self.ticks = {}

    def update(self, symbol, data):
        self.ticks[symbol] = data

    def get(self, symbol):
        return self.ticks.get(symbol)