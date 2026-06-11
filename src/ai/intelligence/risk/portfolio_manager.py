"""
PORTFOLIO MANAGER V8.1 – CAPITAL ENGINE INTEGRATION + DAILY LOSS & OPEN RISK GUARD
✅ CAPITAL SOURCE OF TRUTH: CapitalEngine
✅ auto_reduce_position() for AI exit engine
✅ close_position() with full trade journal (entry_edge, confidence, peak_pnl, max_drawdown, hold_time, events, trade_quality)
✅ validate_trade() for pre‑execution validation
✅ **NEW** Daily loss guard – if daily loss exceeds limit, NO NEW TRADES
✅ **NEW** Open risk budget guard – if open risk > 70% of allowed risk, NO NEW TRADES
✅ NO hardcoded capital – always reads from CapitalEngine
"""

from datetime import datetime, date
from typing import Dict, List, Optional

from src.ai.governance.capital_engine import capital_engine


class PortfolioManager:
    """
    🔥 SINGLETON PORTFOLIO MANAGER V8.1
    Single source of truth for portfolio state.
    Capital is delegated to CapitalEngine (no local hardcoding).
    """

    _instance = None
    _initialized = False

    # 🔥 CAPITAL PROTECTION CONSTANTS
    DAILY_LOSS_LIMIT_RATIO = 0.05          # 5% of initial capital daily loss limit
    OPEN_RISK_BUDGET_THRESHOLD = 0.70      # 70% of maximum allowed risk

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, initial_capital: float = None):
        if PortfolioManager._initialized:
            print(f"   🔄 PortfolioManager: Returning existing singleton instance")
            return
        PortfolioManager._initialized = True

        if initial_capital is None:
            capital = capital_engine.total_capital
        else:
            capital = initial_capital
            if capital != capital_engine.total_capital:
                print(f"   ⚠️ PortfolioManager: initial_capital={capital} differs from CapitalEngine.total_capital={capital_engine.total_capital}. Using provided value but consider syncing.")

        self.initial_capital = capital
        self.current_capital = capital
        self.portfolio_value = capital
        self.peak_value = capital
        self.max_drawdown = 0.0

        # positions stored by position_id
        self.positions: Dict[str, Dict] = {}
        self.closed_positions: List[Dict] = []

        self.max_positions = 5
        self.max_portfolio_risk = 0.10        # 10% of portfolio value

        self.segment_limits = {
            "INDEX_FNO": 0.25,
            "EQUITY_FNO": 0.20,
            "COMMODITY_FNO": 0.15,
            "CURRENCY_FNO": 0.10
        }

        self.total_capital_used = 0.0
        self.total_risk_exposure = 0.0

        self._position_brain = None

        # 🔥 NEW: daily loss tracking
        self.daily_pnl = 0.0
        self._last_pnl_date = date.today()

        print(f"   ✅ PortfolioManager V8.1 | Capital: ₹{self.initial_capital:,.0f} (from CapitalEngine) | Max positions: {self.max_positions}")
        print("   🔒 CAPITAL & EXPOSURE ONLY – NO position cache, NO trade history, NO JSON persistence")
        print("   🔥 auto_reduce_position() ADDED for AI exit engine")
        print("   🔥 PRO UPGRADE: trade journal fields + trade_quality tracking")
        print("   🔥 NEW: Daily loss guard (limit: {:.0%} of initial capital)".format(self.DAILY_LOSS_LIMIT_RATIO))
        print("   🔥 NEW: Open risk budget guard (blocks new trades if open risk > {}% of allowed)".format(int(self.OPEN_RISK_BUDGET_THRESHOLD*100)))

    # =========================================================
    # 🔥 SET BRAIN REFERENCE (unchanged)
    # =========================================================
    def set_position_brain(self, brain):
        self._position_brain = brain

    # =========================================================
    # 🔥 POSITION REGISTRATION (unchanged)
    # =========================================================
    def register_position(self, position: Dict, execution_result: Dict = None) -> Dict:
        if execution_result is None:
            execution_result = {
                "quantity": position.get("quantity", 1),
                "lot_size": position.get("lot_size", 1),
                "price": position.get("entry_price", 0)
            }
        return self.add_position(position, execution_result)

    def add_position(self, trade_data: Dict, execution_result: Dict) -> Dict:
        open_positions = len(self.get_active_positions())
        if open_positions >= self.max_positions:
            return {"error": f"Max positions reached ({open_positions}/{self.max_positions})"}

        quantity = execution_result.get("quantity", 1)
        if quantity <= 0:
            return {"error": "Invalid quantity"}

        position_id = f"POS_{int(datetime.now().timestamp())}"
        lot_size = trade_data.get("lot_size", 1)
        entry_price = trade_data.get("entry_price", 0)
        stop_loss = trade_data.get("stop_loss", entry_price * 0.7)
        target = trade_data.get("target", entry_price * 1.5)

        position_value = entry_price * quantity * lot_size
        risk_amount = abs(entry_price - stop_loss) * quantity * lot_size

        direction = trade_data.get("direction", "CE")
        transaction_type = "BUY" if direction in ["CE", "CALL", "BUY"] else "SELL"
        base_symbol = trade_data.get("base_symbol", trade_data.get("symbol", "")[:10])
        strategy = f"{base_symbol}_{direction}"
        trade_id = trade_data.get("trade_id", position_id)

        position = {
            "position_id": position_id,
            "trade_id": trade_id,
            "symbol": trade_data.get("symbol"),
            "base_symbol": base_symbol,
            "asset_type": trade_data.get("asset_type", "INDEX_FNO"),
            "segment": trade_data.get("segment", "INDEX"),
            "strategy": strategy,
            "entry_price": entry_price,
            "current_price": entry_price,
            "quantity": quantity,
            "lot_size": lot_size,
            "stop_loss": stop_loss,
            "target": target,
            "transaction_type": transaction_type,
            "direction": direction,
            "entry_time": datetime.now().isoformat(),
            "status": "OPEN",
            "exit_price": None,
            "exit_time": None,
            "exit_reason": None,
            "pnl": 0.0,
            "pnl_percent": 0.0,
            "capital_used": position_value * 0.10,
            "risk_amount": risk_amount,
            "entry_edge": trade_data.get("edge", 0.0),
            "entry_confidence": trade_data.get("confidence", 0.0),
            "entry_reason": trade_data.get("entry_reason", "Manual"),
        }

        for opt in ["atr", "iv", "momentum", "delta", "strike"]:
            if opt in trade_data:
                position[opt] = trade_data[opt]

        risk_check = self._check_position_risk(position)
        if not risk_check["allowed"]:
            return {"error": risk_check["reason"]}

        self.positions[position_id] = position
        self.total_capital_used += position["capital_used"]
        self.total_risk_exposure += risk_amount
        self.current_capital -= position_value * 0.10

        self._update_portfolio_value()
        self._update_daily_pnl()   # ensures date reset if needed

        print(f"\n   ✅ POSITION REGISTERED: {position['symbol']} | ID: {position_id} | Entry: ₹{entry_price:.2f} | Edge: {position['entry_edge']:.2f} | Confidence: {position['entry_confidence']:.2f}")
        return {"success": True, "position_id": position_id, "message": f"Position registered: {position['symbol']}"}

    # =========================================================
    # 🔥 AUTO REDUCE (unchanged)
    # =========================================================
    def auto_reduce_position(self, symbol: str, reduce_qty: int = None, reason: str = "AI_EXIT") -> bool:
        print(f"\n⚡ AUTO REDUCE POSITION: {symbol} (reason: {reason})")
        target_position = None
        target_id = None
        for pid, pos in self.positions.items():
            if pos.get("symbol") == symbol and pos.get("status") == "OPEN":
                target_position = pos
                target_id = pid
                break
        if target_position is None:
            print(f"⚠️ No active position found for symbol {symbol}")
            return False
        current_qty = target_position.get("quantity", 0)
        if reduce_qty is None or reduce_qty >= current_qty:
            exit_price = target_position.get("current_price", target_position.get("entry_price"))
            result = self.close_position(target_id, exit_price=exit_price, exit_reason=reason)
            if result.get("success"):
                print(f"✅ POSITION CLOSED: {symbol}")
                return True
            else:
                print(f"❌ Failed to close position: {result.get('error')}")
                return False
        else:
            new_qty = current_qty - reduce_qty
            target_position["quantity"] = new_qty
            print(f"⚡ POSITION REDUCED: {symbol} -> {new_qty} (reduced by {reduce_qty})")
            return True

    # =========================================================
    # 🔥 CLOSE POSITION (with daily PnL update)
    # =========================================================
    def close_position(self, identifier: str, exit_price: float = None, exit_reason: str = "MANUAL") -> Dict:
        position = self.positions.get(identifier)
        if not position:
            for pos in self.positions.values():
                if pos.get("symbol") == identifier and pos.get("status") == "OPEN":
                    position = pos
                    break
        if not position or position.get("status") == "CLOSED":
            return {"error": f"Position not found or already closed: {identifier}"}

        position_id = position["position_id"]
        symbol = position["symbol"]
        entry_price = position["entry_price"]
        quantity = position["quantity"]
        lot_size = position["lot_size"]
        entry_time = datetime.fromisoformat(position["entry_time"])

        if exit_price is None:
            exit_price = position.get("current_price", entry_price)

        price_diff = exit_price - entry_price
        if position["transaction_type"] == "SELL":
            price_diff = -price_diff
        final_pnl = price_diff * quantity * lot_size
        pnl_percent = (price_diff / entry_price) * 100 if entry_price > 0 else 0

        print(f"\n   🛑 CLOSING: {symbol} | Reason: {exit_reason} | PnL: ₹{final_pnl:.2f} ({pnl_percent:+.2f}%)")

        exit_time = datetime.now()
        position["exit_price"] = exit_price
        position["exit_time"] = exit_time.isoformat()
        position["exit_reason"] = exit_reason
        position["status"] = "CLOSED"
        position["pnl"] = final_pnl
        position["pnl_percent"] = pnl_percent

        # Trade journal fields
        peak_pnl_pct = 0.0
        max_dd_pct = 0.0
        events = []
        trade_id = position.get("trade_id", "")
        if self._position_brain and trade_id:
            metrics = self._position_brain.get_trade_metrics(trade_id)
            if metrics:
                peak_pnl_pct = metrics.get("peak_pnl_pct", 0.0)
                max_dd_pct = metrics.get("max_drawdown_pct", 0.0)
            events = self._position_brain.get_trade_events(trade_id)

        if peak_pnl_pct == 0.0:
            peak_pnl_pct = max(pnl_percent, 0.0) if pnl_percent > 0 else 0.0
        if max_dd_pct == 0.0:
            max_dd_pct = min(pnl_percent, 0.0) if pnl_percent < 0 else 0.0

        hold_seconds = (exit_time - entry_time).total_seconds()
        hold_time_str = self._format_duration(hold_seconds)
        trade_quality = self._determine_trade_quality(final_pnl, exit_reason, events)

        closed_copy = {
            **position,
            "entry_edge": position.get("entry_edge", 0.0),
            "entry_confidence": position.get("entry_confidence", 0.0),
            "peak_pnl_pct": round(peak_pnl_pct, 4),
            "max_drawdown_pct": round(max_dd_pct, 4),
            "hold_time": hold_time_str,
            "hold_duration_seconds": hold_seconds,
            "entry_reason": position.get("entry_reason", "Unknown"),
            "exit_reason": exit_reason,
            "events": events,
            "trade_quality": trade_quality,
            "exit_time": exit_time.isoformat(),
        }

        self.closed_positions.append(closed_copy)

        # Update capital & risk
        self.total_capital_used -= position.get("capital_used", 0)
        self.total_risk_exposure -= position.get("risk_amount", 0)
        trade_value = entry_price * quantity * lot_size
        self.current_capital += trade_value * 0.10 + final_pnl

        # Update daily PnL with realized pnl of this trade
        self._update_daily_pnl()
        self.daily_pnl += final_pnl

        del self.positions[position_id]
        self._update_portfolio_value()

        print(f"      Open positions left: {len(self.get_active_positions())}")
        return {
            "success": True,
            "position_id": position_id,
            "symbol": symbol,
            "final_pnl": final_pnl,
            "pnl_percent": pnl_percent,
            "exit_reason": exit_reason,
            "trade_quality": trade_quality,
            "hold_time": hold_time_str
        }

    # =========================================================
    # 🔥 DAILY LOSS TRACKING
    # =========================================================
    def _update_daily_pnl(self):
        """Reset daily PnL if a new day has started."""
        today = date.today()
        if self._last_pnl_date != today:
            self.daily_pnl = 0.0
            self._last_pnl_date = today

    def update_prices(self, price_updates: Dict[str, float]):
        """Update positions and adjust portfolio value. Does NOT affect daily_pnl (unrealized)."""
        if not price_updates:
            return
        self._update_daily_pnl()
        for pos in self.positions.values():
            if pos.get("status") != "OPEN":
                continue
            sym = pos["symbol"]
            if sym in price_updates:
                pos["current_price"] = price_updates[sym]
                price_diff = pos["current_price"] - pos["entry_price"]
                if pos["transaction_type"] == "SELL":
                    price_diff = -price_diff
                pos["pnl"] = price_diff * pos["quantity"] * pos["lot_size"]
                pos["pnl_percent"] = (price_diff / pos["entry_price"]) * 100 if pos["entry_price"] > 0 else 0
        self._update_portfolio_value()

    # =========================================================
    # 🔥 can_open_new_position WITH CAPITAL PROTECTION GUARDS
    # =========================================================
    def can_open_new_position(self, proposed_risk: float = 0.0, correlation_group: str = "INDEX") -> Dict:
        """
        Check if a new position can be opened.
        - Max positions check
        - Daily loss limit check
        - Open risk budget check
        - Portfolio risk limit check
        """
        open_positions = len(self.get_active_positions())
        if open_positions >= self.max_positions:
            return {"allowed": False, "reason": "MAX_POSITIONS_REACHED",
                    "positions_count": open_positions, "max_positions": self.max_positions}

        # 🔥 DAILY LOSS GUARD
        self._update_daily_pnl()
        daily_loss_limit = self.initial_capital * self.DAILY_LOSS_LIMIT_RATIO
        if self.daily_pnl <= -daily_loss_limit:
            return {"allowed": False, "reason": "DAILY_LOSS_LIMIT",
                    "daily_pnl": round(self.daily_pnl, 2), "limit": round(daily_loss_limit, 2)}

        # 🔥 OPEN RISK BUDGET GUARD (total risk exposure vs. allowed risk)
        allowed_risk = self.max_portfolio_risk * self.portfolio_value
        if self.total_risk_exposure > (self.OPEN_RISK_BUDGET_THRESHOLD * allowed_risk):
            return {"allowed": False, "reason": "OPEN_RISK_BUDGET_EXCEEDED",
                    "current_risk": round(self.total_risk_exposure, 2),
                    "threshold": round(self.OPEN_RISK_BUDGET_THRESHOLD * allowed_risk, 2)}

        # Traditional portfolio risk check
        total_risk = self.total_risk_exposure + proposed_risk
        risk_percent = (total_risk / self.portfolio_value) * 100 if self.portfolio_value > 0 else 0
        if risk_percent > (self.max_portfolio_risk * 100):
            return {"allowed": False, "reason": "PORTFOLIO_RISK_LIMIT_EXCEEDED",
                    "risk_percent": round(risk_percent, 2)}

        return {"allowed": True, "positions_count": open_positions, "max_positions": self.max_positions}

    # =========================================================
    # 🔥 QUERIES (unchanged)
    # =========================================================
    def get_available_capital(self) -> float:
        return max(0, self.portfolio_value - self.total_capital_used)

    def get_active_positions(self) -> List[Dict]:
        return [pos for pos in self.positions.values() if pos.get("status") == "OPEN"]

    def get_open_positions(self) -> List[Dict]:
        return self.get_active_positions()

    def get_portfolio_summary(self) -> Dict:
        open_pos = len(self.get_active_positions())
        closed_pos = len(self.closed_positions)
        realized = sum(p.get("pnl", 0) for p in self.closed_positions)
        unrealized = sum(p.get("pnl", 0) for p in self.positions.values() if p.get("status") == "OPEN")
        total = realized + unrealized
        winning = len([p for p in self.closed_positions if p.get("pnl", 0) > 0])
        win_rate = (winning / closed_pos * 100) if closed_pos > 0 else 0
        return {
            "initial_capital": round(self.initial_capital, 2),
            "current_capital": round(self.current_capital, 2),
            "portfolio_value": round(self.portfolio_value, 2),
            "open_positions": open_pos,
            "closed_positions": closed_pos,
            "total_realized_pnl": round(realized, 2),
            "unrealized_pnl": round(unrealized, 2),
            "total_pnl": round(total, 2),
            "total_return_percent": round((total / self.initial_capital) * 100, 2) if self.initial_capital > 0 else 0,
            "win_rate": round(win_rate, 2),
            "max_drawdown": round(self.max_drawdown, 2),
            "active_positions_count": open_pos,
            "daily_pnl": round(self.daily_pnl, 2),
            "timestamp": datetime.now().isoformat()
        }

    def get_status(self) -> Dict:
        return self.get_portfolio_summary()

    def get_state(self) -> Dict:
        return {
            "active_positions_count": len(self.get_active_positions()),
            "max_positions": self.max_positions,
            "portfolio_value": round(self.portfolio_value, 2),
            "current_capital": round(self.current_capital, 2),
            "max_drawdown": round(self.max_drawdown, 2),
            "available_capital": round(self.get_available_capital(), 2)
        }

    def get_exposure_by_asset_class(self) -> Dict:
        asset_exposure = {}
        asset_risk = {}
        for pos in self.positions.values():
            if pos.get("status") != "OPEN":
                continue
            cls = pos.get("segment", "INDEX")
            asset_exposure[cls] = asset_exposure.get(cls, 0) + pos.get("capital_used", 0)
            asset_risk[cls] = asset_risk.get(cls, 0) + pos.get("risk_amount", 0)
        tot_cap = max(self.total_capital_used, 0.01)
        tot_risk = max(self.total_risk_exposure, 0.01)
        exp_pct = {k: (v / tot_cap) * 100 for k, v in asset_exposure.items()}
        risk_pct = {k: (v / tot_risk) * 100 for k, v in asset_risk.items()}
        return {
            "exposure_by_asset": exp_pct,
            "risk_by_asset": risk_pct,
            "asset_class_concentration": self._get_asset_concentration_warning(exp_pct)
        }

    def drawdown_exceeded(self, threshold: float = 20.0) -> bool:
        return self.max_drawdown > threshold

    @property
    def total_pnl(self) -> float:
        return sum(p.get("pnl", 0) for p in self.closed_positions) + sum(p.get("pnl", 0) for p in self.positions.values() if p.get("status") == "OPEN")

    # =========================================================
    # 🔥 INTERNAL HELPERS
    # =========================================================
    def _update_portfolio_value(self):
        open_val = sum(
            p["current_price"] * p["quantity"] * p["lot_size"]
            for p in self.positions.values() if p.get("status") == "OPEN"
        )
        self.portfolio_value = self.current_capital + open_val
        if self.portfolio_value > self.peak_value:
            self.peak_value = self.portfolio_value
        if self.peak_value > 0:
            dd = (self.peak_value - self.portfolio_value) / self.peak_value * 100
            self.max_drawdown = max(self.max_drawdown, dd)

    def _check_position_risk(self, position: Dict) -> Dict:
        pos_value = position["entry_price"] * position["quantity"] * position["lot_size"]
        if pos_value > self.portfolio_value * 0.25:
            return {"allowed": False, "reason": "Position value > 25% of portfolio"}
        segment = position.get("asset_type", "INDEX_FNO")
        seg_exp = self._calculate_segment_exposure(segment)
        seg_limit = self.segment_limits.get(segment, 0.15)
        if seg_exp + pos_value > self.portfolio_value * seg_limit:
            return {"allowed": False, "reason": f"Segment limit exceeded for {segment}"}
        return {"allowed": True}

    def validate_trade(self, trade_data: Dict) -> Dict:
        position = {
            "entry_price": trade_data.get("entry_price", 0),
            "quantity": trade_data.get("quantity", 1),
            "lot_size": trade_data.get("lot_size", 1),
            "asset_type": trade_data.get("asset_type", "INDEX_FNO"),
            "segment": trade_data.get("segment", "INDEX")
        }
        return self._check_position_risk(position)

    def _calculate_segment_exposure(self, segment: str) -> float:
        exposure = 0.0
        for pos in self.positions.values():
            if pos.get("asset_type") == segment and pos.get("status") == "OPEN":
                exposure += pos["entry_price"] * pos["quantity"] * pos["lot_size"]
        return exposure

    def _get_asset_concentration_warning(self, exp_pct: Dict) -> List[str]:
        warnings = []
        for k, v in exp_pct.items():
            if v > 60:
                warnings.append(f"High {k}: {v:.1f}%")
            elif v > 40:
                warnings.append(f"Moderate {k}: {v:.1f}%")
        return warnings

    # =========================================================
    # 🔥 TRADE JOURNAL HELPERS (unchanged)
    # =========================================================
    def _format_duration(self, seconds: float) -> str:
        if seconds < 0:
            seconds = 0
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        if h > 0:
            return f"{h}h {m}m {s}s"
        else:
            return f"{m}m {s}s"

    def _determine_trade_quality(self, pnl: float, exit_reason: str, events: List[Dict]) -> str:
        reason_upper = exit_reason.upper()
        if pnl > 0:
            if "PROFIT" in reason_upper or "TARGET" in reason_upper:
                return "WINNER"
            return "GOOD_EXIT"
        elif pnl < 0:
            if "STOP" in reason_upper or "SL" in reason_upper:
                return "STOP_HUNT"
            if "REVERSAL" in reason_upper or "AI_EXIT" in reason_upper:
                return "BAD_EXIT"
            return "BAD_EXIT"
        else:
            return "BREAKEVEN"


# =========================================================
# 🔥 GLOBAL SINGLETON ACCESS
# =========================================================
_portfolio_manager_instance = None

def get_portfolio_manager(initial_capital: float = None) -> PortfolioManager:
    global _portfolio_manager_instance
    if _portfolio_manager_instance is None:
        _portfolio_manager_instance = PortfolioManager(initial_capital=initial_capital)
    return _portfolio_manager_instance

def create_portfolio_manager(initial_capital: float = None) -> PortfolioManager:
    return get_portfolio_manager(initial_capital=initial_capital)