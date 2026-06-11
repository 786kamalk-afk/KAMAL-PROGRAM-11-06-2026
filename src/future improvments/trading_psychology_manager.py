# trading_psychology_manager.py
class TradingPsychologyManager:
    """
    Trader ke emotions detect karke mistakes prevent karo
    """
    
    def __init__(self):
        self.emotion_states = {
            "greed": 0.0,
            "fear": 0.0,
            "hope": 0.0,
            "regret": 0.0,
            "overconfidence": 0.0
        }
    
    def detect_emotions(self):
        """Trader ke emotions detect karo"""
        
        # Trading patterns se emotions detect karo
        patterns = self.analyze_trading_patterns()
        
        # Voice tone analysis (agar voice interface hai)
        voice_emotion = self.analyze_voice_tone()
        
        # Trade timing analysis
        timing_analysis = self.analyze_trade_timing()
        
        current_emotions = self.calculate_emotions(
            patterns, voice_emotion, timing_analysis
        )
        
        # Update emotion states
        self.update_emotion_states(current_emotions)
        
        return current_emotions
    
    def prevent_mistakes(self):
        """Emotion-based mistakes prevent karo"""
        
        emotions = self.detect_emotions()
        
        if emotions["greed"] > 0.8:
            self.block_new_trades("Greed level too high")
            self.suggest_break("Take a 30-minute break")
            
        elif emotions["fear"] > 0.8:
            self.reduce_position_size("Fear level high")
            self.suggest_hedging("Consider hedging positions")
            
        elif emotions["overconfidence"] > 0.7:
            self.limit_leverage("Overconfidence detected")
            self.suggest_review("Review recent trades")
        
        # Daily psychology report
        report = self.generate_psychology_report()
        return report