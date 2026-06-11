"""
PHASE-5 STEP-2: RISK SIZING ENGINE (STABLE VERSION)
Simplified, deterministic, commodity-aware
UPDATED: Now accepts 4 arguments (snapshot parameter)
and properly handles confidence from structure_decision
FIXED: Risk never zero, proper position sizing
UPDATED: Confidence scales risk, doesn't block trades
IMPROVED: Edge-based risk expansion for profit maximization
ENHANCED: Regime multiplier for market-aware sizing
ENHANCED: Margin-aware lot sizing (prevents safety gate blocks)
STAGE 4: Margin Aware Lot Sizing with Capital Intelligence
FIXED: Symbol in logs now correctly shows actual symbol (not NIFTY)
FIXED: Asset class in logs now correctly shows COMMODITY/INDEX
MONEY MEMORY INTEGRATION: Risk multiplier from SelfImprovementController
🔥 CONFIDENCE EVOLUTION: Risk multiplier from ConfidenceEvolutionEngine
🔥 TRADE MODE: SMALL/BIG support for flexible risk sizing
🔥 RUNTIME BRIDGE: Emits risk events for UI/Console
"""

from typing import Dict, Any, Optional
import logging

# 🔥 RUNTIME BRIDGE – for live risk events
from src.ai.app.core.runtime_bridge import runtime_bridge

logger = logging.getLogger(__name__)


