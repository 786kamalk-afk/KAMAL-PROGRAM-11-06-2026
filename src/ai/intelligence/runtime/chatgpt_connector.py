# src/ai/intelligence/runtime/chatgpt_connector.py

import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT_LIVE = (
    "You are a market research and discussion assistant. "
    "You explain market context, risks, and patterns. "
    "You MUST NOT give trade instructions like buy, sell, "
    "entry, exit, stoploss, target, or quantity."
)

def ask_live_discussion(context: dict, user_query: str) -> str:
    """
    For live market discussions - only explains, no trade signals
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT_LIVE},
        {
            "role": "user",
            "content": f"""
Market Context:
{context}

User Question:
{user_query}
"""
        }
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.4,
    )

    return response.choices[0].message.content.strip()

def discuss_trade_deep(payload, session="pre_market"):
    """
    Deep reasoning / strategy discussion (not latency sensitive)
    
    Args:
        payload: Trade payload from ExecutionPayloadBuilder
        session: "pre_market", "live_market", or "post_market"
    
    Returns:
        Detailed trade discussion and analysis
    """
    prompt = f"""
You are an expert Indian F&O trader.

Session: {session}

Trade Proposal:
{payload}

Explain:
1. Why this structure
2. Why this expiry
3. Risk if market goes wrong
4. When NOT to take this trade
5. Alternative safer structure if confidence drops
"""

    messages = [
        {"role": "system", "content": "You are an expert Indian F&O trader with 15+ years experience."},
        {"role": "user", "content": prompt}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()

def ask(self, prompt: str) -> str:
    """
    General purpose ChatGPT query method
    """
    messages = [
        {"role": "system", "content": "You are an expert financial analyst."},
        {"role": "user", "content": prompt}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=0.5,
    )

    return response.choices[0].message.content.strip()

class ChatGPTConnector:
    """
    Main ChatGPT connector class
    """
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None
    
    def discuss_trade_deep(self, payload, session="pre_market"):
        """
        Deep reasoning / strategy discussion (not latency sensitive)
        """
        if not self.client:
            return "ChatGPT not configured. Set OPENAI_API_KEY environment variable."
        
        prompt = f"""
You are an expert Indian F&O trader.

Session: {session}

Trade Proposal:
{payload}

Explain:
1. Why this structure
2. Why this expiry
3. Risk if market goes wrong
4. When NOT to take this trade
5. Alternative safer structure if confidence drops
"""

        return self._ask(prompt)
    
    def ask_live_discussion(self, context: dict, user_query: str) -> str:
        """
        Live market discussion - explanations only, no trade signals
        """
        if not self.client:
            return "ChatGPT not configured."
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT_LIVE},
            {
                "role": "user",
                "content": f"""
Market Context:
{context}

User Question:
{user_query}
"""
            }
        ]

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.4,
        )

        return response.choices[0].message.content.strip()
    
    def _ask(self, prompt: str, temperature: float = 0.5) -> str:
        """
        Internal method to query ChatGPT
        """
        if not self.client:
            return "ChatGPT not configured."
        
        messages = [
            {"role": "system", "content": "You are an expert financial analyst."},
            {"role": "user", "content": prompt}
        ]

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=temperature,
        )

        return response.choices[0].message.content.strip()