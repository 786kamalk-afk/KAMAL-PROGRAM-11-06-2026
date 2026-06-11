# strategy_brain/position_sizing_engine.py

class PositionSizingEngine:
    """
    🎯 STEP-5 COMPLETE & LOCKED
    (Yeh wahi jagah hai jahan system professional trader jaisa behave karta hai)
    """
    
    def __init__(self):
        # Segment-specific base risk percentages
        self.segment_risk = {
            "INDEX": {
                "base_risk_pct": 0.015,      # 1.5%
                "max_lots": 5,
                "lot_multiplier": 1.0
            },
            "COMMODITY": {
                "base_risk_pct": 0.01,       # 1.0% (overnight/global risk)
                "max_lots": 3,
                "lot_multiplier": 0.8
            },
            "EQUITY": {
                "base_risk_pct": 0.02,       # 2.0%
                "max_lots": 8,
                "lot_multiplier": 1.2
            }
        }
        
        # Risk mode multipliers
        self.risk_modes = {
            "CONSERVATIVE": 0.5,
            "MODERATE": 0.8,
            "NORMAL": 1.0,
            "AGGRESSIVE": 1.3,
            "HIGHLY_AGGRESSIVE": 1.6
        }
        
        # Confidence level adjustments
        self.confidence_multipliers = {
            "VERY_HIGH": 1.4,   # 80-100%
            "HIGH": 1.2,        # 70-79%
            "MEDIUM": 1.0,      # 60-69%
            "LOW": 0.7,         # 50-59%
            "VERY_LOW": 0.4     # <50%
        }
        
        # Hard safety caps (LOCKED 🔒)
        self.hard_caps = {
            "MAX_RISK_PER_TRADE_PCT": 0.025,  # 2.5% - NEVER CROSS
            "MAX_SEGMENT_EXPOSURE": {
                "INDEX": 10,      # Max 10 lots across all INDEX positions
                "COMMODITY": 5,   # Max 5 lots across all COMMODITY
                "EQUITY": 15      # Max 15 lots across all EQUITY
            },
            "MIN_LOSS_PER_LOT_RATIO": 0.002,  # Loss per lot must be > 0.2% of capital
            "MAX_LOSS_PER_LOT_RATIO": 0.010   # Loss per lot must be < 1.0% of capital
        }
    
    def calculate_advanced(self, context, entry_plan, confidence):
        """
        🧩 MASTER-GRADE POSITION SIZING (COMPLETE & LOCKED)
        """
        capital = context.get("capital", 100000)
        segment = context.get("segment", "INDEX")  # INDEX / COMMODITY / EQUITY
        risk_mode = context.get("risk_mode", "NORMAL")
        lot_size = context.get("lot_size", 1)
        trader_experience = context.get("trader_experience", "INTERMEDIATE")
        
        # 🧠 AI INTERNAL THOUGHT:
        # "Setup sahi hai, confidence itna hai, 
        # par capital bachana pehla kaam hai.
        # Isliye itne hi lot lenge."
        
        # ---------- 🎯 1. BASE RISK CALCULATION ----------
        segment_config = self.segment_risk.get(segment, self.segment_risk["INDEX"])
        base_risk_pct = segment_config["base_risk_pct"]
        risk_multiplier = self.risk_modes.get(risk_mode, 1.0)
        adjusted_risk_pct = base_risk_pct * risk_multiplier
        
        # ---------- 🎯 2. CONFIDENCE ADJUSTMENT ----------
        confidence_level = self._get_confidence_level(confidence)
        confidence_multiplier = self.confidence_multipliers.get(confidence_level, 1.0)
        adjusted_risk_pct *= confidence_multiplier
        
        # ---------- 🎯 3. MARKET CONDITION ADJUSTMENTS ----------
        
        # Expiry day safety
        if context.get("expiry_day", False):
            adjusted_risk_pct *= 0.6
        
        # Major event safety
        if context.get("major_event", False):
            adjusted_risk_pct *= 0.5
        
        # High volatility reduction
        volatility = context.get("volatility", "NORMAL")
        if volatility == "HIGH":
            adjusted_risk_pct *= 0.7
        elif volatility == "VERY_HIGH":
            adjusted_risk_pct *= 0.5
        
        # Time of day adjustment
        time_of_day = context.get("time_of_day", "REGULAR")
        if time_of_day == "OPENING":
            adjusted_risk_pct *= 0.8
        elif time_of_day == "CLOSING":
            adjusted_risk_pct *= 0.7
        
        # ---------- 🎯 4. EXPERIENCE ADJUSTMENT ----------
        experience_multiplier = {
            "BEGINNER": 0.5,
            "INTERMEDIATE": 0.8,
            "ADVANCED": 1.0,
            "EXPERT": 1.2
        }.get(trader_experience, 0.8)
        adjusted_risk_pct *= experience_multiplier
        
        # ---------- 🎯 5. HARD RISK LIMIT (NEVER CROSS) ----------
        adjusted_risk_pct = min(adjusted_risk_pct, self.hard_caps["MAX_RISK_PER_TRADE_PCT"])
        
        # Calculate absolute risk amount
        max_risk_amount = capital * adjusted_risk_pct
        
        # ---------- 🎯 6. PER LOT RISK CALCULATION ----------
        entry = entry_plan.get("entry")
        stop = entry_plan.get("stop_loss")
        
        # 🧠 REAL-LIFE EXAMPLE LOGIC:
        # Capital: ₹1,00,000 | Segment: INDEX | Strike: 22500 CE
        # Entry: 110 | SL: 72 | Lot size: 50
        # Loss per lot = (110 - 72) × 50 = ₹1900
        
        if isinstance(entry, (int, float)) and isinstance(stop, (int, float)):
            loss_per_point = abs(entry - stop)
            loss_per_lot = loss_per_point * lot_size
            
            # Check if loss per lot is reasonable
            loss_ratio = loss_per_lot / capital
            
            # ❌ GUARD: Loss per lot too small (slippage risk)
            if loss_ratio < self.hard_caps["MIN_LOSS_PER_LOT_RATIO"]:
                return {
                    "lots": 0,
                    "reason": "LOSS_PER_LOT_TOO_SMALL",
                    "details": f"Loss per lot ({loss_per_lot}) < 0.2% of capital",
                    "risk_pct": 0.0,
                    "engine": "POSITION_SIZING_ENGINE_V1_MASTER"
                }
            
            # ❌ GUARD: Loss per lot too large (excessive risk)
            if loss_ratio > self.hard_caps["MAX_LOSS_PER_LOT_RATIO"]:
                return {
                    "lots": 0,
                    "reason": "LOSS_PER_LOT_TOO_LARGE",
                    "details": f"Loss per lot ({loss_per_lot}) > 1.0% of capital",
                    "risk_pct": 0.0,
                    "engine": "POSITION_SIZING_ENGINE_V1_MASTER"
                }
        else:
            return {
                "lots": 0,
                "reason": "INVALID_ENTRY_OR_STOP",
                "details": "Entry or stop loss not properly defined",
                "risk_pct": 0.0,
                "engine": "POSITION_SIZING_ENGINE_V1_MASTER"
            }
        
        # ---------- 🎯 7. LOT CALCULATION ----------
        if loss_per_lot > 0:
            raw_lots = max_risk_amount / loss_per_lot
            lots = int(raw_lots)
        else:
            return {
                "lots": 0,
                "reason": "LOSS_PER_LOT_ZERO_OR_NEGATIVE",
                "details": "Cannot calculate lots with zero/negative loss",
                "risk_pct": 0.0,
                "engine": "POSITION_SIZING_ENGINE_V1_MASTER"
            }
        
        # ---------- 🎯 8. HARD SAFETY CAPS ----------
        max_lots_cap = {
            "INDEX": 5,
            "COMMODITY": 3,
            "EQUITY": 8
        }.get(segment, 2)
        
        lots = min(lots, max_lots_cap)
        
        # ---------- 🎯 9. PORTFOLIO EXPOSURE CHECK ----------
        current_exposure = context.get("current_exposure", {})
        segment_exposure = current_exposure.get(segment, 0)
        max_segment_exposure = self.hard_caps["MAX_SEGMENT_EXPOSURE"].get(segment, 5)
        
        if segment_exposure + lots > max_segment_exposure:
            available_lots = max(0, max_segment_exposure - segment_exposure)
            lots = min(lots, available_lots)
        
        # ---------- 🎯 10. ZERO / NO-TRADE GUARD ----------
        if lots <= 0:
            return {
                "lots": 0,
                "reason": "RISK_TOO_HIGH_OR_EDGE_LOW",
                "details": "Calculated lots <= 0 after all adjustments",
                "risk_pct": 0.0,
                "capital_used": 0,
                "loss_per_lot": round(loss_per_lot, 2),
                "engine": "POSITION_SIZING_ENGINE_V1_MASTER",
                "ai_message": "Risk thoda zyada hai bhai, lot kam ya trade skip"
            }
        
        # ---------- 🎯 11. FINAL OUTPUT ----------
        capital_used = lots * entry * lot_size if isinstance(entry, (int, float)) else 0
        
        result = {
            "lots": lots,
            "capital_used": round(capital_used, 2),
            "risk_pct": round(adjusted_risk_pct * 100, 2),
            "loss_per_lot": round(loss_per_lot, 2),
            "engine": "POSITION_SIZING_ENGINE_V1_MASTER",
            "details": {
                "max_risk_amount": round(max_risk_amount, 2),
                "raw_lots_calculated": raw_lots,
                "segment_cap_applied": max_lots_cap,
                "confidence_level": confidence_level,
                "adjustments_applied": {
                    "expiry_day": context.get("expiry_day", False),
                    "major_event": context.get("major_event", False),
                    "volatility": volatility,
                    "time_of_day": time_of_day,
                    "experience": trader_experience
                }
            },
            "validation": {
                "max_risk_pct_respected": adjusted_risk_pct <= self.hard_caps["MAX_RISK_PER_TRADE_PCT"],
                "loss_per_lot_reasonable": self.hard_caps["MIN_LOSS_PER_LOT_RATIO"] <= (loss_per_lot/capital) <= self.hard_caps["MAX_LOSS_PER_LOT_RATIO"],
                "segment_exposure_respected": segment_exposure + lots <= self.hard_caps["MAX_SEGMENT_EXPOSURE"].get(segment, 5)
            }
        }
        
        # Add AI reasoning
        result["ai_reasoning"] = self._generate_ai_reasoning(result, context)
        
        return result
    
    def _generate_ai_reasoning(self, sizing_result, context):
        """🧠 AI KYA SOCH RAHA HAI YAHAN?"""
        lots = sizing_result["lots"]
        risk_pct = sizing_result["risk_pct"]
        segment = context.get("segment", "UNKNOWN")
        
        reasoning_lines = [
            "🧠 AI INTERNAL THOUGHT PROCESS:",
            f"Setup: {segment} trade with {context.get('strategy', 'unknown')} strategy",
            f"Confidence: {context.get('confidence', 0):.0%}",
            f"Market condition: {context.get('market_condition', 'NORMAL')}"
        ]
        
        if lots == 0:
            reasoning_lines.append("❌ DECISION: NO TRADE")
            reasoning_lines.append("Reason: Risk-reward not favorable")
            reasoning_lines.append("AI Says: 'Risk thoda zyada hai bhai, lot kam ya trade skip'")
        else:
            reasoning_lines.append(f"✅ DECISION: {lots} LOT(S)")
            reasoning_lines.append(f"Risk allocation: {risk_pct}% of capital")
            reasoning_lines.append(f"Capital protection: PRIMARY OBJECTIVE")
            reasoning_lines.append("AI Says: 'Setup sahi hai, confidence itna hai, par capital bachana pehla kaam hai. Isliye itne hi lot lenge.'")
        
        # Add specific adjustments
        details = sizing_result.get("details", {})
        adjustments = details.get("adjustments_applied", {})
        
        if adjustments.get("expiry_day"):
            reasoning_lines.append("⚠️ Adjustment: Expiry day - size reduced 40%")
        if adjustments.get("major_event"):
            reasoning_lines.append("⚠️ Adjustment: Major event - size reduced 50%")
        if adjustments.get("volatility") == "HIGH":
            reasoning_lines.append("⚠️ Adjustment: High volatility - size reduced 30%")
        
        # Add professional discipline note
        reasoning_lines.append("\n📊 PROFESSIONAL DISCIPLINE:")
        reasoning_lines.append("This is where amateurs lose money and professionals survive")
        reasoning_lines.append("Better to miss a trade than to take excessive risk")
        
        return "\n".join(reasoning_lines)
    
    def get_trader_language_summary(self, sizing_result):
        """📊 REAL-LIFE EXAMPLE (TRADER LANGUAGE)"""
        if sizing_result["lots"] == 0:
            return """
📊 POSITION SIZING RESULT:
❌ TRADE: REJECTED
🎯 Reason: {reason}
💡 AI Advice: {ai_message}
💰 Capital preserved: 100%
🔒 Professional discipline applied
            """.format(
                reason=sizing_result.get("reason", "Risk too high"),
                ai_message=sizing_result.get("ai_message", "Better to skip this trade")
            )
        else:
            return """
📊 POSITION SIZING RESULT:
✅ TRADE: APPROVED
🎯 Lots: {lots}
📈 Risk: {risk_pct}% of capital
💰 Capital deployed: ₹{capital_used:,.0f}
📉 Max loss per lot: ₹{loss_per_lot:,.0f}
🔒 Risk controls: ALL PASSED
💡 Professional discipline applied
            """.format(**sizing_result)
    
    # Legacy method for backward compatibility
    def calculate(self, capital, max_risk_pct, max_loss_per_lot):
        """
        Legacy method - simple calculation
        """
        max_risk = capital * max_risk_pct

        if max_loss_per_lot <= 0:
            return 0

        lots = int(max_risk / max_loss_per_lot)

        return max(1, min(lots, 3))  # hard cap 3 lots