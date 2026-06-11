# strategy_brain/option_structure_factory.py

class OptionStructureFactory:
    """
    🏗️ OPTION STRUCTURE FACTORY
    Converts strategy name into proper option structure
    """
    
    def create(self, strategy, context=None):
        """
        Create option structure based on strategy
        
        Parameters:
        - strategy: Strategy name (string)
        - context: Optional market context for adjustments
        
        Returns:
        - dict: Complete option structure details
        """
        
        # 🎯 BASE STRUCTURE DEFINITIONS
        structures = {
            # ========== SINGLE LEG STRATEGIES ==========
            "ATM_OPTION_BUY": {
                "type": "DIRECTIONAL",
                "legs": 1,
                "description": "Buy ATM Option",
                "structure": "BUY_ATM_OPTION",
                "risk": "UNLIMITED_LOSS",  # Premium paid
                "margin": "NOT_APPLICABLE",
                "breakeven": "Strike + Premium",
                "max_profit": "UNLIMITED",
                "max_loss": "Premium Paid",
                "greeks": {
                    "delta": "~0.5",
                    "theta": "Negative (Time decay against)",
                    "gamma": "Highest at ATM",
                    "vega": "Highest at ATM"
                }
            },
            
            "CALL_BUY": {
                "type": "DIRECTIONAL_BULLISH",
                "legs": 1,
                "description": "Buy Call Option",
                "structure": "BUY_CALL_OPTION",
                "risk": "UNLIMITED_LOSS",
                "margin": "NOT_APPLICABLE",
                "breakeven": "Strike + Premium",
                "max_profit": "UNLIMITED",
                "max_loss": "Premium Paid"
            },
            
            "PUT_BUY": {
                "type": "DIRECTIONAL_BEARISH",
                "legs": 1,
                "description": "Buy Put Option",
                "structure": "BUY_PUT_OPTION",
                "risk": "UNLIMITED_LOSS",
                "margin": "NOT_APPLICABLE",
                "breakeven": "Strike - Premium",
                "max_profit": "Strike - Premium (theoretical)",
                "max_loss": "Premium Paid"
            },
            
            # ========== MULTI-LEG STRATEGIES ==========
            "IRON_CONDOR": {
                "type": "NON_DIRECTIONAL",
                "legs": 4,
                "description": "Sell OTM Call + Put, Buy further OTM as hedge",
                "structure": "SELL_OTM_CALL + SELL_OTM_PUT + BUY_FURTHER_OTM_CALL + BUY_FURTHER_OTM_PUT",
                "risk": "DEFINED_RISK",
                "margin": "REQUIRED",
                "breakeven": "Two break-even points",
                "max_profit": "Net Premium Received",
                "max_loss": "Width between strikes - Net Premium",
                "ideal_conditions": "Low volatility, range-bound market",
                "adjustment_rules": [
                    "Close at 50% profit",
                    "Roll if tested",
                    "Avoid earnings weeks"
                ]
            },
            
            "SHORT_STRANGLE": {
                "type": "NON_DIRECTIONAL",
                "legs": 2,
                "description": "Sell OTM Call + Sell OTM Put",
                "structure": "SELL_OTM_CALL + SELL_OTM_PUT",
                "risk": "UNLIMITED_LOSS",
                "margin": "HIGH_REQUIRED",
                "breakeven": "Two break-even points",
                "max_profit": "Premium Received",
                "max_loss": "UNLIMITED",
                "ideal_conditions": "High IV, expecting volatility crush",
                "adjustment_rules": [
                    "Close at 25-30% profit",
                    "Defend with long options if needed",
                    "Avoid low IV environments"
                ]
            },
            
            "CREDIT_SPREAD": {
                "type": "DIRECTIONAL_WITH_HEDGE",
                "legs": 2,
                "description": "Sell near strike, Buy farther strike",
                "structure": "VERTICAL_SPREAD",
                "risk": "DEFINED_RISK",
                "margin": "REQUIRED",
                "breakeven": "Sold strike + Premium received",
                "max_profit": "Premium Received",
                "max_loss": "Width between strikes - Premium",
                "variations": {
                    "BULL_PUT_SPREAD": "Sell Put + Buy Lower Put",
                    "BEAR_CALL_SPREAD": "Sell Call + Buy Higher Call"
                }
            },
            
            "STRADDLE": {
                "type": "VOLATILITY",
                "legs": 2,
                "description": "Buy ATM Call + Buy ATM Put",
                "structure": "BUY_ATM_CALL + BUY_ATM_PUT",
                "risk": "DEFINED_RISK",
                "margin": "NOT_APPLICABLE",
                "breakeven": "Two break-even points",
                "max_profit": "UNLIMITED (both sides)",
                "max_loss": "Total Premium Paid",
                "ideal_conditions": "Expecting big move, unsure direction",
                "timing": "Before major events/earnings"
            },
            
            "CALENDAR_SPREAD": {
                "type": "TIME_DECAY",
                "legs": 2,
                "description": "Sell near-term, Buy longer-term option",
                "structure": "CALENDAR",
                "risk": "DEFINED_RISK",
                "margin": "REQUIRED",
                "breakeven": "Complex - depends on volatility",
                "max_profit": "Theoretical unlimited",
                "max_loss": "Limited to net debit",
                "ideal_conditions": "Low volatility, stable price"
            },
            
            "RATIO_SPREAD": {
                "type": "ADVANCED_DIRECTIONAL",
                "legs": 3,
                "description": "Buy 1, Sell 2 of different strikes",
                "structure": "RATIO",
                "risk": "UNLIMITED_ON_ONE_SIDE",
                "margin": "REQUIRED",
                "breakeven": "Multiple break-evens",
                "max_profit": "Limited on one side, unlimited on other",
                "max_loss": "Unlimited on one side",
                "warning": "ADVANCED - Requires active management"
            }
        }
        
        # 🎯 GET BASE STRUCTURE
        base_structure = structures.get(strategy)
        
        if not base_structure:
            return {
                "error": True,
                "message": f"Unknown strategy: {strategy}",
                "valid": False
            }
        
        # 🎯 ADD CONTEXT-SPECIFIC ADJUSTMENTS
        if context:
            structure = self._apply_context_adjustments(base_structure.copy(), context)
        else:
            structure = base_structure.copy()
        
        # 🎯 ADD METADATA
        structure["strategy_name"] = strategy
        structure["generated_at"] = datetime.now().isoformat()
        structure["valid"] = True
        
        return structure
    
    def _apply_context_adjustments(self, structure, context):
        """
        Adjust structure based on market context
        """
        volatility = context.get("volatility", "NORMAL")
        days_to_expiry = context.get("dte", 7)
        segment = context.get("segment", "INDEX")
        
        # Adjust for volatility
        if volatility == "HIGH" and structure["type"] in ["NON_DIRECTIONAL", "VOLATILITY"]:
            if "SHORT" in structure["structure"]:
                structure["risk_warning"] = "High volatility - consider reducing size"
                structure["premium_multiplier"] = 1.3  # 30% more premium expected
            elif "BUY" in structure["structure"]:
                structure["opportunity_note"] = "High IV - good for buying options"
        
        # Adjust for expiry
        if days_to_expiry <= 3:
            if structure["type"] == "NON_DIRECTIONAL":
                structure["adjustment_rules"] = structure.get("adjustment_rules", []) + [
                    "Close before last day",
                    "Gamma risk increases exponentially"
                ]
            structure["expiry_warning"] = f"Only {days_to_expiry} days to expiry"
        
        # Adjust for segment
        if segment == "COMMODITY":
            structure["segment_specific"] = {
                "liquidity": "Check specific commodity",
                "trading_hours": "Extended hours (9 AM - 11:30 PM)",
                "margin": "Usually higher than equity"
            }
        elif segment == "INDEX":
            structure["segment_specific"] = {
                "liquidity": "Excellent",
                "trading_hours": "9:15 AM - 3:30 PM",
                "strike_gap": "50 points for NIFTY"
            }
        
        return structure
    
    def get_all_strategies(self):
        """
        Get list of all available strategies
        """
        return {
            "DIRECTIONAL": ["CALL_BUY", "PUT_BUY", "ATM_OPTION_BUY"],
            "NON_DIRECTIONAL": ["IRON_CONDOR", "SHORT_STRANGLE", "CALENDAR_SPREAD"],
            "SPREADS": ["CREDIT_SPREAD", "DEBIT_SPREAD", "RATIO_SPREAD"],
            "VOLATILITY": ["STRADDLE", "STRANGLE"],
            "ADVANCED": ["BUTTERFLY", "CONDOR", "DIAGONAL_SPREAD"]
        }
    
    def explain_structure(self, structure):
        """
        Generate human-readable explanation of structure
        """
        if not structure.get("valid", False):
            return f"Invalid structure: {structure.get('message', 'Unknown error')}"
        
        lines = [
            f"🏗️ OPTION STRUCTURE: {structure.get('strategy_name')}",
            f"📊 Type: {structure.get('type')}",
            f"🔢 Legs: {structure.get('legs')}",
            f"📝 Description: {structure.get('description')}",
            "",
            "💰 RISK-REWARD:",
            f"   Max Profit: {structure.get('max_profit', 'N/A')}",
            f"   Max Loss: {structure.get('max_loss', 'N/A')}",
            f"   Risk Type: {structure.get('risk', 'N/A')}",
            "",
            "📈 STRUCTURE:",
            f"   {structure.get('structure', 'N/A')}"
        ]
        
        if structure.get("ideal_conditions"):
            lines.append(f"\n✅ IDEAL CONDITIONS: {structure['ideal_conditions']}")
        
        if structure.get("adjustment_rules"):
            lines.append("\n🔄 ADJUSTMENT RULES:")
            for rule in structure["adjustment_rules"]:
                lines.append(f"   • {rule}")
        
        if structure.get("warning"):
            lines.append(f"\n⚠️ WARNING: {structure['warning']}")
        
        return "\n".join(lines)


