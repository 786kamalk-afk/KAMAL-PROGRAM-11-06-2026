import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
Factory Pattern - Creates all fetchers without circular dependencies
"""
import logging
from typing import Dict, Any, Optional
from src\1 import IDataFetcher
from src\1 import NSEFetcher
from src\1 import BSEFetcher
from src\1 import ScreenerFetcher
# ... other imports

logger = logging.getLogger(__name__)

class DataFetcherFactory:
    """Factory to create and manage all data fetchers"""
    
    _instance = None
    _fetchers = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize all fetchers lazily"""
        self._fetchers = {}
    
    def get_fetcher(self, source_name: str) -> Optional[IDataFetcher]:
        """Get fetcher by source name"""
        if source_name not in self._fetchers:
            self._create_fetcher(source_name)
        return self._fetchers.get(source_name)
    
    def _create_fetcher(self, source_name: str):
        """Create fetcher instance"""
        if source_name == 'nse':
            self._fetchers['nse'] = NSEFetcher()
        elif source_name == 'bse':
            self._fetchers['bse'] = BSEFetcher()
        elif source_name == 'screener':
            self._fetchers['screener'] = ScreenerFetcher()
        # ... add others
    
    def get_all_fetchers(self) -> Dict[str, IDataFetcher]:
        """Get all available fetchers"""
        sources = ['nse', 'bse', 'screener', 'moneycontrol', 
                   'economictimes', 'chittorgarh', 'gmp']
        
        for source in sources:
            if source not in self._fetchers:
                self.get_fetcher(source)
        
        return self._fetchers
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
