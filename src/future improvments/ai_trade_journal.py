# ai_trade_journal.py
class AITradeJournal:
    """
    Automatic trade journal jo AI se insights de
    """
    
    def analyze_trade(self, trade_data: Dict):
        """Trade ka AI analysis karo"""
        
        analysis = {
            "what_went_right": self.analyze_success_factors(trade_data),
            "what_went_wrong": self.analyze_mistakes(trade_data),
            "could_have_done_better": self.suggest_improvements(trade_data),
            "pattern_recognition": self.find_patterns(trade_data),
            "psychology_analysis": self.analyze_psychology(trade_data)
        }
        
        # Groq/ChatGPT se deep analysis
        ai_insights = self.get_ai_insights(analysis)
        
        return {
            "trade_analysis": analysis,
            "ai_insights": ai_insights,
            "learning_points": self.extract_learnings(trade_data),
            "next_time_action": self.suggest_next_actions(trade_data)
        }
    
    def generate_daily_report(self):
        """Daily automatic report generate karo"""
        report = {
            "date": datetime.now().date(),
            "trades_today": self.get_today_trades(),
            "pnl_summary": self.calculate_pnl(),
            "win_rate_today": self.calculate_win_rate(),
            "best_trade": self.find_best_trade(),
            "worst_trade": self.find_worst_trade(),
            "mistakes_made": self.identify_mistakes(),
            "tomorrow_plan": self.generate_tomorrow_plan()
        }
        
        # Email/SMS/WhatsApp bhejo
        self.send_report(report)
        
        return report