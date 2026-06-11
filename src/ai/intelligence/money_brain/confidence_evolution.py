class ConfidenceEvolutionEngine:
    """
    Adaptive confidence controller
    Learns from real performance.
    """

    def __init__(self):
        self.recent_results = []
        self.max_memory = 20

    def update(self, trade_result: float):
        """
        trade_result = pnl
        """
        win = 1 if trade_result > 0 else 0
        self.recent_results.append(win)

        if len(self.recent_results) > self.max_memory:
            self.recent_results.pop(0)

    def confidence_multiplier(self):
        if not self.recent_results:
            return 1.0

        winrate = sum(self.recent_results) / len(self.recent_results)

        # adaptive behaviour
        if winrate > 0.65:
            return 1.2   # aggression allowed
        elif winrate < 0.40:
            return 0.75  # defensive mode
        else:
            return 1.0