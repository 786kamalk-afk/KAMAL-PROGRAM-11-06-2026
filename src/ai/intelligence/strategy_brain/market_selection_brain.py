# strategy_brain/market_selection_brain.py

class MarketSelectionBrain:
    """
    🧠 MARKET SELECTION BRAIN - SIMPLE VERSION
    Direct decision: kounsa segment trade karein abhi
    """
    
    def select_market(self, preferred_segment):
        """
        Simple market selection
        """
        if preferred_segment == "COMMODITY":
            return self.select_best_commodity()
        
        if preferred_segment == "INDEX":
            return self.select_best_index()
        
        if preferred_segment == "EQUITY":
            return self.select_best_equity()
        
        return None
    
    def select_best_commodity(self):
        """
        Simple commodity selection
        """
        current_hour = datetime.now().hour
        
        # Evening time (6 PM - 11 PM) = CRUDE OIL
        if 18 <= current_hour <= 23:
            return {
                "segment": "COMMODITY",
                "instrument": "CRUDEOIL",
                "reason": "US session active - Crude Oil momentum",
                "confidence": 0.7
            }
        
        # Morning time (9 AM - 3 PM) = GOLD
        elif 9 <= current_hour <= 15:
            return {
                "segment": "COMMODITY",
                "instrument": "GOLD",
                "reason": "Asian session - Gold liquidity",
                "confidence": 0.6
            }
        
        # Default
        return {
            "segment": "COMMODITY",
            "instrument": "SILVER",
            "reason": "Alternative commodity",
            "confidence": 0.5
        }
    
    def select_best_index(self):
        """
        Simple index selection
        """
        current_hour = datetime.now().hour
        current_minute = datetime.now().minute
        time_str = f"{current_hour:02d}:{current_minute:02d}"
        
        # Market hours check
        if 9 <= current_hour <= 15:
            if current_hour == 9 and current_minute < 15:
                return None  # Pre-market
            
            # Opening hours = BANKNIFTY (more volatility)
            if (current_hour == 9 and current_minute >= 15) or current_hour == 10:
                return {
                    "segment": "INDEX",
                    "instrument": "BANKNIFTY",
                    "reason": "Opening volatility - BankNifty better",
                    "confidence": 0.75
                }
            
            # Mid-day = NIFTY (more stable)
            else:
                return {
                    "segment": "INDEX",
                    "instrument": "NIFTY",
                    "reason": "Mid-day stability - Nifty preferred",
                    "confidence": 0.7
                }
        
        # Outside market hours
        return None
    
    def select_best_equity(self):
        """
        Simple equity selection
        """
        current_hour = datetime.now().hour
        
        # Check if equity market is open
        if 9 <= current_hour <= 15:
            # Simple: Return top liquid stock
            return {
                "segment": "EQUITY",
                "instrument": "RELIANCE",
                "reason": "High liquidity stock",
                "confidence": 0.65
            }
        
        return None


# Quick test
if __name__ == "__main__":
    brain = MarketSelectionBrain()
    
    print("🧠 MARKET SELECTION BRAIN - SIMPLE TEST")
    print("=" * 40)
    
    # Test different segments
    for segment in ["COMMODITY", "INDEX", "EQUITY", "UNKNOWN"]:
        result = brain.select_market(segment)
        print(f"\nPreferred: {segment}")
        print(f"Selected: {result}")