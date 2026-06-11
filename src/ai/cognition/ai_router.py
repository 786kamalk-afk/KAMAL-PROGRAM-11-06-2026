import os

from dotenv import load_dotenv

from groq import Groq

# =================================================
# LOAD ENV
# =================================================

load_dotenv()


class AIRouter:

    """
    Unified AI routing layer.
    """

    def __init__(self):

        self.default_provider = "groq"

        self.max_prompt_length = 4000

        # -------------------------------------------------
        # GROQ CLIENT
        # -------------------------------------------------

        self.groq_api_key = os.getenv(
            "GROQ_API_KEY"
        )

        self.groq_client = None

        if self.groq_api_key:

            self.groq_client = Groq(
                api_key=self.groq_api_key
            )

            print("🧠 Groq client initialized")

        else:

            print("⚠️ GROQ_API_KEY missing")

    # =================================================
    # MAIN ASK
    # =================================================

    def ask(self, prompt, provider=None):

        provider = provider or self.default_provider

        # -------------------------------------------------
        # AUTO FALLBACK
        # -------------------------------------------------

        if len(prompt) > self.max_prompt_length:

            print(
                "⚠️ Prompt too large → local fallback"
            )

            provider = "local"

        # -------------------------------------------------

        try:

            if provider == "groq":

                return self.ask_groq(prompt)

            elif provider == "local":

                return self.ask_local(prompt)

            else:

                return self.ask_local(prompt)

        except Exception as e:

            print(f"❌ AI Error: {e}")

            return self.ask_local(prompt)

    # =================================================
    # GROQ
    # =================================================

    def ask_groq(self, prompt):

        if not self.groq_client:

            return (
                "⚠️ Groq client unavailable"
            )

        completion = self.groq_client.chat.completions.create(

            model="llama3-70b-8192",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "Tu ek professional options trader AI hai. "
                        "Trader-style Hinglish me concise responses de."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.7,
            max_tokens=120
        )

        return (
            completion
            .choices[0]
            .message
            .content
        )

    # =================================================
    # LOCAL FALLBACK
    # =================================================

    def ask_local(self, prompt):

        return (
            "🧠 Local AI:\n"
            "Bhai abhi fallback mode me hu. "
            "Momentum stable lag raha hai 😈"
        )


# -------------------------------------------------
# GLOBAL SINGLETON
# -------------------------------------------------

ai = AIRouter()