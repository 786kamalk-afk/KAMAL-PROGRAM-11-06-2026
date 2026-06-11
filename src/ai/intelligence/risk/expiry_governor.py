"""
PHASE-5 STEP-6: EXPIRY GOVERNOR
Blocks risky trades near expiry
"""

import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)


class ExpiryGovernor:
    """
    🎯 PHASE-5 STEP-6: Expiry Governor
    
    AI kabhi bhi:
    • Expiry ke din galat structure nahi lega
    • Theta/IV trap me phasne nahi dega
    • Human ko clearly bolega: WHY NO TRADE
    """
    
    # Risky option structures
    HIGH_THETA_RISK_STRUCTURES = {
        "NAKED_BUY", "NAKED_SELL", 
        "LONG_CALL", "LONG_PUT",
        "BUY_STRADDLE", "BUY_STRANGLE"
    }
    
    MODERATE_RISK_STRUCTURES = {
        "CREDIT_SPREAD", "DEBIT_SPREAD",
        "IRON_CONDOR", "BUTTERFLY",
        "CALENDAR_SPREAD"
    }
    
    # IV-sensitive structures
    HIGH_IV_RISK_STRUCTURES = {
        "BUY_STRADDLE", "BUY_STRANGLE",
        "LONG_VEGA"
    }
    
    def __init__(self):
        self.blocked_trades_log = []
        logger.info("🚧 PHASE-5 STEP-6: ExpiryGovernor initialized")
    
    # ----------------------------------------------------------------------
    # 🔥 NEW: evaluate method - called by scan_engine.py
    # ----------------------------------------------------------------------
    
    def evaluate(self, context: Dict) -> Dict[str, Any]:
        """
        Evaluate expiry risk and return decision
        This method is called by scan_engine.py
        
        Args:
            context: Dictionary with keys:
                - days_to_expiry: int
                - structure: str (optional)
                - instrument_type: str (optional)
                - iv_percentile: float (optional)
        
        Returns:
            Dict with 'allowed' and 'decision' keys
        """
        dte = context.get("days_to_expiry", 7)
        structure = context.get("structure", "UNKNOWN")
        instrument_type = context.get("instrument_type", "OPTION")
        iv_percentile = context.get("iv_percentile", 50)
        
        result = self.allow_structure(
            dte=dte,
            structure=structure,
            instrument_type=instrument_type,
            iv_percentile=iv_percentile
        )
        
        # Ensure the result has the expected format for scan_engine
        return {
            "allowed": result.get("allowed", False),
            "decision": "NO_TRADE" if not result.get("allowed", False) else "ALLOW",
            "reason": result.get("human_readable", result.get("details", "Unknown reason")),
            "dte": dte,
            "structure": structure,
            "phase_5_step_6": result.get("phase_5_step_6", "EXPIRY_CHECKED")
        }
    
    def allow_structure(self, 
                       dte: Optional[int] = None,
                       structure: Optional[str] = None,
                       instrument_type: Optional[str] = None,
                       iv_percentile: Optional[float] = None) -> Dict[str, Any]:
        """
        Check if option structure is allowed considering expiry
        
        Args:
            dte: Days to expiry
            structure: Option strategy/structure
            instrument_type: FUTURES, OPTIONS, etc.
            iv_percentile: Implied volatility percentile (0-100)
        
        Returns:
            Dict with allowed status and detailed reason
        """
        
        # Default allowed for non-options
        if instrument_type and "OPTION" not in instrument_type.upper():
            return {
                "allowed": True,
                "reason": "NON_OPTION_INSTRUMENT",
                "instrument_type": instrument_type,
                "details": "Non-option instrument - no expiry restriction",
                "phase_5_step_6": "NON_OPTION_SKIPPED"
            }
        
        # Default values if not provided
        if dte is None:
            dte = 7  # Conservative default
        
        if structure is None:
            structure = "UNKNOWN"
        
        structure_upper = structure.upper()
        
        # 🔴 HARD RULE: ZERO-DTE = NO TRADE
        if dte == 0:
            explanation = "0DTE (Zero Days to Expiry) - Theta decay extreme, gamma risk maximum"
            logger.warning(f"🚫 ExpiryGovernor blocked: {explanation}")
            
            self.blocked_trades_log.append({
                "timestamp": __import__('datetime').datetime.now().isoformat(),
                "dte": dte,
                "structure": structure,
                "reason": "ZERO_DTE_BLOCKED",
                "explanation": explanation
            })
            
            return {
                "allowed": False,
                "reason": "BLOCKED_BY_EXPIRY_RULE",
                "dte": dte,
                "structure": structure,
                "rule": "ZERO_DTE_BLOCK",
                "details": explanation,
                "phase_5_step_6": "ZERO_DTE_BLOCKED",
                "human_readable": explanation
            }
        
        # 🔴 HIGH THETA RISK STRUCTURES NEAR EXPIRY
        is_high_theta_risk = structure_upper in self.HIGH_THETA_RISK_STRUCTURES
        is_moderate_risk = structure_upper in self.MODERATE_RISK_STRUCTURES
        is_high_iv_risk = structure_upper in self.HIGH_IV_RISK_STRUCTURES
        
        # Check various risk conditions
        risk_conditions = []
        
        # Condition 1: High theta risk with low DTE
        if is_high_theta_risk and dte <= 1:
            risk_conditions.append({
                "condition": "HIGH_THETA_LOW_DTE",
                "dte_threshold": 1,
                "risk": "EXTREME",
                "explanation": f"{structure} with {dte} DTE - Theta decay unacceptable"
            })
        
        # Condition 2: High IV risk with elevated IV
        if is_high_iv_risk and iv_percentile and iv_percentile > 70:
            risk_conditions.append({
                "condition": "HIGH_IV_RISK",
                "iv_percentile": iv_percentile,
                "risk": "HIGH",
                "explanation": f"{structure} with IV at {iv_percentile}%ile - IV crush risk"
            })
        
        # Condition 3: Any option with very low DTE
        if dte <= 1 and structure_upper != "SELL_PREMIUM":
            risk_conditions.append({
                "condition": "VERY_LOW_DTE",
                "dte_threshold": 1,
                "risk": "HIGH",
                "explanation": f"Only {dte} day to expiry - Time decay extreme"
            })
        
        # Condition 4: Moderate risk structure with low DTE
        if is_moderate_risk and dte <= 3:
            risk_conditions.append({
                "condition": "MODERATE_RISK_LOW_DTE",
                "dte_threshold": 3,
                "risk": "MODERATE",
                "explanation": f"{structure} needs more time for strategy to work"
            })
        
        # Determine if trade should be blocked
        if risk_conditions:
            # Sort by risk level
            risk_levels = {"EXTREME": 3, "HIGH": 2, "MODERATE": 1}
            risk_conditions.sort(key=lambda x: risk_levels.get(x["risk"], 0), reverse=True)
            
            primary_risk = risk_conditions[0]
            explanation = primary_risk["explanation"]
            
            logger.warning(f"🚫 ExpiryGovernor blocked: {explanation}")
            
            self.blocked_trades_log.append({
                "timestamp": __import__('datetime').datetime.now().isoformat(),
                "dte": dte,
                "structure": structure,
                "risk_conditions": risk_conditions,
                "reason": "EXPIRY_RISK_BLOCKED",
                "explanation": explanation
            })
            
            return {
                "allowed": False,
                "reason": "BLOCKED_BY_EXPIRY_RULE",
                "dte": dte,
                "structure": structure,
                "risk_conditions": risk_conditions,
                "details": explanation,
                "phase_5_step_6": "EXPIRY_RISK_BLOCKED",
                "human_readable": explanation,
                "recommendation": self._get_recommendation(dte, structure, risk_conditions)
            }
        
        # Trade allowed
        explanation = self._get_safe_explanation(dte, structure, iv_percentile)
        logger.info(f"✅ ExpiryGovernor allowed: {structure} with {dte} DTE")
        
        return {
            "allowed": True,
            "reason": "EXPIRY_RISK_ACCEPTABLE",
            "dte": dte,
            "structure": structure,
            "iv_percentile": iv_percentile,
            "details": explanation,
            "phase_5_step_6": "EXPIRY_RISK_CHECKED",
            "human_readable": explanation
        }
    
    def _get_safe_explanation(self, dte: int, structure: str, iv_percentile: Optional[float]) -> str:
        """Generate explanation for safe trade"""
        
        if dte >= 14:
            safety = "Adequate time for strategy"
        elif dte >= 7:
            safety = "Moderate time buffer"
        elif dte >= 3:
            safety = "Limited time - monitor closely"
        else:
            safety = "Very short duration - high alert"
        
        iv_info = ""
        if iv_percentile:
            if iv_percentile > 70:
                iv_info = f", IV elevated ({iv_percentile}%ile)"
            elif iv_percentile < 30:
                iv_info = f", IV low ({iv_percentile}%ile)"
        
        return f"{structure} with {dte} DTE - {safety}{iv_info}"
    
    def _get_recommendation(self, dte: int, structure: str, risk_conditions: List[Dict]) -> str:
        """Get recommendation for trader"""
        
        recommendations = {
            "ZERO_DTE_BLOCKED": "Wait for next expiry cycle or choose longer DTE",
            "HIGH_THETA_LOW_DTE": "Consider selling premium instead of buying",
            "VERY_LOW_DTE": "Switch to futures or longer DTE options",
            "HIGH_IV_RISK": "Wait for IV to normalize or use defined risk strategies",
            "MODERATE_RISK_LOW_DTE": "Choose strategy with at least 7 DTE"
        }
        
        if risk_conditions:
            condition = risk_conditions[0]["condition"]
            return recommendations.get(condition, "Choose alternative strategy with longer expiry")
        
        return "Consult strategy guidelines for expiry considerations"
    
    def get_rules_summary(self) -> Dict[str, Any]:
        """Get summary of expiry rules"""
        return {
            "zero_dte_block": True,
            "high_theta_risk_structures": list(self.HIGH_THETA_RISK_STRUCTURES),
            "moderate_risk_structures": list(self.MODERATE_RISK_STRUCTURES),
            "high_iv_risk_structures": list(self.HIGH_IV_RISK_STRUCTURES),
            "blocked_trades_count": len(self.blocked_trades_log),
            "phase_5_step_6": "ACTIVE",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }


# 🔥🔥🔥 SINGLETON INSTANCE (FIXES IMPORT ERROR) 🔥🔥🔥
expiry_governor = ExpiryGovernor()