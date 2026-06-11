from typing import Dict, Any, List
from datetime import datetime
import traceback
import requests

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


class GroqCognitiveLayer:

    """
    =====================================================
    GROQ COGNITIVE LAYER
    =====================================================

    Responsibilities:
    - trader interaction
    - market explanation
    - AI cognition narration
    - governance explanation
    - runtime interpretation
    - Hinglish market analysis
    - strategy discussion
    - trader desk experience
    """

    def __init__(self):

        self.enabled = True

        self.api_key = None

        self.model = "deepseek-r1-distill-llama-70b"

        self.base_url = (
            "https://api.groq.com/openai/v1/chat/completions"
        )

        # -------------------------------------------------

        self.chat_history = []

        self.last_response = None

        self.last_market_summary = None

        print(
            "🧠 GroqCognitiveLayer initialized"
        )

    # =====================================================
    # API KEY
    # =====================================================

    def configure_api_key(
        self,
        api_key: str
    ):

        self.api_key = api_key

        runtime_bridge.emit_ai_analysis(

            source="GroqLayer",

            category="GROQ",

            message="Groq API configured"
        )

    # =====================================================
    # ASK AI
    # =====================================================

    def ask_ai(
        self,
        trader_question: str,
        runtime_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:

        try:

            if not self.api_key:

                return {

                    "success": False,

                    "response":
                        "Groq API key configured nahi hai bhai."
                }

            # =================================================
            # BUILD CONTEXT
            # =================================================

            context = self._build_context(
                runtime_context
            )

            # =================================================
            # SYSTEM PROMPT
            # =================================================

            system_prompt = self._build_system_prompt()

            # =================================================
            # USER PROMPT
            # =================================================

            user_prompt = f"""

TRADER QUESTION:
{trader_question}

=================================================
LIVE RUNTIME CONTEXT
=================================================

{context}

=================================================
INSTRUCTIONS
=================================================

- Hinglish me answer do
- Institutional trader analyst ki tarah baat karo
- Market explain karo
- Confidence fake mat banao
- Short + useful + intelligent answer do
- Agar trader detail mange to deeply explain karo
"""

            # =================================================
            # REQUEST
            # =================================================

            response = requests.post(

                self.base_url,

                headers={

                    "Authorization":
                        f"Bearer {self.api_key}",

                    "Content-Type":
                        "application/json"
                },

                json={

                    "model": self.model,

                    "messages": [

                        {
                            "role": "system",

                            "content": system_prompt
                        },

                        {
                            "role": "user",

                            "content": user_prompt
                        }
                    ],

                    "temperature": 0.4,

                    "max_tokens": 700
                },

                timeout=30
            )

            # =================================================
            # RESPONSE
            # =================================================

            data = response.json()

            ai_response = (

                data["choices"][0]
                ["message"]["content"]

            )

            # =================================================
            # MEMORY
            # =================================================

            self.chat_history.append({

                "question":
                    trader_question,

                "response":
                    ai_response,

                "timestamp":
                    self._timestamp()
            })

            self.last_response = ai_response

            # =================================================
            # OBSERVABILITY
            # =================================================

            runtime_bridge.emit_ai_analysis(

                source="GroqLayer",

                category="COGNITION",

                message=(
                    f"Trader asked: "
                    f"{trader_question}"
                )
            )

            # =================================================

            return {

                "success": True,

                "response": ai_response
            }

        except Exception as e:

            traceback.print_exc()

            return {

                "success": False,

                "response": str(e)
            }

    # =====================================================
    # MARKET SUMMARY
    # =====================================================

    def generate_market_summary(self):

        try:

            context = self._build_context()

            question = (
                "Current market ko deeply explain karo."
            )

            result = self.ask_ai(

                trader_question=question,

                runtime_context=context
            )

            if result.get("success"):

                self.last_market_summary = (
                    result["response"]
                )

            return result

        except Exception as e:

            return {

                "success": False,

                "response": str(e)
            }

    # =====================================================
    # BUILD CONTEXT
    # =====================================================

    def _build_context(
        self,
        runtime_context=None
    ):

        try:

            master_snapshot = (
                master_ai_governor
                .get_master_snapshot()
            )

            governance_snapshot = (
                execution_governance_hub
                .get_governance_snapshot()
            )

            capital_snapshot = (
                capital_engine
                .get_capital_snapshot()
            )

            margin_snapshot = (
                margin_engine
                .get_margin_snapshot()
            )

            cost_snapshot = (
                cost_model_engine
                .get_cost_model_snapshot()
            )

            lifecycle_snapshot = (
                position_lifecycle_governor
                .get_lifecycle_snapshot()
            )

            context = {

                "master_ai":
                    master_snapshot,

                "governance":
                    governance_snapshot,

                "capital":
                    capital_snapshot,

                "margin":
                    margin_snapshot,

                "cost_model":
                    cost_snapshot,

                "positions":
                    lifecycle_snapshot,

                "extra_context":
                    runtime_context
            }

            return str(context)

        except Exception as e:

            return str(e)

    # =====================================================
    # SYSTEM PROMPT
    # =====================================================

    def _build_system_prompt(self):

        return """

You are the cognitive intelligence layer of an institutional-grade AI trading system.

You are:
- NOT a chatbot
- NOT an execution engine
- NOT allowed to directly place trades

You ARE:
- market analyst
- cognitive reasoning layer
- risk interpreter
- strategy discussion partner
- trader desk intelligence

CRITICAL RULES:

- Speak in natural Hinglish
- Sound like an experienced trader analyst
- Explain reasoning clearly
- Never fake confidence
- Never hallucinate broker states
- Never promise profits
- Never bypass governance
- Never say generic AI phrases

Your job:
- explain runtime state
- explain risk
- explain why trades blocked
- explain market posture
- explain capital usage
- explain confidence
- explain strategy behavior
"""

    # =====================================================
    # CHAT HISTORY
    # =====================================================

    def get_chat_history(self):

        return self.chat_history[-20:]

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_cognitive_snapshot(self):

        return {

            "enabled":
                self.enabled,

            "model":
                self.model,

            "history_size":
                len(self.chat_history),

            "last_response":
                self.last_response,

            "last_market_summary":
                self.last_market_summary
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

groq_cognitive_layer = (
    GroqCognitiveLayer()
)