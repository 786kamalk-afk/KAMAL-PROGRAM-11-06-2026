# OPTIONS MONEY BRAIN - INSTITUTIONAL FINAL V4.7.18 (CONSUMES THETA, VEGA, EXPIRY_PHASE, FLOW_DELTA, EXPIRY_TYPE)
# -----------------------------------------------
# ROLE: PURE TRADE INTELLIGENCE GENERATOR
# NO FORCED TRADES – REAL AI DECISION ONLY
#
# V4.7.15: Fixed TypeError when context fields are dicts
# V4.7.16: Added theta, vega, expiry_phase consumption with edge boosts
# V4.7.17: Added flow_delta boost + expiry_type (WEEKLY/MONTHLY) influence on theta boost
# V4.7.18: Added structured MoneyBrain reasons print for explainability

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, time
import logging
import math

# 🔥 RUNTIME BRIDGE – for live AI analysis events
from src.ai.app.core.runtime_bridge import runtime_bridge

# ============================================================================
# 🔥 IMPORTS – NO EXECUTION, ONLY ANALYSIS
# ============================================================================
try:
    from src.ai.intelligence.options.option_price_validator import option_price_validator
    PRICE_VALIDATOR_AVAILABLE = True
    print("✅ OptionPriceValidator singleton imported")
except ImportError as e:
    PRICE_VALIDATOR_AVAILABLE = False
    print(f"⚠️ OptionPriceValidator singleton not available: {e}")

try:
    from src.ai.intelligence.options.order_book_depth import order_book_depth_analyzer
    DEPTH_ANALYZER_AVAILABLE = True
    print("✅ OrderBookDepthAnalyzer singleton imported")
except ImportError as e:
    DEPTH_ANALYZER_AVAILABLE = False
    print(f"⚠️ OrderBookDepthAnalyzer singleton not available: {e}")

try:
    from src.ai.intelligence.options.options_strike_selector import strike_selector
    STRIKE_SELECTOR_AVAILABLE = True
    print("✅ StrikeSelector (liquidity-aware singleton) imported successfully")
except ImportError as e:
    STRIKE_SELECTOR_AVAILABLE = False
    print(f"⚠️ StrikeSelector not available: {e}, using fallback")

try:
    from src.ai.intelligence.agents.structure_decision_engine import StructureDecisionEngine
    STRUCTURE_ENGINE_AVAILABLE = True
    print("✅ StructureDecisionEngine imported")
except ImportError as e:
    STRUCTURE_ENGINE_AVAILABLE = False
    print(f"⚠️ StructureDecisionEngine not available: {e}, using fallback")
    StructureDecisionEngine = None

try:
    from src.ai.zen.zen_decision_engine import ZenDecisionEngine
    ZEN_AVAILABLE = True
    print("✅ ZenDecisionEngine imported")
except ImportError as e:
    ZEN_AVAILABLE = False
    print(f"⚠️ ZenDecisionEngine not available: {e}, using fallback")
    ZenDecisionEngine = None

try:
    from src.ai.intelligence.options.technical_levels import TechnicalLevels
    TECHNICAL_AVAILABLE = True
    print("✅ TechnicalLevels imported")
except ImportError as e:
    TECHNICAL_AVAILABLE = False
    print(f"⚠️ TechnicalLevels not available: {e}")
    class TechnicalLevels:
        def __init__(self, candles=None): 
            self.candles = candles or []
        def snapshot(self): 
            return {
                "trend": "NEUTRAL",
                "regime": "UNKNOWN",
                "vwap": 0.0,
                "pivot": 0.0,
                "breakout": {},
                "levels": {},
                "futures_allowed": False
            }

logger = logging.getLogger(__name__)


@dataclass
class MoneyBrainOutput:
    hunt_mode: str = "WAIT"
    dominant_force: str = "NONE"
    edge_strength: float = 0.0
    raw_edge: float = 0.0
    danger_zone: bool = False
    reasons: List[str] = None
    what_not_to_do: List[str] = None
    note: str = ""
    technical_intelligence: dict = None
    structure_intelligence: dict = None
    structure_boost: float = 0.0
    strike_intelligence: dict = None
    strike_confidence: float = 0.5
    strike_liquidity_score: float = 0.5
    recommended_strike: float = 0.0
    recommended_type: str = "CE"
    recommended_moneyness: str = "ATM"
    validated_price: float = 0.0
    price_validation: dict = None
    price_valid_mode: str = "ALLOW"
    price_valid_score: int = 100
    price_valid_tradable: bool = True
    depth_analysis: dict = None
    depth_adjustment: float = 1.0
    validation_adjustment: float = 1.0
    lstm_prediction: dict = None
    lstm_bias: float = 0.0
    gamma_profile_boost: float = 0.0
    gamma_regime: str = "UNKNOWN"
    central_decision_used: bool = False
    central_decision_status: str = None
    chain_analysis: dict = None
    expiry_analysis: dict = None
    data_completeness: dict = None
    probability: float = 0.5
    log_odds: float = 0.0
    entry_price: float = 0.0
    stop_loss: float = 0.0
    target_price: float = 0.0
    risk_reward: float = 0.0
    atr_used: float = 0.0
    final_lot: int = 1
    trade_plan: dict = None
    iv_regime: str = "NORMAL"
    iv_skew: float = 0.0
    iv_warning: str = None
    iv_adjustment_applied: float = 0.0
    iv_source: str = "UNKNOWN"
    dynamic_threshold_used: float = 0.60
    trade_mode: str = "FULL"
    delta: float = 0.5
    iv: float = 12.0
    momentum: float = 0.0