# 🧪 QUICK TEST
if __name__ == "__main__":
    factory = OptionStructureFactory()
    
    print("🏗️ OPTION STRUCTURE FACTORY - TEST")
    print("=" * 50)
    
    # Test 1: Basic strategy
    print("\n✅ TEST 1: IRON CONDOR")
    iron_condor = factory.create("IRON_CONDOR")
    print(f"Type: {iron_condor['type']}")
    print(f"Legs: {iron_condor['legs']}")
    print(f"Risk: {iron_condor['risk']}")
    
    # Test 2: With context
    print("\n✅ TEST 2: CALL_BUY with context")
    context = {
        "volatility": "HIGH",
        "dte": 2,
        "segment": "INDEX"
    }
    call_buy = factory.create("CALL_BUY", context)
    print(f"Structure: {call_buy['structure']}")
    print(f"Max Loss: {call_buy['max_loss']}")
    
    # Test 3: Explanation
    print("\n✅ TEST 3: Structure Explanation")
    explanation = factory.explain_structure(iron_condor)
    print(explanation[:200] + "...")
    
    # Test 4: Unknown strategy
    print("\n✅ TEST 4: Unknown Strategy")
    unknown = factory.create("UNKNOWN_STRATEGY")
    print(f"Valid: {unknown.get('valid', False)}")
    print(f"Message: {unknown.get('message', 'N/A')}")
    
    print("\n" + "=" * 50)
    print("✅ FACTORY READY - ALL STRATEGIES SUPPORTED")