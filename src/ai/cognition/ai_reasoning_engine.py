from src.ai.cognition.ai_router import ai

from src.ai.app.core.event_bus import (
    event_bus
)

from src.ai.app.core.events import (
    POSITION_OPENED,
    POSITION_UPDATED,
    POSITION_CLOSED
)

from src.ai.app.core.app_state import (
    app_state
)

from src.ai.app.core.system_logger import (
    system_logger
)


class AIReasoningEngine:

    """
    NEXT-ZEN AI COGNITIVE ENGINE

    Responsibilities:
    - Live trade cognition
    - AI reasoning generation
    - Trader-style Hinglish insights
    - Runtime narration
    - AI feed updates
    """

    def __init__(self):

        self.attach()

    # =================================================
    # ATTACH EVENTS
    # =================================================

    def attach(self):

        event_bus.subscribe(
            POSITION_OPENED,
            self.on_position_opened
        )

        event_bus.subscribe(
            POSITION_UPDATED,
            self.on_position_updated
        )

        event_bus.subscribe(
            POSITION_CLOSED,
            self.on_position_closed
        )

        # -------------------------------------------------

        system_logger.log(
            "AI",
            "AIReasoningEngine attached"
        )

    # =================================================
    # POSITION OPENED
    # =================================================

    def on_position_opened(self, data):

        symbol = data.get(
            "symbol",
            "UNKNOWN"
        )

        entry = data.get(
            "entry_price",
            0
        )

        qty = data.get(
            "quantity",
            0
        )

        strategy = data.get(
            "strategy",
            "UNKNOWN"
        )

        # -------------------------------------------------

        system_logger.log(
            "AI",
            f"Generating ENTRY cognition for {symbol}"
        )

        # -------------------------------------------------

        prompt = f"""
Tu ek elite professional options trader AI hai.

Nayi live position open hui hai.

Trade Details:

Symbol: {symbol}
Entry: {entry}
Quantity: {qty}
Strategy: {strategy}

Short trader-style Hinglish analysis de.

Rules:
- concise
- operator style
- no robotic tone
- practical market language
"""

        # -------------------------------------------------

        response = ai.ask(prompt)

        # -------------------------------------------------

        system_logger.log(
            "AI",
            f"ENTRY cognition generated for {symbol}"
        )

        # -------------------------------------------------

        app_state.add_ai_event(
            response
        )

    # =================================================
    # POSITION UPDATED
    # =================================================

    def on_position_updated(self, data):

        symbol = data.get(
            "symbol",
            "UNKNOWN"
        )

        pnl = data.get(
            "pnl",
            0
        )

        ltp = data.get(
            "current_price",
            0
        )

        # -------------------------------------------------

        system_logger.log(
            "AI",
            f"Live cognition update for {symbol}"
        )

        # -------------------------------------------------

        prompt = f"""
Tu ek professional options trader AI hai.

Live trade update:

Symbol: {symbol}
Current LTP: {ltp}
Live PnL: {pnl}

Trader-style Hinglish me bata:

- momentum strong hai?
- risk increasing hai?
- hold karna chahiye?
- weakness aa rahi hai?

Rules:
- concise
- natural trader language
- no chatbot style
"""

        # -------------------------------------------------

        response = ai.ask(prompt)

        # -------------------------------------------------

        system_logger.log(
            "AI",
            f"UPDATE cognition generated for {symbol}"
        )

        # -------------------------------------------------

        app_state.add_ai_event(
            response
        )

        # -------------------------------------------------
        # UPDATE POSITION AI REASON
        # -------------------------------------------------

        for position in app_state.active_positions:

            if position.get("symbol") == symbol:

                position["ai_reason"] = response

                break

    # =================================================
    # POSITION CLOSED
    # =================================================

    def on_position_closed(self, data):

        symbol = data.get(
            "symbol",
            "UNKNOWN"
        )

        pnl = data.get(
            "final_pnl",
            0
        )

        reason = data.get(
            "exit_reason",
            "UNKNOWN"
        )

        # -------------------------------------------------

        system_logger.log(
            "AI",
            f"Generating EXIT cognition for {symbol}"
        )

        # -------------------------------------------------

        prompt = f"""
Tu ek elite professional trader AI hai.

Position close ho gayi.

Trade Details:

Symbol: {symbol}
Final PnL: {pnl}
Exit Reason: {reason}

Short trader-style Hinglish explanation de.

Rules:
- practical
- concise
- operator style
"""

        # -------------------------------------------------

        response = ai.ask(prompt)

        # -------------------------------------------------

        system_logger.log(
            "AI",
            f"EXIT cognition generated for {symbol}"
        )

        # -------------------------------------------------

        app_state.add_ai_event(
            response
        )

    # =================================================
    # MANUAL MARKET ANALYSIS
    # =================================================

    def analyze_market(self, market_context):

        system_logger.log(
            "AI",
            "Running market analysis"
        )

        prompt = f"""
Tu ek elite options trader AI hai.

Current Market Context:

{market_context}

Trader-style Hinglish me bata:
- market mood
- trend strength
- option side dominance
- caution areas
"""

        response = ai.ask(prompt)

        app_state.add_ai_event(
            response
        )

        return response


# =================================================
# GLOBAL SINGLETON
# =================================================

ai_reasoning_engine = AIReasoningEngine()