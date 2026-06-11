# ===============================
# AI RUNTIME ROUTER (FINAL)
# ===============================

from src.runtime.ai_mode_governor import get_mode
from src.intelligence.context.context_builder import build_context
from src.intelligence.options.options_money_brain import OptionsMoneyBrain
from src.intelligence.core.trade_intelligence_orchestrator import TradeIntelligenceOrchestrator
from src.intelligence.live.live_trade_support_facade import LiveTradeSupportFacade
from src.runtime.groq_connector import ask as groq_ask
from src.runtime.chatgpt_connector import ask_live_discussion
from src.intelligence.trade_governor import sanitize_chatgpt_response
from src.intelligence.debug_imports import trace


# -------------------------------------------------
# MAIN ENTRY POINT (INDEX / OPTIONS / LIVE)
# -------------------------------------------------

def process_live_market_decision(
    symbol: str,
    market_data: dict,
    option_chain: list,
    user_query: str | None = None
) -> dict:
    """
    This is the ONLY live-market decision pipeline.
    Every intelligence module passes through here.
    """

    # 0️⃣ MODE
    mode = get_mode()
    trace("ROUTER", "Live market processing started", {"symbol": symbol, "mode": mode})

    # 1️⃣ CONTEXT BUILD (activates ~15 files)
    context = build_context(
        symbol=symbol,
        market_data=market_data,
        option_chain=option_chain,
        mode=mode
    )
    trace("CONTEXT", "Context built", context)

    # 2️⃣ OPTIONS MONEY BRAIN (IV, Theta, Crowd, No-Trade)
    options_brain = OptionsMoneyBrain(context)
    options_intel = options_brain.evaluate()
    trace("OPTIONS_BRAIN", "Options intelligence evaluated", options_intel)

    # 3️⃣ ORCHESTRATOR (DESK HEAD)
    orchestrator = TradeIntelligenceOrchestrator(
        context=context,
        options_intelligence=options_intel
    )
    decision_packet = orchestrator.decide()
    trace("ORCHESTRATOR", "Decision created", decision_packet)

    # 4️⃣ GROQ (FAST LIVE CONFIRMATION – NO STRATEGY CREATION)
    groq_note = None
    if decision_packet.get("verdict") in ("ALLOW", "CAUTION"):
        groq_note = groq_ask(
            prompt=orchestrator.build_groq_prompt(),
            timeout_ms=300
        )
        trace("GROQ", "Groq confirmation received", {"note": groq_note})

    # 5️⃣ LIVE FACADE (SAFETY + POSITION + SILENCE)
    live_facade = LiveTradeSupportFacade(
        context=context,
        decision_packet=decision_packet,
        groq_note=groq_note
    )
    execution_response = live_facade.process()
    trace("EXECUTION", "Execution facade response", execution_response)

    # 6️⃣ CHATGPT (PARALLEL, DISCUSSION ONLY)
    chatgpt_response = None
    if user_query:
        raw_text = ask_live_discussion(context=context, user_query=user_query)
        chatgpt_response = sanitize_chatgpt_response(raw_text)
        trace("CHATGPT", "Discussion response ready")

    # 7️⃣ FINAL RESPONSE
    return {
        "mode": mode,
        "context": context,
        "options_intelligence": options_intel,
        "decision": decision_packet,
        "groq_note": groq_note,
        "execution": execution_response,
        "chatgpt_discussion": chatgpt_response
    }