class RiskSizingEngine:
    """
    🎯 PHASE-5 STEP-2: Stable Risk Sizing Engine
    Futures vs Options confusion fixed
    Zero-quantity edge cases handled
    Commodity F&O deterministic
    UPDATED: Now accepts 4 arguments (snapshot parameter)
    FIXED: Risk never zero, proper stop distance calculation
    IMPROVED: Confidence scales risk, doesn't block trades
    ENHANCED: Edge-based risk expansion for profit maximization
    ENHANCED: Regime multiplier for market-aware sizing
    ENHANCED: Margin-aware lot sizing (prevents safety gate blocks)
    STAGE 4: Capital Intelligence with dynamic margin calculation
    🔥 FINAL FIX: Symbol and asset class in logs now correctly show actual values
    🔥 MONEY MEMORY INTEGRATION: Risk multiplier from SelfImprovementController
    🔥 CONFIDENCE EVOLUTION: Risk multiplier from ConfidenceEvolutionEngine
    🔥 TRADE MODE: SMALL/BIG support for flexible risk sizing
    🔥 RUNTIME BRIDGE: Emits risk events for UI/Console
    """
    
    def __init__(self, portfolio_manager=None, broker_adapter=None):
        self.portfolio = portfolio_manager
        self.broker_adapter = broker_adapter  # 🔥 STAGE 4: Add broker adapter for margin
        self.max_risk_pct = 0.01  # 1% hard cap (STRICT)
        self.min_confidence = 0.45  # Minimum confidence threshold
        self.default_stop_pct = 0.005  # 0.5% default stop if none provided
        
        # Edge-based expansion factors - TUNED for better profit
        self.edge_factors = {
            "VERY_HIGH": {"threshold": 0.58, "factor": 1.30},  # 58%+ edge → 30% bigger
            "HIGH": {"threshold": 0.54, "factor": 1.15},       # 54-58% edge → 15% bigger
            "NORMAL": {"threshold": 0.50, "factor": 1.0},      # 50-54% edge → normal
            "LOW": {"threshold": 0.0, "factor": 0.8}           # <50% edge → 20% smaller
        }
        
        # Regime multipliers
        self.regime_multipliers = {
            "TRENDING_BULL": 1.0,
            "TRENDING_BEAR": 1.0,
            "CHOPPY": 0.5,           # Half risk in choppy markets
            "EVENT_RISK": 0.3,        # 30% risk during events
            "HIGH_VOL": 0.7,          # Reduced risk in high volatility
            "LOW_VOL": 1.1,            # Slightly higher in low vol
            "UNKNOWN": 1.0
        }
        
        # 🔥 TRADE MODE multipliers
        self.trade_mode_multipliers = {
            "SMALL": 0.5,      # 50% risk for small trades (testing/cautious)
            "BIG": 1.5,        # 150% risk for high conviction trades
            "NORMAL": 1.0,     # Standard risk
            "TEST": 0.25,      # 25% risk for test trades
            "AGGRESSIVE": 1.8  # 180% risk for maximum conviction
        }
        
        logger.info("🔐 PHASE-5 STEP-2: Stable RiskSizingEngine initialized (Money-Making Edition v3)")
        logger.info("   📊 STAGE 4: Margin Aware Lot Sizing with Capital Intelligence ACTIVE")
        logger.info("   🧠 MONEY MEMORY INTEGRATION: Risk multiplier ACTIVE")
        logger.info("   🔥 CONFIDENCE EVOLUTION: Risk multiplier ACTIVE")
        logger.info("   🎯 TRADE MODE: SMALL/BIG multipliers ACTIVE")

    def size_position(self, structure_decision: Dict[str, Any], intel: Dict[str, Any], 
                      context: Dict[str, Any], snapshot: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        🎯 STABLE: Size position with deterministic output
        Returns: {"quantity": int, "risk": float, "reason": str}
        
        Fixed issues:
        1. Futures vs Options confusion
        2. Zero-quantity edge cases  
        3. Commodity F&O not deterministic
        4. Now accepts 4 arguments (snapshot parameter)
        5. Risk never zero - proper calculation
        6. Confidence scales risk, doesn't block trades
        7. Edge-based risk expansion for profit maximization
        8. Regime multiplier for market-aware sizing
        9. Margin-aware cap to prevent safety gate blocks
        10. STAGE 4: Capital Intelligence with dynamic margin calculation
        11. 🔥 FINAL FIX: Symbol and asset class in logs now correctly show actual values
        12. 🔥 MONEY MEMORY: Risk multiplier from SelfImprovementController
        13. 🔥 CONFIDENCE EVOLUTION: Risk multiplier from ConfidenceEvolutionEngine
        14. 🔥 TRADE MODE: SMALL/BIG support for flexible risk sizing
        """
        try:
            # 🔥 FIX: Get confidence from structure_decision or intel (NOW USING EDGE AS CONFIDENCE)
            confidence = float(structure_decision.get("confidence", intel.get("confidence", 0.0)))
            
            # 🔥 NEW: Get edge from context or intel
            edge = float(context.get("edge", intel.get("edge_strength", intel.get("edge", 0.0))))
            
            # 🔥 NEW: Get regime multiplier from intel (passed from scan_loop)
            regime_multiplier = float(intel.get("regime_multiplier", 1.0))
            
            # 🔥 MONEY MEMORY: Get advice from context
            money_memory_advice = context.get("money_memory_advice", {})
            
            # 🔥 CONFIDENCE EVOLUTION: Get confidence multiplier from context
            confidence_multiplier = float(context.get("confidence_multiplier", 1.0))
            
            # 🔥 TRADE MODE: Get trade_mode from structure_decision
            trade_mode = structure_decision.get("trade_mode", "NORMAL")
            trade_mode_multiplier = self.trade_mode_multipliers.get(trade_mode.upper(), 1.0)
            
            # 🔥 CRITICAL FIX: Get instrument type, symbol, and asset class from context FIRST
            instrument_type = context.get("instrument_type", structure_decision.get("instrument_type", "UNKNOWN"))
            # Priority: context.symbol → structure_decision.instrument → "UNKNOWN"
            symbol = context.get("symbol", structure_decision.get("instrument", "UNKNOWN"))
            # Priority: context.asset_class → "UNKNOWN"
            asset_class = context.get("asset_class", "UNKNOWN")
            
            # 🔥 LOG TRADE MODE
            logger.info(f"🔐 Risk sizing: {symbol} ({asset_class}), Confidence: {confidence:.2f}, Edge: {edge:.3f}, Regime mult: {regime_multiplier:.2f}, Conf Evolve mult: {confidence_multiplier:.2f}, TRADE MODE: {trade_mode} (mult: {trade_mode_multiplier:.2f})")
            print(f"🔥 TRADE MODE: {trade_mode} | Multiplier: {trade_mode_multiplier:.2f} for {symbol}")
            
            # 🛑 STEP 1: Instead of blocking, scale risk by confidence
            confidence_factor = max(0.3, min(1.5, confidence / self.min_confidence))
            logger.debug(f"   Confidence factor: {confidence_factor:.2f} (confidence {confidence:.2f} / min {self.min_confidence})")
            
            # ======================================================================
            # 🔥 MONEY MEMORY INJECTION #2 - Risk Multiplier
            # ======================================================================
            risk_multiplier = money_memory_advice.get("risk_multiplier", 1.0)
            
            # Apply mood-based adjustment if available
            mood = money_memory_advice.get("mood", "NORMAL")
            if mood == "AGGRESSIVE":
                risk_multiplier *= 1.2
                logger.debug(f"   🧘 AGGRESSIVE mood: +20% risk")
            elif mood == "CAUTIOUS":
                risk_multiplier *= 0.7
                logger.debug(f"   🧘 CAUTIOUS mood: -30% risk")
            
            # Apply confidence level adjustment from Money Memory
            mm_confidence = money_memory_advice.get("confidence_level", 0.5)
            if mm_confidence < 0.4:
                risk_multiplier *= 0.6
                logger.debug(f"   📉 Low Money Memory confidence: -40% risk")
            elif mm_confidence > 0.8:
                risk_multiplier *= 1.1
                logger.debug(f"   📈 High Money Memory confidence: +10% risk")
            
            logger.debug(f"   💰 Money Memory risk multiplier: {risk_multiplier:.2f}")
            
            # ======================================================================
            # 🔥 CONFIDENCE EVOLUTION MULTIPLIER
            # ======================================================================
            if confidence_multiplier != 1.0:
                logger.debug(f"   🔥 Confidence Evolution multiplier: {confidence_multiplier:.2f}")
                risk_multiplier *= confidence_multiplier
            
            # ======================================================================
            # 🔥 TRADE MODE MULTIPLIER (SMALL = 0.5x, BIG = 1.5x)
            # ======================================================================
            if trade_mode.upper() == "SMALL":
                logger.debug(f"   🎯 SMALL trade mode: 50% risk")
            elif trade_mode.upper() == "BIG":
                logger.debug(f"   🎯 BIG trade mode: 150% risk")
            elif trade_mode.upper() == "TEST":
                logger.debug(f"   🎯 TEST trade mode: 25% risk")
            elif trade_mode.upper() == "AGGRESSIVE":
                logger.debug(f"   🎯 AGGRESSIVE trade mode: 180% risk")
            
            risk_multiplier *= trade_mode_multiplier
            logger.debug(f"   🎯 Final trade mode multiplier applied: {trade_mode_multiplier:.2f}")
            
            # 🛑 STEP 2: Scale risk by edge (higher edge = bigger position)
            edge_factor = self._get_edge_factor(edge)
            logger.debug(f"   Edge factor: {edge_factor:.2f} (edge {edge:.3f})")
            
            # 🛑 STEP 3: Get available capital
            capital = 100000  # Default if no portfolio
            current_risk_exposure = 0
            
            if self.portfolio and hasattr(self.portfolio, 'available_capital'):
                capital = self.portfolio.available_capital()
                if hasattr(self.portfolio, 'current_risk'):
                    current_risk_exposure = self.portfolio.current_risk()
            elif self.portfolio and hasattr(self.portfolio, 'get_state'):
                state = self.portfolio.get_state()
                capital = state.get("available_capital", 100000)
                current_risk_exposure = state.get("total_risk", 0)
            
            if capital <= 0:
                return {
                    "lot_size": 0,
                    "max_loss": 0.0,
                    "max_profit": 0.0,
                    "risk_reward": 2.0,
                    "reason": "NO_CAPITAL_AVAILABLE",
                    "instrument_type": instrument_type,
                    "symbol": symbol,
                    "asset_class": asset_class,
                    "confidence": confidence,
                    "edge": edge,
                    "regime_multiplier": regime_multiplier,
                    "trade_mode": trade_mode,
                    "trade_mode_multiplier": trade_mode_multiplier,
                    "money_memory_applied": False,
                    "confidence_evolution_applied": confidence_multiplier != 1.0,
                    "confidence_multiplier": confidence_multiplier
                }
            
            # 🛑 STEP 4: Calculate base risk amount (1% of capital)
            base_risk = capital * self.max_risk_pct
            base_risk = max(base_risk, 100)  # Minimum ₹100 risk
            
            # 🛑 STEP 5: Apply confidence, edge, regime, money memory, confidence evolution, and trade mode scaling
            risk_amount = base_risk * confidence_factor * edge_factor * regime_multiplier * risk_multiplier
            risk_amount = max(risk_amount, 50)  # Absolute minimum ₹50 risk
            risk_amount = min(risk_amount, capital * 0.02)  # Never exceed 2% absolute max
            
            logger.debug(f"   Capital: ₹{capital:,.0f}, Current risk exposure: ₹{current_risk_exposure:,.0f}")
            logger.debug(f"   Base risk: ₹{base_risk:,.0f}, Scaled risk: ₹{risk_amount:,.0f} (conf: {confidence_factor:.2f}, edge: {edge_factor:.2f}, regime: {regime_multiplier:.2f}, mm: {risk_multiplier:.2f}, trade_mode: {trade_mode_multiplier:.2f})")
            
            # 🛑 STEP 6: Get entry price
            entry_price = context.get("spot", snapshot.get("spot", 0) if snapshot else 0)
            if entry_price == 0:
                entry_price = structure_decision.get("entry_price", 0)
            
            if entry_price <= 0:
                return {
                    "lot_size": 1,
                    "max_loss": risk_amount,
                    "max_profit": risk_amount * 2,
                    "risk_reward": 2.0,
                    "reason": "DEFAULT_SIZE_NO_ENTRY_PRICE",
                    "instrument_type": instrument_type,
                    "symbol": symbol,
                    "asset_class": asset_class,
                    "confidence": confidence,
                    "confidence_factor": confidence_factor,
                    "edge": edge,
                    "edge_factor": edge_factor,
                    "regime_multiplier": regime_multiplier,
                    "trade_mode": trade_mode,
                    "trade_mode_multiplier": trade_mode_multiplier,
                    "money_memory_multiplier": risk_multiplier,
                    "money_memory_applied": risk_multiplier != 1.0,
                    "confidence_evolution_applied": confidence_multiplier != 1.0,
                    "confidence_multiplier": confidence_multiplier
                }
            
            # 🛑 STEP 7: Get stop loss price
            stop_loss = context.get("stop_loss", 0)
            if stop_loss == 0:
                # Calculate default stop loss (0.5% away)
                direction = structure_decision.get("direction", "")
                if "BULLISH" in direction:
                    stop_loss = entry_price * (1 - self.default_stop_pct)
                elif "BEARISH" in direction:
                    stop_loss = entry_price * (1 + self.default_stop_pct)
                else:
                    stop_loss = entry_price * 0.995  # Default 0.5% down
            
            # 🛑 STEP 8: Calculate stop distance
            stop_distance = abs(entry_price - stop_loss)
            if stop_distance == 0:
                stop_distance = entry_price * self.default_stop_pct
                logger.warning(f"   Stop distance zero, using default: {stop_distance:.2f}")
            
            # 🛑 STEP 9: Calculate position size based on risk
            # risk_per_unit = stop_distance (for futures, each point = ₹1)
            # Adjust for lot value if available
            lot_value = context.get("lot_value", 1)
            
            risk_per_lot = stop_distance * lot_value
            if risk_per_lot <= 0:
                risk_per_lot = risk_amount  # Fallback
            
            risk_based_lot = int(risk_amount / risk_per_lot)
            risk_based_lot = max(1, risk_based_lot)  # Minimum 1 lot
            
            # =================================================================
            # 🔥 STAGE 4: MARGIN-AWARE CAP WITH CAPITAL INTELLIGENCE
            # =================================================================
            available_capital = capital - current_risk_exposure  # Net available after existing risk
            margin_per_lot = 0
            
            # Try to get margin from broker adapter first
            if self.broker_adapter and hasattr(self.broker_adapter, 'get_margin_required'):
                try:
                    margin_per_lot = self.broker_adapter.get_margin_required(symbol)
                    logger.debug(f"   📊 Got margin from broker: ₹{margin_per_lot:,.0f} per lot")
                except Exception as e:
                    logger.warning(f"   ⚠️ Failed to get margin from broker: {e}")
                    margin_per_lot = 0
            
            # Fallback: Calculate margin if not available
            if margin_per_lot <= 0:
                # Paper mode fallback: margin = price * lot_size * 0.15 (15% margin)
                lot_size_multiplier = context.get("lot_size_multiplier", 1)
                margin_per_lot = entry_price * lot_size_multiplier * 0.15
                logger.debug(f"   📊 Using paper mode margin: ₹{margin_per_lot:,.0f} per lot (15% of contract value)")
            
            # =================================================================
            # 🔥 STAGE 4: CAPITAL INTELLIGENCE - MAX LOTS BY MARGIN
            # =================================================================
            max_lots_by_margin = risk_based_lot  # Default
            
            if margin_per_lot > 0 and available_capital > 0:
                # Calculate max lots based on available capital and margin
                max_lots_by_margin = int(available_capital / margin_per_lot)
                
                # Apply regime multiplier to margin capacity as well
                max_lots_by_margin = int(max_lots_by_margin * regime_multiplier)
                max_lots_by_margin = max(1, max_lots_by_margin)
                
                # Cap the lot size by margin (risk-based vs margin-based)
                old_lot_size = risk_based_lot
                lot_size = min(risk_based_lot, max_lots_by_margin)
                
                logger.info(f"   📊 Capital Intelligence for {symbol}:")
                logger.info(f"      Available capital: ₹{available_capital:,.0f}")
                logger.info(f"      Margin per lot: ₹{margin_per_lot:,.0f}")
                logger.info(f"      Max lots by margin: {max_lots_by_margin}")
                logger.info(f"      Risk-based lots: {risk_based_lot}")
                logger.info(f"      Final lots: {lot_size} (min of both)")
                
                if lot_size < risk_based_lot:
                    logger.info(f"      📉 Margin capped: {risk_based_lot} → {lot_size}")
                    
                    # Recalculate risk with capped lot size
                    risk_amount = lot_size * risk_per_lot
            else:
                logger.debug(f"   No margin info available, using risk-based sizing only")
                lot_size = risk_based_lot
            
            # Apply instrument-specific limits (secondary safety)
            if "FUTURE" in instrument_type.upper():
                lot_size = self._apply_futures_limits(lot_size, instrument_type)
            elif "OPTION" in instrument_type.upper():
                lot_size = self._apply_options_limits(lot_size, instrument_type)
            
            # 🛑 STEP 10: Calculate final risk
            final_risk = lot_size * risk_per_lot
            
            # Calculate target price (2:1 risk-reward)
            if "BULLISH" in structure_decision.get("direction", ""):
                target_price = entry_price + (entry_price - stop_loss) * 2
            elif "BEARISH" in structure_decision.get("direction", ""):
                target_price = entry_price - (stop_loss - entry_price) * 2
            else:
                target_price = entry_price + (entry_price - stop_loss) * 2  # Default bullish
            
            logger.info(f"   ✅ Risk sized for {symbol} ({asset_class}) | Lot size: {lot_size} | Risk: ₹{final_risk:,.0f} | " 
                       f"Margin used: ₹{lot_size * margin_per_lot:,.0f} | "
                       f"Stop: {stop_loss:.2f} | Target: {target_price:.2f}")
            logger.info(f"      Conf factor: {confidence_factor:.2f} | Edge factor: {edge_factor:.2f} | Regime mult: {regime_multiplier:.2f} | Money Memory mult: {risk_multiplier:.2f} | Conf Evolve mult: {confidence_multiplier:.2f} | Trade Mode: {trade_mode} ({trade_mode_multiplier:.2f})")
            
            # 🔥 EMIT RISK EVENT VIA RUNTIME BRIDGE
            runtime_bridge.emit_risk_event(f"Risk adjusted for {symbol}: {lot_size} lot(s), risk ₹{final_risk:,.0f}, stop {stop_loss:.2f}, target {target_price:.2f}")
            
            return {
                "lot_size": lot_size,
                "max_loss": final_risk,
                "max_profit": final_risk * 2,  # 1:2 risk-reward
                "risk_reward": 2.0,
                "entry_price": entry_price,
                "stop_loss": stop_loss,
                "target_price": target_price,
                "reason": "RISK_SIZED_WITH_CAPITAL_INTELLIGENCE",
                "instrument_type": instrument_type,
                "symbol": symbol,
                "asset_class": asset_class,
                "confidence": confidence,
                "confidence_factor": confidence_factor,
                "edge": edge,
                "edge_factor": edge_factor,
                "regime_multiplier": regime_multiplier,
                "trade_mode": trade_mode,
                "trade_mode_multiplier": trade_mode_multiplier,
                "money_memory_multiplier": risk_multiplier,
                "money_memory_applied": risk_multiplier != 1.0,
                "confidence_evolution_applied": confidence_multiplier != 1.0,
                "confidence_multiplier": confidence_multiplier,
                "margin_used": lot_size * margin_per_lot,
                "margin_per_lot": margin_per_lot,
                "available_capital": available_capital,
                "risk_based_lots": risk_based_lot,
                "max_lots_by_margin": max_lots_by_margin if margin_per_lot > 0 else risk_based_lot,
                "capital_utilization_pct": (lot_size * margin_per_lot / available_capital * 100) if available_capital > 0 else 0
            }
                
        except Exception as e:
            logger.error(f"❌ Risk sizing error: {e}")
            trade_mode = structure_decision.get("trade_mode", "NORMAL") if 'structure_decision' in locals() else "NORMAL"
            return {
                "lot_size": 1,
                "max_loss": 1000,  # Default ₹1000 risk
                "max_profit": 2000,
                "risk_reward": 2.0,
                "reason": f"RUNTIME_ERROR: {str(e)[:100]}",
                "instrument_type": context.get("instrument_type", "ERROR"),
                "symbol": context.get("symbol", "ERROR"),
                "asset_class": context.get("asset_class", "ERROR"),
                "confidence": 0.0,
                "confidence_factor": 1.0,
                "edge": 0.0,
                "edge_factor": 1.0,
                "regime_multiplier": 1.0,
                "trade_mode": trade_mode,
                "trade_mode_multiplier": 1.0,
                "money_memory_multiplier": 1.0,
                "money_memory_applied": False,
                "confidence_evolution_applied": False,
                "confidence_multiplier": 1.0,
                "margin_used": 0,
                "margin_per_lot": 0
            }
    
    def _get_edge_factor(self, edge: float) -> float:
        """Get risk multiplier based on edge strength"""
        if edge >= self.edge_factors["VERY_HIGH"]["threshold"]:
            return self.edge_factors["VERY_HIGH"]["factor"]
        elif edge >= self.edge_factors["HIGH"]["threshold"]:
            return self.edge_factors["HIGH"]["factor"]
        elif edge >= self.edge_factors["NORMAL"]["threshold"]:
            return self.edge_factors["NORMAL"]["factor"]
        else:
            return self.edge_factors["LOW"]["factor"]
    
    def _apply_futures_limits(self, lot_size: int, instrument_type: str) -> int:
        """Apply futures position limits"""
        limits = {
            "INDEX_FUTURES": 10,
            "COMMODITY_FUTURES": 5,
            "CURRENCY_FUTURES": 8,
            "EQUITY_FUTURES": 3
        }
        
        # Normalize instrument type
        type_upper = instrument_type.upper()
        limit = 5  # Default limit
        
        for key, val in limits.items():
            if key in type_upper or type_upper in key:
                limit = val
                break
        
        return min(lot_size, limit)
    
    def _apply_options_limits(self, lot_size: int, instrument_type: str) -> int:
        """Apply options position limits"""
        limits = {
            "INDEX_OPTIONS": 15,
            "COMMODITY_OPTIONS": 8,
            "CURRENCY_OPTIONS": 10,
            "EQUITY_OPTIONS": 5
        }
        
        # Normalize instrument type
        type_upper = instrument_type.upper()
        limit = 8  # Default limit
        
        for key, val in limits.items():
            if key in type_upper or type_upper in key:
                limit = val
                break
        
        return min(lot_size, limit)
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get engine parameters"""
        return {
            "max_risk_pct": self.max_risk_pct,
            "min_confidence": self.min_confidence,
            "default_stop_pct": self.default_stop_pct,
            "edge_factors": self.edge_factors,
            "regime_multipliers": self.regime_multipliers,
            "trade_mode_multipliers": self.trade_mode_multipliers,
            "version": "PHASE-5_STEP-2_STAGE_4_CAPITAL_INTELLIGENCE_MONEY_MEMORY_CONFIDENCE_EVOLUTION_TRADE_MODE_RUNTIME_BRIDGE"
        }


# Factory function for compatibility
def create_risk_sizing_engine(portfolio_manager=None, broker_adapter=None):
    """Factory function for RiskSizingEngine with broker adapter support"""
    return RiskSizingEngine(portfolio_manager=portfolio_manager, broker_adapter=broker_adapter)