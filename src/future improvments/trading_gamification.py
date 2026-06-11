# trading_gamification.py
class TradingGamification:
    """
    Trading ko game banaye - Points, Levels, Rewards
    """
    
    def __init__(self):
        self.player_stats = {
            "level": 1,
            "xp": 0,
            "achievements": [],
            "rank": "Beginner",
            "daily_challenges": []
        }
    
    def update_stats(self, trade_result: Dict):
        """Trade result ke basis pe stats update karo"""
        
        # XP calculation
        xp_gained = self.calculate_xp(trade_result)
        self.player_stats["xp"] += xp_gained
        
        # Level up check
        if self.player_stats["xp"] >= self.xp_for_next_level():
            self.level_up()
        
        # Achievements check
        new_achievements = self.check_achievements(trade_result)
        self.player_stats["achievements"].extend(new_achievements)
        
        # Daily challenges update
        self.update_daily_challenges(trade_result)
        
        return {
            "xp_gained": xp_gained,
            "new_level": self.player_stats["level"],
            "achievements_unlocked": new_achievements,
            "next_milestone": self.get_next_milestone()
        }
    
    def create_daily_challenges(self):
        """Daily trading challenges create karo"""
        
        challenges = [
            {
                "id": "perfect_entry",
                "description": "Enter a trade within 0.1% of optimal price",
                "reward": 50,
                "progress": 0,
                "target": 1
            },
            {
                "id": "risk_reward_3",
                "description": "Complete 3 trades with 1:3 risk-reward",
                "reward": 100,
                "progress": 0,
                "target": 3
            },
            {
                "id": "weekly_profit",
                "description": "Achieve 2% weekly profit",
                "reward": 200,
                "progress": 0,
                "target": 2.0
            }
        ]
        
        self.player_stats["daily_challenges"] = challenges
        return challenges