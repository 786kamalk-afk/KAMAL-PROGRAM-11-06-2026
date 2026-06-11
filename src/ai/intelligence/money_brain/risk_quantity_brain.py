"""
RISK QUANTITY BRAIN
📍 KITNA LOT / QUANTITY
RULE: MAX LOSS PER TRADE ≤ 2%
"""
class RiskQuantityBrain:
    def __init__(self, total_capital=1000000):
        self.total_capital = total_capital
        self.max_risk_per_trade = 0.02  # 2%
    
    def calculate_lots(self, stop_loss_points, point_value, market):
        max_loss_amount = self.total_capital * self.max_risk_per_trade
        
        # Calculate lots based on stop loss
        loss_per_lot = stop_loss_points * point_value
        if loss_per_lot <= 0:
            return {"lots": 0, "risk_used_pct": 0}
        
        max_lots = int(max_loss_amount / loss_per_lot)
        
        # Conservative sizing
        actual_lots = min(max_lots, 3)  # Never more than 3 lots
        
        risk_used = (actual_lots * loss_per_lot) / self.total_capital * 100
        
        return {
            "lots": actual_lots,
            "risk_used_pct": round(risk_used, 2),
            "max_loss_amount": actual_lots * loss_per_lot,
            "max_allowed_loss": max_loss_amount
        }