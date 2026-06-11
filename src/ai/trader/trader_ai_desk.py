from typing import Dict, Any, List
from datetime import datetime

# =========================================================
# GROQ COGNITION
# =========================================================

from src.ai.cognition.groq_cognitive_layer import (
    groq_cognitive_layer
)

# =========================================================
# MASTER AI
# =========================================================

from src.ai.master.master_ai_governor import (
    master_ai_governor
)

# =========================================================
# GOVERNANCE
# =========================================================

from src.ai.governance.execution_governance_hub import (
    execution_governance_hub
)

from src.ai.governance.capital_engine import (
    capital_engine
)

from src.ai.governance.margin_engine import (
    margin_engine
)

from src.ai.governance.cost_model_engine import (
    cost_model_engine
)

from src.ai.governance.execution_audit_layer import (
    execution_audit_layer
)

# =========================================================
# POSITION SYSTEMS
# =========================================================

from src.ai.position.position_lifecycle_governor import (
    position_lifecycle_governor
)

# =========================================================
# OBSERVABILITY
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================


class TraderAIDesk:

    """
    =====================================================
    TRADER AI DESK
    =====================================================

    LIVE INTERACTIVE TRADING DESK

    Responsibilities:
    - trader ↔ AI interaction
    - cognitive explanations
    - governance visibility
    - capital transparency
    - margin transparency
    - execution visibility
    - live runtime desk
    - research interaction
    """

    def __init__(self):

        self.session_history = []

        self.active_mode = "TRADING"

        self.last_question = None

        self.last_response = None

        print(
            "🖥️ TraderAIDesk initialized"
        )

    # =====================================================
    # ASK DESK
    # =====================================================

    def ask(
        self,
        question: str
    ) -> Dict[str, Any]:

        try:

            self.last_question = question

            # =================================================
            # COMMAND ROUTING
            # =================================================

            question_lower = question.lower()

            # -------------------------------------------------
            # CAPITAL
            # -------------------------------------------------

            if "capital" in question_lower:

                return self._capital_report()

            # -------------------------------------------------
            # MARGIN
            # -------------------------------------------------

            if "margin" in question_lower:

                return self._margin_report()

            # -------------------------------------------------
            # POSITION
            # -------------------------------------------------

            if "position" in question_lower:

                return self._position_report()

            # -------------------------------------------------
            # RISK
            # -------------------------------------------------

            if "risk" in question_lower:

                return self._risk_report()

            # -------------------------------------------------
            # EXECUTION
            # -------------------------------------------------

            if "execution" in question_lower:

                return self._execution_report()

            # -------------------------------------------------
            # MASTER AI
            # -------------------------------------------------

            if "master ai" in question_lower:

                return self._master_ai_report()

            # -------------------------------------------------
            # MARKET
            # -------------------------------------------------

            if "market" in question_lower:

                return self._market_report()

            # =================================================
            # DEFAULT → GROQ
            # =================================================

            result = groq_cognitive_layer.ask_ai(
                trader_question=question
            )

            response = result.get(
                "response",
                "No response"
            )

            self._store_session(
                question,
                response
            )

            self.last_response = response

            return {

                "success": True,

                "source": "Groq",

                "response": response
            }

        except Exception as e:

            return {

                "success": False,

                "response": str(e)
            }

    # =====================================================
    # CAPITAL REPORT
    # =====================================================

    def _capital_report(self):

        snapshot = (
            capital_engine
            .get_capital_snapshot()
        )

        response = f"""

💰 CAPITAL STATUS

Total Capital:
₹{snapshot.get('total_capital')}

Available:
₹{snapshot.get('available_capital')}

Used:
₹{snapshot.get('used_capital')}

Realized PnL:
₹{snapshot.get('realized_pnl')}

Unrealized PnL:
₹{snapshot.get('unrealized_pnl')}

Daily Loss:
₹{snapshot.get('daily_loss')}
"""

        return self._response(
            "CapitalDesk",
            response
        )

    # =====================================================
    # MARGIN REPORT
    # =====================================================

    def _margin_report(self):

        snapshot = (
            margin_engine
            .get_margin_snapshot()
        )

        response = f"""

📊 MARGIN STATUS

Total Margin:
₹{snapshot.get('total_available_margin')}

Used Margin:
₹{snapshot.get('used_margin')}

Free Margin:
₹{snapshot.get('free_margin')}

Utilization:
{snapshot.get('margin_utilization_pct')}%
"""

        return self._response(
            "MarginDesk",
            response
        )

    # =====================================================
    # POSITION REPORT
    # =====================================================

    def _position_report(self):

        snapshot = (
            position_lifecycle_governor
            .get_lifecycle_snapshot()
        )

        response = f"""

📌 POSITION STATUS

Active Positions:
{snapshot.get('active_positions')}

Lifecycle Events:
{snapshot.get('history_count')}

Current States:
{list(snapshot.get('states', {}).keys())}
"""

        return self._response(
            "PositionDesk",
            response
        )

    # =====================================================
    # RISK REPORT
    # =====================================================

    def _risk_report(self):

        master = (
            master_ai_governor
            .get_master_snapshot()
        )

        state = master.get(
            "master_state",
            {}
        )

        response = f"""

⚠️ RISK STATUS

Market Posture:
{state.get('market_posture')}

Capital Posture:
{state.get('capital_posture')}

Risk Temperature:
{state.get('risk_temperature')}

Confidence:
{state.get('confidence')}%

Runtime Health:
{state.get('runtime_health')}
"""

        return self._response(
            "RiskDesk",
            response
        )

    # =====================================================
    # EXECUTION REPORT
    # =====================================================

    def _execution_report(self):

        report = (
            execution_audit_layer
            .get_execution_quality_report()
        )

        response = f"""

🧾 EXECUTION STATUS

Orders Sent:
{report.get('orders_sent')}

Orders Filled:
{report.get('orders_filled')}

Orders Rejected:
{report.get('orders_rejected')}

Fill Rate:
{report.get('fill_rate_pct')}%

Avg Slippage:
{report.get('avg_slippage')}
"""

        return self._response(
            "ExecutionDesk",
            response
        )

    # =====================================================
    # MASTER AI REPORT
    # =====================================================

    def _master_ai_report(self):

        snapshot = (
            master_ai_governor
            .explain_current_state()
        )

        response = f"""

🧠 MASTER AI STATUS

Mode:
{snapshot['master_state'].get('mode')}

Market Posture:
{snapshot['master_state'].get('market_posture')}

Risk Temperature:
{snapshot['master_state'].get('risk_temperature')}

Confidence:
{snapshot['master_state'].get('confidence')}%

Memory Entries:
{snapshot.get('memory_size')}
"""

        return self._response(
            "MasterAI",
            response
        )

    # =====================================================
    # MARKET REPORT
    # =====================================================

    def _market_report(self):

        result = (
            groq_cognitive_layer
            .generate_market_summary()
        )

        return {

            "success":
                result.get("success"),

            "source":
                "GroqMarketDesk",

            "response":
                result.get("response")
        }

    # =====================================================
    # STORE SESSION
    # =====================================================

    def _store_session(
        self,
        question,
        response
    ):

        self.session_history.append({

            "question":
                question,

            "response":
                response,

            "timestamp":
                self._timestamp()
        })

        if len(self.session_history) > 200:

            self.session_history = (
                self.session_history[-200:]
            )

    # =====================================================
    # RESPONSE
    # =====================================================

    def _response(
        self,
        source,
        response
    ):

        runtime_bridge.emit_ai_analysis(

            source="TraderDesk",

            category="TRADER_QUERY",

            message=source
        )

        self.last_response = response

        return {

            "success": True,

            "source": source,

            "response": response
        }

    # =====================================================
    # SESSION HISTORY
    # =====================================================

    def get_session_history(self):

        return self.session_history[-20:]

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_desk_snapshot(self):

        return {

            "mode":
                self.active_mode,

            "history_size":
                len(self.session_history),

            "last_question":
                self.last_question,

            "last_response":
                self.last_response
        }

    # =====================================================
    # TIMESTAMP
    # =====================================================

    def _timestamp(self):

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


# =========================================================
# GLOBAL SINGLETON
# =========================================================

trader_ai_desk = (
    TraderAIDesk()
)