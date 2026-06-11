# -*- coding: utf-8 -*-
"""
Intelligent BSE (Bombay Stock Exchange) Data Fetcher
====================================================
Mock data generator and analyzer for market simulation.
"""

import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
import numpy as np
import math
import random
from datetime import datetime
from typing import Dict


class BSEFetcher:
    """Intelligent BSE Data Fetcher"""

    def __init__(self):
        self.version = "INTELLIGENT_BSE_v2.0"
        print("📊 Intelligent BSE Fetcher initialized")

    # ------------------------------------------------------------------
    def fetch_ohlcv(self, symbol: str, timeframe: str = "1h") -> Dict:
        """Generate intelligent mock BSE OHLCV data."""
        np.random.seed(hash(symbol) % 1000)
        n_points = 100

        # Base price & volatility selection
        s = symbol.lower()
        if "sensex" in s:
            base_price, volatility = 72000, 0.012
        elif "reliance" in s:
            base_price, volatility = 2850, 0.015
        elif "tata" in s:
            base_price, volatility = np.random.uniform(500, 3000), 0.014
        else:
            base_price, volatility = np.random.uniform(50, 3000), 0.016

        # Generate synthetic price series
        prices = [base_price]
        trend = np.random.choice([-0.0003, 0.0001, 0.0005])
        for i in range(1, n_points):
            if i % 24 == 0:  # market open gap
                gap = np.random.normal(0, volatility * 0.5)
                prices.append(prices[-1] * (1 + gap))
            else:
                change = trend + np.random.normal(0, volatility)
                prices.append(max(1, prices[-1] * (1 + change)))

        # Generate OHLCV
        opens, highs, lows, closes, volumes = [], [], [], [], []
        for i, price in enumerate(prices):
            if i == 0:
                open_price = price
            else:
                open_price = closes[-1] * np.random.uniform(0.998, 1.002)
            intraday_vol = volatility * np.random.uniform(0.8, 1.2)
            close_price = open_price * (1 + np.random.normal(0, intraday_vol))
            high_price = max(open_price, close_price) * (1 + abs(np.random.normal(0, intraday_vol * 0.5)))
            low_price = min(open_price, close_price) * (1 - abs(np.random.normal(0, intraday_vol * 0.5)))
            if high_price <= low_price:
                high_price = low_price * 1.001
            volume = int(np.random.uniform(5000, 500000))
            opens.append(open_price)
            highs.append(high_price)
            lows.append(low_price)
            closes.append(close_price)
            volumes.append(volume)

        return {
            "symbol": f"BSE:{symbol}",
            "timeframe": timeframe,
            "opens": opens,
            "highs": highs,
            "lows": lows,
            "closes": closes,
            "volumes": volumes,
            "timestamp": datetime.now().isoformat(),
            "exchange": "BSE",
            "source": "intelligent_mock",
            "metadata": {
                "data_points": n_points,
                "base_price": base_price,
                "volatility": volatility,
                "trend": trend,
                "generator": "intelligent_bse_fetcher",
            },
        }

    # ------------------------------------------------------------------
    def fetch_historical(self, symbol: str, days: int = 30) -> Dict:
        """Fetch daily mock data for N days."""
        return self.fetch_ohlcv(symbol, "1d")

    # ------------------------------------------------------------------
    def analyze(self, data: Dict) -> Dict:
        """
        Analyze market data and return an AI-generated trading signal.
        Uses simple linear regression on closing prices.
        """
        closes = np.array(data.get("closes", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}

        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

    # ------------------------------------------------------------------
    def predict(self, x: torch.Tensor):
        """Run dummy LSTM prediction."""
        self.eval()
        with torch.no_grad():
            return self.model(x)

    # ------------------------------------------------------------------
    def calculate_risk(self, capital: float, exposure: float) -> float:
        """Adaptive risk calculation."""
        base_risk = 0.02 * capital
        return round(base_risk * (1 + math.tanh(exposure / 100)), 2)
