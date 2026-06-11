import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
import os
from typing import Dict, Any, Optional
from loguru import logger

class LLMAdapter:
    """
    General-purpose adapter for integrating other LLMs (OpenAI, Anthropic, Local models, etc.)
    """

    def __init__(self, provider: str = "openai", api_key: Optional[str] = None):
        self.provider = provider.lower()
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.mock_mode = not bool(self.api_key)
        if self.mock_mode:
            logger.warning("⚠️  LLM API key missing. Running in mock mode.")

    def query(self, prompt: str) -> Dict[str, Any]:
        """Query external LLM and return structured response."""
        if self.mock_mode:
            return {
                "response": f"Mock response for: {prompt}",
                "confidence": 0.5
            }

        try:
            if self.provider == "openai":
                from openai import OpenAI
                client = OpenAI(api_key=self.api_key)
                completion = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a financial reasoning expert."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.4
                )
                return {
                    "response": completion.choices[0].message["content"],
                    "confidence": 0.9
                }
            else:
                logger.error(f"Unsupported provider: {self.provider}")
                return {"response": "Error: Unknown provider", "confidence": 0.0}
        except Exception as e:
            logger.error(f"[LLMAdapter] Query failed: {e}")
            return {"response": str(e), "confidence": 0.4}

    def health_check(self) -> bool:
        """Return True if LLM ready to query."""
        return not self.mock_mode

def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        import numpy as np
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

def predict(self, x):
        """
        Run prediction using LSTM model.
        """
        self.eval()
        import torch
        with torch.no_grad():
            return self.model(x)

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
