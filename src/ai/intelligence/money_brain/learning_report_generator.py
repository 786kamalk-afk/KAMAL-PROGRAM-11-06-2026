"""
Learning Report Generator - Stub for backward compatibility
"""
class LearningReportGenerator:
    def generate(self, trades):
        win_rate = sum(1 for t in trades if t.get("pnl", 0) > 0) / len(trades) if trades else 0.5
        return {
            "win_rate": win_rate,
            "key_lesson": "Continue with current strategy",
            "trades": len(trades),
            "improvement_suggestions": []
        }