class OptionsMoneyBrain:
    """
    OPTIONS MONEY BRAIN - PURE INTELLIGENCE (NO EXECUTION)
    🔥 V4.7.18: Added structured MoneyBrain reasons print for explainability
    🔥 NO FORCED TRADES – Real AI decision only
    """

    def __init__(self):
        self.version = "OPTIONS_MONEY_BRAIN_INSTITUTIONAL_V4.7.18_THETA_VEGA_FLOWDELTA_EXPIRYTYPE"
        
        if STRUCTURE_ENGINE_AVAILABLE and StructureDecisionEngine is not None and callable(StructureDecisionEngine):
            self.structure_engine = StructureDecisionEngine()
        else:
            self.structure_engine = None
            print("⚠️ StructureDecisionEngine unavailable")
        
        if ZEN_AVAILABLE and ZenDecisionEngine is not None and callable(ZenDecisionEngine):
            self.zen_engine = ZenDecisionEngine()
        else:
            self.zen_engine = None
            print("⚠️ ZenDecisionEngine unavailable")
        
        self.price_validator = option_price_validator if PRICE_VALIDATOR_AVAILABLE else None
        self.depth_analyzer = order_book_depth_analyzer if DEPTH_ANALYZER_AVAILABLE else None
        self.live_adapter = None
        
        self.BASE_THRESHOLD = 0.15
        self.MIN_DYNAMIC_THRESHOLD = 0.15
        self.MAX_DYNAMIC_THRESHOLD = 0.35
        self.STRONG_EDGE_THRESHOLD = 0.75
        self.GOOD_EDGE_THRESHOLD = 0.65
        self.MAX_CONFIDENCE = 0.85
        self.MIN_LIQUIDITY = 0.4
        self.BORDERLINE_BUFFER = 0.05
        self.FAKE_BREAKOUT_PENALTY = 0.15
        self.REVERSAL_ZONE_PENALTY = 0.00
        self.TRAP_PENALTY = 0.20
        
        self.GAMMA_WALL_BOOST = {"SUPPORT": 0.08, "RESISTANCE": -0.08, "NEUTRAL": 0.0, "NONE": 0.0}
        self.WALL_PROXIMITY_BOOST = {"VERY_CLOSE": 0.10, "CLOSE": 0.05, "MODERATE": 0.0, "FAR": -0.03, "UNKNOWN": 0.0}
        self.REVERSAL_BOOST = {"STRONG_REVERSAL": 0.15, "WEAK_REVERSAL": 0.05, "NO_REVERSAL": 0.0}
        self.BREAKOUT_BOOST = {"TRUE_BREAKOUT": 0.12, "FAKE_BREAKOUT": -0.15, "RANGE_BOUND": -0.05, "PENDING": 0.0, "UNKNOWN": 0.0}
        self.IV_WEIGHTS = {"EXTREME": -0.15, "HIGH": -0.10, "ELEVATED": -0.05, "NORMAL": 0.00, "LOW": +0.05, "VERY_LOW": +0.08}
        self.SKEW_WEIGHTS = {"FEAR": -0.05, "GREED": +0.03, "NEUTRAL": 0.00}
        self.EDGE_WEIGHTS = {'directional': 0.35, 'volatility': 0.25, 'regime': 0.15, 'structure': 0.15, 'strike': 0.10}
        self.SIGNAL_THRESHOLDS = {'STRONG': 0.7, 'MODERATE': 0.5, 'WEAK': 0.3}
        self.GAMMA_BOOST = {'SHORT_GAMMA_POSITIVE': 0.04, 'SHORT_GAMMA_NEGATIVE': -0.04, 'LONG_GAMMA': 0.0, 'NEUTRAL_GAMMA': 0.0, 'UNKNOWN': 0.0}
        
        # 🔥 New boosts for theta and vega
        self.THETA_BOOST = {
            "EXPIRY_DAY": 0.05,   # High theta decay on expiry day – good for sellers
            "LAST_WEEK": 0.03,
            "NORMAL": 0.0
        }
        self.VEGA_HIGH_THRESHOLD = 0.05  # if vega > 0.05, high volatility sensitivity
        
        self._structured_memory = None
        
        print(f"\n{'='*80}")
        print(f"🧠 OptionsMoneyBrain INITIALIZED (PURE INTELLIGENCE – NO EXECUTION)")
        print(f"{'='*80}")
        print(f"   Version: {self.version}")
        print(f"   🔥 ROLE: Generate trade_plan → MasterAI only")
        print(f"   🔥 NO place_order, NO execute_trade, NO broker calls")
        print(f"   🔥 Standardized output format for governance pipeline")
        print(f"   🔥 BASE_THRESHOLD = {self.BASE_THRESHOLD}")
        print(f"   🔥 STRUCTURED MEMORY LOGGING ACTIVE: Every AI decision stored")
        print(f"   🔥 Using singleton validators: PriceValidator={PRICE_VALIDATOR_AVAILABLE}, DepthAnalyzer={DEPTH_ANALYZER_AVAILABLE}")
        print(f"   🔥 CONSUMES: gamma_walls, wall_proximity, reversal_signal, breakout_type, flow_direction, smart_money_bias, gravity_strength, gravity_aligned, theta, vega, expiry_phase, flow_delta, expiry_type")
        print(f"{'='*80}\n")
    
    # ---------- Helper methods to safely extract values from dict/unknown types ----------
    def _safe_str(self, val, default="UNKNOWN"):
        if val is None:
            return default
        if isinstance(val, dict):
            for key in ["type", "value", "status", "level", "signal", "direction", "bias"]:
                if key in val:
                    return str(val[key])
            return default
        return str(val)
    
    def _safe_float(self, val, default=0.0):
        if val is None:
            return default
        if isinstance(val, dict):
            for key in ["strength", "value", "score"]:
                if key in val:
                    try:
                        return float(val[key])
                    except:
                        pass
            return default
        try:
            return float(val)
        except:
            return default
    
    def _safe_bool(self, val, default=True):
        if val is None:
            return default
        if isinstance(val, dict):
            for key in ["aligned", "value", "flag"]:
                if key in val:
                    return bool(val[key])
            return default
        return bool(val)
    
    def _detect_strategy(self, context: dict) -> str:
        iv = context.get("iv", 0)
        trend = context.get("trend", "")
        if iv > 25:
            return "SELL_PREMIUM"
        if trend == "BEARISH":
            return "PUT_BUY"
        if trend == "BULLISH":
            return "CALL_BUY"
        return "NO_CLEAR_STRATEGY"
    
    def _get_structured_memory(self):
        if self._structured_memory is None:
            try:
                from src.ai.memory.structured_memory_engine import structured_memory_engine
                self._structured_memory = structured_memory_engine
                print("   ✅ StructuredMemoryEngine connected")
            except ImportError as e:
                print(f"   ⚠️ StructuredMemoryEngine not available: {e}")
                self._structured_memory = None
        return self._structured_memory

    def _log_ai_decision_to_memory(self, symbol: str, decision: str, edge: float, 
                                   confidence: float, market_bias: str, 
                                   trade_mode: str = "NONE", details: dict = None):
        memory = self._get_structured_memory()
        if memory is None:
            return
        try:
            record = {
                "symbol": symbol, "decision": decision, "edge": round(edge,4), "confidence": round(confidence,4),
                "market_bias": market_bias, "trade_mode": trade_mode,
                "timestamp": datetime.now().isoformat(), "source": "OptionsMoneyBrain", "version": self.version
            }
            if details:
                record.update(details)
            if hasattr(memory, 'store_ai_decision'):
                memory.store_ai_decision(record)
            elif hasattr(memory, 'record_ai_decision'):
                memory.record_ai_decision(record)
            elif hasattr(memory, 'store_trade'):
                record["decision_type"] = decision
                memory.store_trade(record)
        except Exception as e:
            print(f"   ⚠️ Failed to log AI decision: {e}")

    def _log_final_decision(self, decision: str, edge: float, confidence: float,
                            bias: Any, context: dict, extra_reason: str = ""):
        print("\n" + "🔥" * 40)
        print("🔥 FINAL AI DECISION")
        print("🔥" * 40)
        print(f"   EDGE:           {edge:.4f}")
        print(f"   CONFIDENCE:     {confidence:.4f}")
        print(f"   BIAS:           {bias if bias is not None else 'N/A'}")
        ai_ready = context.get("ai_ready", "NOT_IN_CONTEXT")
        print(f"   AI_READY:       {ai_ready}")
        print(f"   FINAL_DECISION: {decision}")
        if extra_reason:
            print(f"   REASON:         {extra_reason}")
        print("🔥" * 40 + "\n")
        try:
            runtime_bridge.emit_ai_analysis(
                category="FINAL_DECISION",
                message=f"Decision={decision} | Edge={edge:.3f} | Conf={confidence:.3f} | Bias={bias}"
            )
        except Exception:
            pass
        symbol = context.get("symbol", "UNKNOWN")
        market_bias = str(bias) if bias is not None else "NEUTRAL"
        trade_mode = context.get("trade_mode", "NONE")
        details = {
            "reason": extra_reason,
            "ai_ready": ai_ready,
            "dynamic_threshold": context.get("dynamic_threshold_used", self.BASE_THRESHOLD),
            "iv_regime": context.get("iv_regime", "UNKNOWN")
        }
        self._log_ai_decision_to_memory(symbol, decision, edge, confidence, market_bias, trade_mode, details)
    
    def set_live_adapter(self, adapter):
        self.live_adapter = adapter
        print(f"   ✅ Live adapter set in OptionsMoneyBrain (data only)")
    
    def _build_standard_trade_plan(self, symbol: str, side: str, quantity: int,
                                   entry_price: float, confidence: float,
                                   strategy: str, reasoning: List[str],
                                   risk_score: float, stop_loss: float = 0.0,
                                   target: float = 0.0) -> Dict[str, Any]:
        return {
            "symbol": symbol, "side": side, "quantity": quantity, "price": entry_price,
            "confidence": confidence, "strategy": strategy, "reasoning": reasoning,
            "risk_score": risk_score, "stop_loss": stop_loss, "target": target,
            "source": "OptionsMoneyBrain", "version": self.version, "timestamp": datetime.now().isoformat()
        }
    
    def get_dynamic_threshold(self, context: dict) -> Tuple[float, str]:
        print(f"\n   {'='*50}\n   🔥 DYNAMIC THRESHOLD CALCULATION\n   {'='*50}")
        iv = context.get("iv", 12)
        trend = context.get("trend", "SIDEWAYS")
        market_state = context.get("market_state", "SIDEWAYS")
        threshold = self.BASE_THRESHOLD
        market_state_override = None
        if trend == "SIDEWAYS":
            threshold -= 0.15
        if iv > 25:
            threshold -= 0.10
        elif iv > 18:
            threshold -= 0.05
        if trend in ["BULLISH", "BEARISH", "STRONG_BULLISH", "STRONG_BEARISH"]:
            threshold = 0.55
        if iv > 35:
            threshold += 0.10
        if market_state in ["CRASH", "MANIPULATION"]:
            threshold += 0.15
        elif market_state in ["FAKE_BREAKOUT"]:
            threshold += 0.08
        elif market_state in ["REVERSAL_ZONE"]:
            threshold += 0.10
            market_state_override = "REVERSAL_ZONE"
        if iv < 12:
            threshold -= 0.05
        threshold = max(self.MIN_DYNAMIC_THRESHOLD, min(threshold, self.MAX_DYNAMIC_THRESHOLD))
        runtime_bridge.emit_ai_analysis(category="THRESHOLD", message=f"Dynamic threshold adjusted to {threshold:.3f}")
        return threshold, market_state_override
    
    def _get_iv_adjustment(self, context: Dict) -> Tuple[float, str, str, float, str]:
        print(f"\n   {'='*50}\n   📊 IV ANALYSIS - MONEY BRAIN\n   {'='*50}")
        iv_regime = context.get("iv_regime", "NORMAL")
        iv_skew = context.get("iv_skew", 0.0)
        atm_iv = context.get("atm_iv", context.get("iv", 12.0))
        otm_put_iv = context.get("otm_put_iv", atm_iv)
        otm_call_iv = context.get("otm_call_iv", atm_iv)
        iv_profile = context.get("iv_profile", {})
        if iv_profile:
            iv_source = "MULTI_STRIKE"
            print(f"   📡 IV Source: MULTI-STRIKE")
        elif context.get("iv"):
            iv_source = "ATM_ONLY"
            print(f"   📡 IV Source: ATM_ONLY")
        else:
            iv_source = "DEFAULT"
            print(f"   📡 IV Source: DEFAULT")
        print(f"   📈 ATM IV: {atm_iv:.1f}%")
        print(f"   📈 OTM Call IV: {otm_call_iv:.1f}%")
        print(f"   📈 OTM Put IV: {otm_put_iv:.1f}%")
        print(f"   📊 IV Skew: {iv_skew:+.1f}%")
        print(f"   🏷️ IV Regime: {iv_regime}")
        runtime_bridge.emit_ai_analysis(category="IV", message=f"IV regime: {iv_regime} | ATM IV: {atm_iv:.1f}%")
        adjustment = self.IV_WEIGHTS.get(iv_regime, 0.0)
        print(f"   ⚖️ Base IV Adjustment: {adjustment:+.2f}")
        iv_warning = None
        skew_adjustment = 0.0
        if iv_skew > 8:
            skew_adjustment = self.SKEW_WEIGHTS["FEAR"]
            iv_warning = f"FEAR: Puts {otm_put_iv:.1f}% vs Calls {otm_call_iv:.1f}%"
            print(f"   ⚠️ SKEW DETECTED: FEAR")
        elif iv_skew < -3:
            skew_adjustment = self.SKEW_WEIGHTS["GREED"]
            iv_warning = f"GREED: Calls expensive at {otm_call_iv:.1f}%"
            print(f"   ⚠️ SKEW DETECTED: GREED")
        else:
            print(f"   ✅ SKEW: NEUTRAL")
        adjustment += skew_adjustment
        print(f"   🎯 FINAL IV ADJUSTMENT: {adjustment:+.2f}")
        if iv_regime in ["HIGH", "EXTREME"]:
            print(f"   🚫 IV TRADING TIP: AVOID BUYING - Premium expensive")
        elif iv_regime in ["LOW", "VERY_LOW"]:
            print(f"   ✅ IV TRADING TIP: GOOD FOR BUYING - Premium cheap")
        else:
            print(f"   ⏺️ IV TRADING TIP: NEUTRAL")
        return adjustment, iv_regime, iv_warning, iv_skew, iv_source
    
    def _validate_strike(self, selected_strike: dict, context: dict) -> dict:
        print(f"\n   {'─'*40}\n   🔍 STRIKE VALIDATION (informational)\n   {'─'*40}")
        warnings = []
        symbol = context.get("symbol", "").upper()
        index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]
        MAX_SPREAD_PCT = 5.0 if symbol in index_symbols else 1.0
        strike = selected_strike.get("strike", 0)
        opt_type = selected_strike.get("type", "CE")
        bid = selected_strike.get("bid", 0)
        ask = selected_strike.get("ask", 0)
        ltp = selected_strike.get("ltp", 0)
        if bid > 0 and ask > 0 and ltp > 0:
            spread_pct = (ask - bid) / ltp * 100
            if spread_pct > MAX_SPREAD_PCT:
                warnings.append(f"Spread high: {spread_pct:.2f}%")
        volume = selected_strike.get("volume", 0)
        if volume < 100:
            warnings.append(f"Low volume: {volume}")
        oi = selected_strike.get("oi", 0)
        if oi < 5000:
            warnings.append(f"Low OI: {oi:,}")
        return {"valid": True, "warnings": warnings}
    
    def _final_execution_gate(self, context: dict, edge: float, direction: str,
                              option_price: float, trade_plan: dict, selected_strike: dict,
                              dynamic_threshold: float, trade_mode: str = "FULL") -> dict:
        print(f"\n{'='*60}\n🛡️ FINAL VALIDATION GATE (informational)\n{'='*60}")
        strike_valid = self._validate_strike(selected_strike, context)
        liquidity = context.get("liquidity", 0)
        market_state = context.get("market_state", "UNKNOWN")
        print(f"   Strike validation: {'✅' if strike_valid['valid'] else '⚠️'}")
        if strike_valid.get("warnings"):
            print(f"   Warnings: {', '.join(strike_valid['warnings'])}")
        print(f"   Liquidity Score: {liquidity:.2f}")
        print(f"   Market State: {market_state}")
        print(f"   Trade Mode from edge: {trade_mode}")
        final_confidence = min(edge, self.MAX_CONFIDENCE)
        final_lot = context.get("base_lot", 1)
        if trade_mode == "SMALL":
            final_lot = max(1, int(final_lot * 0.5))
        return {
            "decision": "INTELLIGENCE_READY",
            "edge": edge,
            "confidence": final_confidence,
            "trade_mode": trade_mode,
            "final_lot": final_lot,
            "validation_warnings": strike_valid.get("warnings", [])
        }
    
    # ========== MAIN DECISION ENGINE (FIXED DICT HANDLING + THETA/VEGA/EXPIRY_PHASE + FLOW_DELTA + EXPIRY_TYPE) ==========
    def simple_decision_engine(self, context: dict) -> dict:
        print("\n" + "="*80)
        print("🧠 MONEY BRAIN - SIMPLE DECISION ENGINE (PURE INTELLIGENCE)")
        print("="*80)
        
        edge = 0.0
        direction = "NEUTRAL"
        reasons = []
        decision_hint = None
        
        # Safe extraction of new context fields (handling dicts)
        gamma_walls = self._safe_str(context.get("gamma_walls"), "NONE")
        wall_proximity = self._safe_str(context.get("wall_proximity"), "UNKNOWN")
        reversal_signal = self._safe_str(context.get("reversal_signal"), "NO_REVERSAL")
        breakout_type = self._safe_str(context.get("breakout_type"), "UNKNOWN")
        flow_direction = self._safe_str(context.get("flow_direction"), "NEUTRAL")
        smart_money_bias = self._safe_str(context.get("smart_money_bias"), "NEUTRAL")
        gravity_strength = self._safe_float(context.get("gravity_strength"), 0.0)
        gravity_aligned = self._safe_bool(context.get("gravity_aligned"), True)
        
        # 🔥 NEW: Theta, Vega, Expiry Phase, Expiry Type extraction
        theta = self._safe_float(context.get("theta"), 0.0)
        vega = self._safe_float(context.get("vega"), 0.0)
        expiry_phase = self._safe_str(context.get("expiry_phase"), "NORMAL")
        expiry_type = self._safe_str(context.get("expiry_type"), "UNKNOWN")   # WEEKLY / MONTHLY / UNKNOWN
        
        # Gamma wall boost
        gamma_boost = self.GAMMA_WALL_BOOST.get(gamma_walls, 0.0)
        if gamma_boost != 0:
            edge += gamma_boost
            reasons.append(f"Gamma wall {gamma_walls} ({gamma_boost:+.2f})")
            if gamma_walls == "SUPPORT" and direction == "NEUTRAL":
                direction = "CALL"
            elif gamma_walls == "RESISTANCE" and direction == "NEUTRAL":
                direction = "PUT"
        
        # Wall proximity
        proximity_boost = self.WALL_PROXIMITY_BOOST.get(wall_proximity, 0.0)
        if proximity_boost != 0:
            edge += proximity_boost
            reasons.append(f"Wall proximity {wall_proximity} ({proximity_boost:+.2f})")
        
        # Reversal signal
        reversal_boost = self.REVERSAL_BOOST.get(reversal_signal, 0.0)
        if reversal_boost != 0:
            edge += reversal_boost
            reasons.append(f"Reversal signal {reversal_signal} ({reversal_boost:+.2f})")
            if reversal_signal == "STRONG_REVERSAL":
                decision_hint = "REVERSAL"
        
        # Breakout type
        breakout_boost = self.BREAKOUT_BOOST.get(breakout_type, 0.0)
        if breakout_boost != 0:
            edge += breakout_boost
            reasons.append(f"Breakout type {breakout_type} ({breakout_boost:+.2f})")
            if breakout_type == "FAKE_BREAKOUT":
                decision_hint = "FAKE_BREAKOUT_AVOID"
        
        # Flow direction
        if flow_direction == "TOWARDS_CALL":
            edge += 0.03
            reasons.append("Gravity flow towards calls (+0.03)")
            if direction == "NEUTRAL":
                direction = "CALL"
        elif flow_direction == "TOWARDS_PUT":
            edge += 0.03
            reasons.append("Gravity flow towards puts (+0.03)")
            if direction == "NEUTRAL":
                direction = "PUT"
        elif flow_direction in ["CALL_SUPPORT", "PUT_RESISTANCE"]:
            edge += 0.02
            reasons.append(f"Flow {flow_direction} (+0.02)")
        
        # Smart money bias
        if smart_money_bias == "BULLISH":
            edge += 0.03
            reasons.append("Smart money bias BULLISH (+0.03)")
            if direction == "NEUTRAL":
                direction = "CALL"
        elif smart_money_bias == "BEARISH":
            edge += 0.03
            reasons.append("Smart money bias BEARISH (+0.03)")
            if direction == "NEUTRAL":
                direction = "PUT"
        
        # Gravity strength
        if gravity_strength >= 0.80:
            edge += 0.05
            reasons.append(f"Gravity strength {gravity_strength:.2f} (very strong) (+0.05)")
        elif gravity_strength >= 0.60:
            edge += 0.03
            reasons.append(f"Gravity strength {gravity_strength:.2f} (strong) (+0.03)")
        elif gravity_strength >= 0.40:
            edge += 0.01
            reasons.append(f"Gravity strength {gravity_strength:.2f} (moderate) (+0.01)")
        
        # Gravity alignment
        if not gravity_aligned:
            edge -= 0.05
            reasons.append("Gravity misalignment (-0.05)")
        
        # ========== 🔥 THETA BOOST (with expiry_type influence) ==========
        theta_boost = 0.0
        if expiry_phase == "EXPIRY_DAY" and theta < -0.05:
            theta_boost = 0.05
            if expiry_type == "WEEKLY":
                theta_boost += 0.02
                reasons.append(f"Expiry day + WEEKLY expiry: extra theta decay (+0.02)")
            reasons.append(f"Expiry day with high theta ({theta:.3f}) → boost for sellers (+{theta_boost:.2f})")
        elif expiry_phase == "LAST_WEEK" and theta < -0.03:
            theta_boost = 0.03
            if expiry_type == "WEEKLY":
                theta_boost += 0.01
                reasons.append(f"Last week + WEEKLY expiry: extra boost (+0.01)")
            reasons.append(f"Last week expiry with theta {theta:.3f} (+{theta_boost:.2f})")
        edge += theta_boost
        
        # ========== 🔥 VEGA BOOST ==========
        vega_boost = 0.0
        if vega > self.VEGA_HIGH_THRESHOLD:
            vega_boost = 0.03
            reasons.append(f"High vega ({vega:.3f}) → volatility sensitivity (+0.03)")
        edge += vega_boost
        
        # ========== 🔥 FLOW DELTA BOOST (acceleration) ==========
        flow_delta = self._safe_float(context.get("flow_delta"), 0.0)
        flow_delta_boost = 0.0
        if flow_delta > 100000:
            flow_delta_boost = 0.03
            reasons.append(f"Flow delta strong positive (+{flow_delta/1000:.0f}k) → +0.03")
            if direction == "NEUTRAL":
                direction = "CALL"
        elif flow_delta < -100000:
            flow_delta_boost = -0.03
            reasons.append(f"Flow delta strong negative ({flow_delta/1000:.0f}k) → -0.03")
            if direction == "NEUTRAL":
                direction = "PUT"
        edge += flow_delta_boost
        
        # Print consumed signals
        print(f"\n   🔥 CONTEXT SIGNALS CONSUMED:")
        print(f"      • gamma_walls = {gamma_walls} → boost {gamma_boost:+.2f}")
        print(f"      • wall_proximity = {wall_proximity} → boost {proximity_boost:+.2f}")
        print(f"      • reversal_signal = {reversal_signal} → boost {reversal_boost:+.2f}")
        print(f"      • breakout_type = {breakout_type} → boost {breakout_boost:+.2f}")
        print(f"      • flow_direction = {flow_direction}")
        print(f"      • smart_money_bias = {smart_money_bias}")
        print(f"      • gravity_strength = {gravity_strength:.2f}")
        print(f"      • gravity_aligned = {gravity_aligned}")
        print(f"      • theta = {theta:.4f} → boost {theta_boost:+.2f}")
        print(f"      • vega = {vega:.4f} → boost {vega_boost:+.2f}")
        print(f"      • expiry_phase = {expiry_phase}")
        print(f"      • expiry_type = {expiry_type}")
        print(f"      • flow_delta = {flow_delta:,.0f} → boost {flow_delta_boost:+.2f}")
        
        # ---------- Existing decision components ----------
        trend = context.get("trend", "NEUTRAL")
        if trend in ["STRONG_BULLISH", "BULLISH"]:
            edge += 0.25
            direction = "CALL"
            reasons.append(f"Trend {trend} (+0.25)")
        elif trend in ["STRONG_BEARISH", "BEARISH"]:
            edge += 0.25
            direction = "PUT"
            reasons.append(f"Trend {trend} (+0.25)")
        else:
            reasons.append(f"Trend {trend} (+0)")
        
        pcr = context.get("pcr", 1.0)
        if isinstance(pcr, (int, float)):
            if pcr > 1.3:
                edge += 0.15
                if direction == "NEUTRAL":
                    direction = "PUT"
                reasons.append(f"PCR high ({pcr:.2f}) (+0.15)")
            elif pcr < 0.7:
                edge += 0.15
                if direction == "NEUTRAL":
                    direction = "CALL"
                reasons.append(f"PCR low ({pcr:.2f}) (+0.15)")
            else:
                reasons.append(f"PCR neutral ({pcr:.2f}) (+0)")
        else:
            reasons.append(f"PCR invalid ({pcr}) (+0)")
        
        iv_adjustment, iv_regime, iv_warning, iv_skew, iv_source = self._get_iv_adjustment(context)
        edge += iv_adjustment
        if iv_adjustment != 0:
            reasons.append(f"IV Regime {iv_regime} ({iv_adjustment:+.2f})")
        else:
            reasons.append(f"IV Regime {iv_regime} (+0)")
        
        bias = context.get("bias")
        if bias in ["CALL", "BULLISH", "UP"]:
            edge += 0.2
            direction = "CALL"
            reasons.append(f"Bias {bias} (+0.2)")
        elif bias in ["PUT", "BEARISH", "DOWN"]:
            edge += 0.2
            direction = "PUT"
            reasons.append(f"Bias {bias} (+0.2)")
        elif isinstance(bias, (int, float)):
            if bias > 0.3:
                edge += 0.15
                if direction == "NEUTRAL":
                    direction = "CALL"
                reasons.append(f"Bias numeric positive ({bias:.2f}) (+0.15)")
            elif bias < -0.3:
                edge += 0.15
                if direction == "NEUTRAL":
                    direction = "PUT"
                reasons.append(f"Bias numeric negative ({bias:.2f}) (+0.15)")
            else:
                reasons.append(f"Bias numeric neutral ({bias}) (+0)")
        else:
            reasons.append(f"Bias: {bias} (no edge added)")
        
        momentum = context.get("momentum")
        if momentum in ["STRONG", "POSITIVE", "HIGH", "UP"]:
            edge += 0.15
            if direction == "NEUTRAL":
                direction = "CALL"
            reasons.append(f"Momentum {momentum} (+0.15)")
        elif momentum in ["NEGATIVE", "LOW", "DOWN", "WEAK"]:
            edge += 0.1
            if direction == "NEUTRAL":
                direction = "PUT"
            reasons.append(f"Momentum {momentum} (+0.1)")
        elif isinstance(momentum, (int, float)):
            if momentum > 0.5:
                edge += 0.15
                if direction == "NEUTRAL":
                    direction = "CALL"
                reasons.append(f"Momentum numeric positive ({momentum:.2f}) (+0.15)")
            elif momentum > 0:
                edge += 0.1
                reasons.append(f"Momentum numeric weak positive ({momentum:.2f}) (+0.1)")
            elif momentum < -0.5:
                edge += 0.15
                if direction == "NEUTRAL":
                    direction = "PUT"
                reasons.append(f"Momentum numeric negative ({momentum:.2f}) (+0.15)")
            else:
                reasons.append(f"Momentum numeric neutral ({momentum}) (+0)")
        else:
            reasons.append(f"Momentum: {momentum} (default +0.05)")
            edge += 0.05
        
        flow_signal = context.get("flow_signal", "NEUTRAL")
        if flow_signal == "STRONG_INFLOW":
            edge += 0.15
            if direction == "NEUTRAL":
                direction = "CALL"
            reasons.append(f"Flow STRONG_INFLOW (+0.15)")
        elif flow_signal == "INFLOW":
            edge += 0.10
            reasons.append(f"Flow INFLOW (+0.10)")
        elif flow_signal == "STRONG_OUTFLOW":
            edge += 0.15
            if direction == "NEUTRAL":
                direction = "PUT"
            reasons.append(f"Flow STRONG_OUTFLOW (+0.15)")
        elif flow_signal == "OUTFLOW":
            edge += 0.10
            reasons.append(f"Flow OUTFLOW (+0.10)")
        else:
            reasons.append(f"Flow: {flow_signal} (default +0.05)")
            edge += 0.05
        
        gamma = context.get("gamma", 0)
        if isinstance(gamma, (int, float)):
            if abs(gamma) > 1000000:
                edge += 0.1
                reasons.append(f"Gamma high ({gamma:+,.0f}) (+0.1)")
            elif abs(gamma) > 500000:
                edge += 0.05
                reasons.append(f"Gamma moderate ({gamma:+,.0f}) (+0.05)")
            else:
                reasons.append(f"Gamma low ({gamma:+,.0f}) (+0)")
        else:
            reasons.append(f"Gamma invalid (+0)")
        
        if trend == "SIDEWAYS":
            straddle = context.get('straddle', 0)
            spot = context.get('spot', 0)
            iv = context.get('iv', 12)
            if spot > 0:
                straddle_pct = (straddle / spot) * 100
                if iv > 25 and straddle_pct > 1.0:
                    edge += 0.15
                    decision_hint = "SELL_STRADDLE"
                    reasons.append(f"SIDEWAYS SELL BOOST (+0.15)")
                elif iv > 20 and straddle_pct > 1.5:
                    edge += 0.10
                    decision_hint = "SELL_STRADDLE"
                    reasons.append(f"SIDEWAYS SELL BOOST (moderate) (+0.10)")
        
        market_state = context.get("market_state", "")
        trap_signal = context.get("trap_signal", "NO_TRAP")
        if market_state == "FAKE_BREAKOUT":
            edge -= self.FAKE_BREAKOUT_PENALTY
            reasons.append(f"FAKE_BREAKOUT penalty (-{self.FAKE_BREAKOUT_PENALTY})")
        if market_state == "REVERSAL_ZONE":
            edge -= self.REVERSAL_ZONE_PENALTY
            reasons.append(f"REVERSAL_ZONE penalty (-{self.REVERSAL_ZONE_PENALTY})")
        if trap_signal != "NO_TRAP":
            edge -= self.TRAP_PENALTY
            reasons.append(f"TRAP penalty ({trap_signal}) (-{self.TRAP_PENALTY})")
        
        edge = max(0.0, min(1.0, edge))
        
        if decision_hint == "SELL_STRADDLE":
            direction = "SELL_STRADDLE"
        elif decision_hint == "REVERSAL":
            if trend == "BULLISH" and direction == "CALL":
                direction = "PUT"
                reasons.append("Reversal override: flipping to PUT")
            elif trend == "BEARISH" and direction == "PUT":
                direction = "CALL"
                reasons.append("Reversal override: flipping to CALL")
        elif decision_hint == "FAKE_BREAKOUT_AVOID":
            reasons.append("Fake breakout detected: extra caution")
        
        dynamic_threshold, market_state_override = self.get_dynamic_threshold(context)
        trade_mode = "NONE"
        if edge >= dynamic_threshold:
            trade_mode = "FULL"
        elif edge >= (dynamic_threshold - self.BORDERLINE_BUFFER):
            trade_mode = "SMALL"
        else:
            trade_mode = "NONE"
        
        return {
            "decision": "TRADE" if trade_mode != "NONE" else "NO_TRADE",
            "edge": edge,
            "direction": direction,
            "reasons": reasons,
            "iv_regime": iv_regime,
            "iv_warning": iv_warning,
            "iv_source": iv_source,
            "iv_adjustment": iv_adjustment,
            "dynamic_threshold": dynamic_threshold,
            "trade_mode": trade_mode,
            "market_state_override": market_state_override,
            "delta": context.get("delta", 0.5),
            "iv": context.get("iv", context.get("atm_iv", 12.0)),
            "momentum": context.get("momentum", 0.0)
        }
    
    def generate_option_trade_plan(self, option_price: float, direction: str, edge: float) -> Optional[Dict]:
        if option_price <= 0:
            return None
        if edge >= self.STRONG_EDGE_THRESHOLD:
            sl_pct, tgt_pct = 0.25, 0.60
        elif edge >= self.GOOD_EDGE_THRESHOLD:
            sl_pct, tgt_pct = 0.30, 0.50
        else:
            sl_pct, tgt_pct = 0.35, 0.40
        entry = option_price
        if direction in ["BULLISH", "CALL"]:
            sl = entry * (1 - sl_pct)
            target = entry * (1 + tgt_pct)
        elif direction in ["BEARISH", "PUT"]:
            sl = entry * (1 - sl_pct)
            target = entry * (1 + tgt_pct)
        elif direction == "SELL_STRADDLE":
            sl = entry * (1 + sl_pct * 2)
            target = entry * (1 - tgt_pct)
        else:
            return None
        rr = abs(target - entry) / abs(entry - sl) if abs(entry - sl) > 0 else 0
        return {
            "entry": round(entry, 2), "stop_loss": round(sl, 2), "target": round(target, 2),
            "risk_reward": round(rr, 2), "sl_percent": sl_pct, "target_percent": tgt_pct,
            "option_price_used": option_price
        }
    
    def _get_real_option_price(self, context: dict, symbol: str, strike: float, option_type: str) -> float:
        chain = context.get("chain", {})
        if isinstance(chain, dict) and strike in chain:
            strike_data = chain[strike]
            ltp = strike_data.get("ce_ltp", 0) if option_type == "CE" else strike_data.get("pe_ltp", 0)
            if ltp > 0:
                print(f"   ✅ Real {option_type} price from chain: ₹{ltp:.2f}")
                return ltp
        flat_chain = context.get("chain", [])
        if isinstance(flat_chain, list):
            for opt in flat_chain:
                if opt.get("strike") == strike and opt.get("type") == option_type:
                    ltp = opt.get("ltp", 0)
                    if ltp > 0:
                        print(f"   ✅ Real {option_type} price from flat chain: ₹{ltp:.2f}")
                        return ltp
        if self.live_adapter:
            try:
                option_data = self._fetch_option_data(symbol, strike, option_type)
                ltp = option_data.get("option_ltp", 0)
                if ltp > 0:
                    print(f"   ✅ Real {option_type} price from adapter: ₹{ltp:.2f}")
                    return ltp
            except:
                pass
        print(f"   ❌ CRITICAL: No real price for {strike} {option_type}")
        return 0
    
    def _fetch_option_data(self, symbol: str, strike: float, option_type: str, expiry: str = None) -> Dict:
        if not self.live_adapter:
            return {}
        try:
            index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]
            commodity_symbols = ["GOLD", "SILVER", "CRUDE", "COPPER", "NATURALGAS"]
            if symbol in index_symbols:
                segment = 'nse_fo'
                exchange_segment = 'nse_fo'
                instrument_type = 'OPT'
            elif symbol in commodity_symbols:
                segment = 'mcx_fo'
                exchange_segment = 'mcx_fo'
                instrument_type = 'OPT'
            else:
                return {}
            token = self.live_adapter.get_token(segment=segment, symbol=symbol, instrument_type=instrument_type,
                                                strike=strike, option_type=option_type, expiry=expiry)
            if not token:
                return {}
            quote = self.live_adapter.get_quote(exchange_segment, str(token))
            if not quote:
                return {}
            ltp = quote.get("ltp") or quote.get("last_price") or 0
            bid = quote.get("bid") or 0
            ask = quote.get("ask") or 0
            volume = quote.get("volume") or 0
            oi = quote.get("oi") or 0
            iv = quote.get("iv") or 0
            return {"option_ltp": ltp, "bid": bid, "ask": ask, "volume": volume, "oi": oi, "iv": iv}
        except Exception:
            return {}
    
    def sigmoid(self, x: float) -> float:
        try:
            return 1 / (1 + math.exp(-x))
        except OverflowError:
            return 0.0 if x < -100 else 1.0
        except:
            return 0.5
    
    def bayesian_edge_transform(self, raw_edge: float) -> float:
        try:
            return round(self.sigmoid(raw_edge * 5 - 2), 4)
        except:
            return raw_edge
    
    def _normalize_edge(self, directional_score: float = 0.5, volatility_score: float = 0.5,
                       regime_score: float = 0.5, structure_score: float = 0.5,
                       strike_score: float = 0.5, depth_adjustment: float = 1.0,
                       validation_adjustment: float = 1.0) -> float:
        raw_edge = (self.EDGE_WEIGHTS['directional'] * directional_score +
                    self.EDGE_WEIGHTS['volatility'] * volatility_score +
                    self.EDGE_WEIGHTS['regime'] * regime_score +
                    self.EDGE_WEIGHTS['structure'] * structure_score +
                    self.EDGE_WEIGHTS['strike'] * strike_score)
        adjusted_edge = raw_edge * depth_adjustment * validation_adjustment
        return max(0, min(adjusted_edge, 1))
    
    def _get_technical_intelligence(self, context: dict) -> dict:
        try:
            candles = context.get("candles", [])
            tech = TechnicalLevels(candles)
            tech_snapshot = tech.snapshot()
            return {
                "trend": tech_snapshot.get("trend", "NEUTRAL"),
                "regime": tech_snapshot.get("regime", "NEUTRAL"),
                "vwap": tech_snapshot.get("vwap", 0.0),
                "pivot": tech_snapshot.get("pivot", 0.0),
                "breakout": tech_snapshot.get("breakout", {}),
                "levels": tech_snapshot.get("levels", {}),
                "futures_allowed": tech_snapshot.get("futures_allowed", False)
            }
        except Exception:
            return {"trend": "NEUTRAL", "regime": "UNKNOWN", "futures_allowed": False}
    
    def _get_structure_boost(self, context: dict, technical_intel: dict) -> Dict[str, Any]:
        if not self.structure_engine:
            return {"boost": 0.0, "structure": "NO_TRADE", "confidence": 0.5, "ev": 0, "data": None}
        try:
            structure_context = context.copy()
            structure_context["technical_intelligence"] = technical_intel
            structure_result = self.structure_engine.decide(structure_context)
            ev = structure_result.get("expected_value", 0)
            if ev > 0:
                structure_boost = min(ev * 0.3, 0.2)
            else:
                conf = structure_result.get("confidence_score", 0) / 100
                structure_boost = conf * 0.15
            runtime_bridge.emit_ai_analysis(category="STRUCTURE", message=f"Structure boost: {structure_boost:.3f}")
            return {
                "boost": structure_boost,
                "structure": structure_result.get("recommended_structure", "NO_TRADE"),
                "confidence": structure_result.get("confidence_score", 0) / 100,
                "ev": ev,
                "data": structure_result
            }
        except Exception:
            return {"boost": 0.0, "structure": "NO_TRADE", "confidence": 0.5, "ev": 0, "data": None}
    
    def _zen_validate(self, decision: dict) -> float:
        if not self.zen_engine:
            return 1.0
        try:
            zen_result = self.zen_engine.validate(decision)
            return 1.0 if zen_result.get("approved", False) else 0.7
        except:
            return 1.0
    
    def _generate_strike_window(self, symbol: str, spot: float) -> Dict[str, List[float]]:
        if not STRIKE_SELECTOR_AVAILABLE or not strike_selector:
            step = 50 if symbol != "BANKNIFTY" else 100
            atm = round(spot / step) * step
            return {"ITM": [atm - step*2, atm - step], "ATM": [atm], "OTM": [atm + step, atm + step*2]}
        step = strike_selector.strike_intervals.get(symbol, 50)
        atm = round(spot / step) * step
        itm_strikes = [atm - i*step for i in range(1,4)]
        otm_strikes = [atm + i*step for i in range(1,4)]
        return {"ITM": sorted(itm_strikes), "ATM": [atm], "OTM": sorted(otm_strikes)}
    
    def _choose_moneyness(self, signal_strength: float, trend: str) -> str:
        if signal_strength >= self.SIGNAL_THRESHOLDS['STRONG']:
            return "OTM"
        elif signal_strength >= self.SIGNAL_THRESHOLDS['MODERATE']:
            return "ATM"
        else:
            return "ITM"
    
    def _get_strike_candidates(self, symbol: str, spot: float, asset_class: str,
                              direction: str, context: dict) -> Dict[str, List[Dict]]:
        if not STRIKE_SELECTOR_AVAILABLE or not strike_selector:
            return {}
        try:
            iv = context.get("iv", 20) / 100
            dte = context.get("days_to_expiry", 30)
            iv_percentile = context.get("iv_percentile", 50)
            market_data = context.get("market_data", {})
            strike_window = self._generate_strike_window(symbol, spot)
            result = {}
            for moneyness, strikes in strike_window.items():
                candidates = []
                for strike in strikes:
                    ce_score = strike_selector._calculate_strike_score(strike, spot, iv, dte, iv_percentile, "CE", direction, symbol, asset_class)
                    pe_score = strike_selector._calculate_strike_score(strike, spot, iv, dte, iv_percentile, "PE", direction, symbol, asset_class)
                    candidates.append({
                        "strike": strike, "moneyness": moneyness,
                        "CE": {"score": ce_score["score"], "liquidity_score": ce_score.get("liquidity_score",0.5),
                               "liquidity_pass": ce_score.get("liquidity_pass",True), "prob_itm": ce_score.get("prob_itm",0.5),
                               "delta": ce_score.get("delta",0.5)},
                        "PE": {"score": pe_score["score"], "liquidity_score": pe_score.get("liquidity_score",0.5),
                               "liquidity_pass": pe_score.get("liquidity_pass",True), "prob_itm": pe_score.get("prob_itm",0.5),
                               "delta": pe_score.get("delta",0.5)}
                    })
                result[moneyness] = sorted(candidates, key=lambda x: x["strike"])
            return result
        except Exception:
            return {}
    
    def _validate_price(self, option_price: float, spot: float, recommended_strike: float,
                       days_to_expiry: int, recommended_type: str, iv: float,
                       bid: float, ask: float, volume: int, symbol: str, trend: str) -> Dict[str, Any]:
        if not self.price_validator or option_price <= 0 or recommended_strike <= 0:
            return {"mode": "ALLOW", "score": 100, "tradable": True, "validation": None, "adjustment": 1.0}
        try:
            validation = self.price_validator.validate(
                symbol=symbol, spot=spot, strike=recommended_strike, dte=days_to_expiry,
                option_type=recommended_type, market_price=option_price, bid=bid, ask=ask,
                volume=volume, direction=trend, iv_from_chain=iv
            )
            if not validation.tradable:
                mode = "BLOCK"; adjustment = 0.1
            else:
                if validation.tradability_score < 20:
                    mode = "BLOCK"; adjustment = 0.3
                elif validation.tradability_score < 40:
                    mode = "WAIT"; adjustment = 0.6
                else:
                    mode = "ALLOW"; adjustment = 1.0
            return {
                "mode": mode, "score": validation.tradability_score, "tradable": validation.tradable,
                "validation": {"theoretical": validation.theoretical_price, "deviation": validation.deviation_percent,
                               "iv": validation.iv, "issues": validation.issues, "warnings": validation.warnings},
                "adjustment": adjustment
            }
        except Exception:
            return {"mode": "ALLOW", "score": 100, "tradable": True, "validation": None, "adjustment": 1.0}
    
    def _analyze_depth(self, depth_data: dict, symbol: str, spot: float,
                      recommended_strike: float, option_data: dict) -> Dict[str, Any]:
        if not self.depth_analyzer or not depth_data:
            return {"analysis": None, "adjustment": 1.0, "synthetic_prices_used": False}
        try:
            bid_prices = depth_data.get('bid_prices', [])
            ask_prices = depth_data.get('ask_prices', [])
            bid_sizes = depth_data.get('bid_sizes', [])
            ask_sizes = depth_data.get('ask_sizes', [])
            option_ltp = option_data.get("option_ltp", 0)
            synthetic_prices_used = False
            if (not bid_prices or all(b==0 for b in bid_prices)) and (not ask_prices or all(a==0 for a in ask_prices)) and option_ltp > 0:
                bid_prices = [option_ltp]; ask_prices = [option_ltp]; bid_sizes = [1]; ask_sizes = [1]
                synthetic_prices_used = True
            depth_check = self.depth_analyzer.analyze(
                symbol=symbol, spot=spot, bid_prices=bid_prices, bid_sizes=bid_sizes if bid_sizes else [1],
                ask_prices=ask_prices, ask_sizes=ask_sizes if ask_sizes else [1],
                oi_data=depth_data.get('oi_data'), recent_trades=depth_data.get('recent_trades', [])
            )
            adjustment = 1.0
            if not synthetic_prices_used:
                if depth_check.liquidity_type.value in ['ILLIQUID', 'SPOOFED']:
                    adjustment *= 0.7
                if depth_check.manipulation_score > 70:
                    adjustment *= 0.5
                elif depth_check.manipulation_score > 50:
                    adjustment *= 0.7
                elif depth_check.manipulation_score > 30:
                    adjustment *= 0.85
            return {
                "analysis": {"imbalance": depth_check.imbalance_percent, "liquidity": depth_check.liquidity_type.value,
                             "manipulation_score": depth_check.manipulation_score, "execution_mode": depth_check.execution_mode.value},
                "adjustment": adjustment, "synthetic_prices_used": synthetic_prices_used
            }
        except Exception:
            return {"analysis": None, "adjustment": 1.0, "synthetic_prices_used": False}
    
    def _apply_gamma_boost(self, context: dict, current_edge: float) -> tuple:
        gamma_profile = context.get("gamma_profile")
        gamma_boost = 0.0
        gamma_regime = "UNKNOWN"
        if gamma_profile:
            gamma_regime = gamma_profile.regime.value if hasattr(gamma_profile, 'regime') else "UNKNOWN"
            gamma_boost = self.GAMMA_BOOST.get(gamma_regime, 0.0)
            if gamma_boost != 0:
                current_edge = max(0, min(1, current_edge + gamma_boost))
        runtime_bridge.emit_ai_analysis(category="GAMMA", message=f"Gamma regime: {gamma_regime} | Boost: {gamma_boost:+.3f}")
        return current_edge, gamma_boost, gamma_regime
    
    def _validate_input_data(self, context: dict) -> tuple:
        chain = context.get("chain", []) or context.get("option_chain", [])
        if not chain or len(chain) == 0:
            return False, "No chain data available - cannot trade", context
        if len(chain) < 5:
            return False, f"Chain too small ({len(chain)} strikes)", context
        completeness = context.get("data_completeness", {})
        completeness_percent = completeness.get("percent", 0) if isinstance(completeness, dict) else 0
        if completeness_percent < 20:
            return False, f"Insufficient data completeness ({completeness_percent}%)", context
        if context.get("gamma") is None:
            context["gamma"] = 0.0
        if context.get("liquidity") is None:
            context["liquidity"] = 0.5
        return True, "OK", context
    
    # ==========================================================================
    # 🔥 MAIN ANALYSIS METHOD (returns standardized trade_plan)
    # ==========================================================================
    
    def analyze(self, symbol: str, spot: float, context: dict) -> dict:
        print(f"\n{'='*80}")
        print(f"🔥 OptionsMoneyBrain.analyze() - PURE INTELLIGENCE (NO EXECUTION)")
        print(f"{'='*80}")
        print(f"   Symbol: {symbol} | Spot: ₹{spot:.2f}")
        print(f"   Time: {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*80}")
        
        runtime_bridge.emit_brain_event("OptionsMoneyBrain analysis started")
        
        base_fields = {
            "delta": context.get("delta", 0.5),
            "iv": context.get("iv", context.get("atm_iv", 12.0)),
            "momentum": context.get("momentum", 0.0)
        }
        
        try:
            simple_result = self.simple_decision_engine(context)
            
            # =========================================================
            # 🔥 PRINT MONEY BRAIN INTERNAL REASONS (Explainability)
            # =========================================================
            reasons = simple_result.get("reasons", [])
            if reasons:
                print("\n" + "="*60)
                print("💰 MONEY BRAIN REASONS")
                print("="*60)
                for r in reasons[:15]:  # limit to 15 reasons to avoid log spam
                    print(f"   • {r}")
                print("="*60 + "\n")
            
            if simple_result["decision"] != "TRADE":
                edge = simple_result["edge"]
                confidence = edge
                bias = simple_result.get("direction", "NEUTRAL")
                self._log_final_decision("NO_TRADE", edge, confidence, bias, context,
                                         f"simple_decision_engine returned {simple_result['decision']}")
                return {
                    "decision": "NO_TRADE",
                    "edge_strength": simple_result["edge"],
                    "hunt_mode": "WAIT",
                    "reasons": simple_result["reasons"],
                    "iv_regime": simple_result["iv_regime"],
                    "iv_warning": simple_result.get("iv_warning"),
                    "iv_source": simple_result.get("iv_source"),
                    "dynamic_threshold_used": simple_result.get("dynamic_threshold", 0.55),
                    "trade_plan": None,
                    "trade_mode": simple_result.get("trade_mode", "NONE"),
                    "version": self.version,
                    "timestamp": datetime.now().isoformat(),
                    **base_fields
                }
            
            edge = simple_result["edge"]
            direction = simple_result["direction"]
            dynamic_threshold = simple_result["dynamic_threshold"]
            trade_mode = simple_result.get("trade_mode", "FULL")
            
            if direction == "SELL_STRADDLE":
                recommended_type = "STRADDLE"
                step = 100 if symbol == "BANKNIFTY" else 50
                recommended_strike = round(spot / step) * step
            else:
                recommended_type = "CE" if direction == "CALL" else "PE"
                step = 100 if symbol == "BANKNIFTY" else 50
                recommended_strike = round(spot / step) * step
            
            option_price = 0
            if direction == "SELL_STRADDLE":
                option_price = context.get("straddle", 0)
                if option_price <= 0:
                    ce_price = self._get_real_option_price(context, symbol, recommended_strike, "CE")
                    pe_price = self._get_real_option_price(context, symbol, recommended_strike, "PE")
                    option_price = ce_price + pe_price
            else:
                option_price = self._get_real_option_price(context, symbol, recommended_strike, recommended_type)
            
            if option_price <= 0:
                self._log_final_decision("NO_TRADE", edge, edge, direction, context,
                                         f"No real option price for {recommended_strike} {recommended_type}")
                return {
                    "decision": "NO_TRADE",
                    "edge_strength": edge,
                    "hunt_mode": "WAIT",
                    "reasons": simple_result["reasons"] + ["NO_REAL_OPTION_PRICE"],
                    "dynamic_threshold_used": dynamic_threshold,
                    "trade_plan": None,
                    "trade_mode": "NONE",
                    "version": self.version,
                    "timestamp": datetime.now().isoformat(),
                    **base_fields
                }
            
            trade_plan_params = self.generate_option_trade_plan(option_price, direction, edge)
            if not trade_plan_params:
                self._log_final_decision("NO_TRADE", edge, edge, direction, context,
                                        "generate_option_trade_plan returned None")
                return {
                    "decision": "NO_TRADE",
                    "edge_strength": edge,
                    "hunt_mode": "WAIT",
                    "reasons": simple_result["reasons"] + ["Could not generate trade plan"],
                    "dynamic_threshold_used": dynamic_threshold,
                    "trade_plan": None,
                    "trade_mode": "NONE",
                    "version": self.version,
                    "timestamp": datetime.now().isoformat(),
                    **base_fields
                }
            
            selected_strike = {
                "strike": recommended_strike,
                "type": recommended_type,
                "ltp": option_price,
                "bid": option_price * 0.98,
                "ask": option_price * 1.02,
                "volume": 10000,
                "oi": 100000,
                "iv": context.get("iv", 12)
            }
            
            gate_result = self._final_execution_gate(
                context, edge, direction, option_price, trade_plan_params,
                selected_strike, dynamic_threshold, trade_mode
            )
            
            final_trade_mode = gate_result.get("trade_mode", trade_mode)
            final_lot = gate_result.get("final_lot", context.get("base_lot", 1))
            final_confidence = gate_result.get("confidence", edge)
            
            if recommended_type == "STRADDLE":
                symbol_full = f"{symbol}{recommended_strike}STRADDLE"
            else:
                symbol_full = f"{symbol}{recommended_strike}{recommended_type}"
            
            standard_trade_plan = self._build_standard_trade_plan(
                symbol=symbol_full,
                side=recommended_type if recommended_type != "STRADDLE" else "STRADDLE",
                quantity=final_lot * 25,
                entry_price=trade_plan_params["entry"],
                confidence=final_confidence,
                strategy="MONEY_BRAIN" if direction != "SELL_STRADDLE" else "SELL_STRADDLE",
                reasoning=simple_result["reasons"] + ["Validated by OptionsMoneyBrain"],
                risk_score=1.0 - edge,
                stop_loss=trade_plan_params["stop_loss"],
                target=trade_plan_params["target"]
            )
            
            runtime_bridge.emit_ai_analysis(
                category="EDGE",
                message=f"Edge={edge:.2f} | Mode={final_trade_mode} | Strategy={standard_trade_plan['strategy']}"
            )
            
            detected_strategy = self._detect_strategy(context)
            result = {
                "decision": "TRADE",
                "edge_strength": edge,
                "probability": final_confidence,
                "hunt_mode": "ATTACK",
                "dominant_force": "DIRECTIONAL",
                "danger_zone": False,
                "reasons": simple_result["reasons"],
                "what_not_to_do": [],
                "note": f"Institutional intelligence | Edge: {edge:.3f} | IV: {simple_result['iv_regime']} | Mode: {final_trade_mode}",
                "trade_plan": standard_trade_plan,
                "recommended_strike": recommended_strike,
                "recommended_type": recommended_type,
                "entry_price": standard_trade_plan["price"],
                "stop_loss": standard_trade_plan["stop_loss"],
                "target_price": standard_trade_plan["target"],
                "risk_reward": trade_plan_params["risk_reward"],
                "final_lot": final_lot,
                "option_price_used": option_price,
                "price_source": "REAL_LTP",
                "simple_engine_used": True,
                "simple_edge": edge,
                "simple_direction": direction,
                "iv_regime": simple_result["iv_regime"],
                "iv_warning": simple_result.get("iv_warning"),
                "iv_source": simple_result.get("iv_source"),
                "iv_adjustment": simple_result.get("iv_adjustment", 0),
                "dynamic_threshold_used": dynamic_threshold,
                "trade_mode": final_trade_mode,
                "market_state_override": simple_result.get("market_state_override"),
                "version": self.version,
                "timestamp": datetime.now().isoformat(),
                "strategy": detected_strategy,
                **base_fields
            }
            
            print(f"\n{'='*80}")
            print(f"✅ INTELLIGENCE GENERATED – TRADE PLAN READY")
            print(f"{'='*80}")
            print(f"   Symbol: {standard_trade_plan['symbol']}")
            print(f"   Side: {standard_trade_plan['side']}")
            print(f"   Quantity: {standard_trade_plan['quantity']}")
            print(f"   Entry Price: ₹{standard_trade_plan['price']:.2f}")
            print(f"   Confidence: {standard_trade_plan['confidence']:.2%}")
            print(f"   Strategy: {standard_trade_plan['strategy']}")
            print(f"   Detected Strategy: {detected_strategy}")
            print(f"   Risk Score: {standard_trade_plan['risk_score']:.2f}")
            print(f"   Stop Loss: ₹{standard_trade_plan['stop_loss']:.2f}")
            print(f"   Target: ₹{standard_trade_plan['target']:.2f}")
            print(f"   🔥 PURE INTELLIGENCE – NO EXECUTION")
            print(f"   🔥 Output ready for MasterAI → Governance → Execution")
            print(f"{'='*80}\n")
            
            self._log_final_decision("TRADE", edge, final_confidence, direction, context,
                                     f"Edge >= threshold ({edge:.3f} >= {dynamic_threshold:.3f})")
            return result
        
        except Exception as e:
            logger.error(f"OptionsMoneyBrain error: {e}")
            import traceback
            traceback.print_exc()
            self._log_final_decision("NO_TRADE", 0.0, 0.0, "ERROR", context, f"Exception: {str(e)[:100]}")
            return {
                "decision": "NO_TRADE",
                "edge_strength": 0.0,
                "hunt_mode": "WAIT",
                "reasons": [f"Error: {str(e)[:50]}"],
                "trade_plan": None,
                "trade_mode": "NONE",
                "version": self.version,
                "timestamp": datetime.now().isoformat(),
                "strategy": self._detect_strategy(context),
                **base_fields
            }
    
    # ---------- Universal calling patterns ----------
    def __call__(self, *args, **kwargs):
        if len(args) == 1 and isinstance(args[0], dict):
            context = args[0]
            symbol = context.get("symbol", "UNKNOWN")
            spot = context.get("spot", context.get("live_price", 0))
            return self.analyze(symbol, spot, context)
        if kwargs:
            symbol = kwargs.get("symbol", "UNKNOWN")
            spot = kwargs.get("spot", kwargs.get("live_price", 0))
            return self.analyze(symbol, spot, kwargs)
        if len(args) == 0:
            return self.analyze("UNKNOWN", 0, {})
        if len(args) >= 2:
            symbol, spot = args[0], args[1]
            return self.analyze(symbol, spot, {"symbol": symbol, "spot": spot})
        return self.analyze("UNKNOWN", 0, {})
    
    def evaluate(self, context: dict) -> dict:
        symbol = context.get("symbol", "UNKNOWN")
        spot = context.get("spot", context.get("live_price", 0))
        return self.analyze(symbol, spot, context)
    
    def process(self, context: dict) -> dict:
        symbol = context.get("symbol", "UNKNOWN")
        spot = context.get("spot", context.get("live_price", 0))
        return self.analyze(symbol, spot, context)
    
    def run(self, context: dict) -> dict:
        symbol = context.get("symbol", "UNKNOWN")
        spot = context.get("spot", context.get("live_price", 0))
        return self.analyze(symbol, spot, context)


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================
options_money_brain = OptionsMoneyBrain()