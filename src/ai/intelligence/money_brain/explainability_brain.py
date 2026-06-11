"""
EXPLAINABILITY BRAIN
📍 TRADER KO HUMAN LANGUAGE ME SAMJHANA
"""
class ExplainabilityBrain:
    def __init__(self):
        self.templates = {
            "BUY": "SUPPORT PE BUY HAI. {level} TUTA TO TRADE FAIL. EDGE {edge}% HAI.",
            "SELL": "RESISTANCE PE SELL HAI. {level} TOOT GAYA TO TRADE FAIL. EDGE {edge}% HAI.",
            "NO_TRADE": "AABHI KOI SETUP NAHI HAI. WAIT KARO. EDGE {edge}% HAI JO {threshold}% SE KAM HAI.",
            "IRON_CONDOR": "RANGE BOUND MARKET HAI. IRON CONDOR {strikes} PE LAGA HAI. EDGE {edge}% HAI."
        }
    
    def explain_trade(self, decision, context):
        if decision["decision"] == "NO_TRADE":
            return self.templates["NO_TRADE"].format(
                edge=int(context.get("edge", 0)*100),
                threshold=55
            )
        
        market = context.get("market", "NIFTY")
        edge = int(context.get("edge", 0.5)*100)
        strike = context.get("strike", "ATM")
        
        if context.get("strategy") == "IRON_CONDOR":
            return self.templates["IRON_CONDOR"].format(
                strikes=strike,
                edge=edge
            )
        elif context.get("direction") == "BUY":
            return self.templates["BUY"].format(
                level=context.get("sl_level", "SUPPORT"),
                edge=edge
            )
        else:
            return self.templates["SELL"].format(
                level=context.get("sl_level", "RESISTANCE"),
                edge=edge
            )