import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import math
import random

# -*- coding: utf-8 -*-
"""
Common interfaces - No dependencies on implementations
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime

class IDataFetcher(ABC):
    """Interface for all data fetchers"""
    
    @abstractmethod
    def fetch(self, identifier: str = None) -> Dict:
        """Fetch data from source"""
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Get source name"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if source is available"""
        pass

class ICacheable(ABC):
    """Interface for cacheable fetchers"""
    
    @abstractmethod
    def get_cache_key(self, identifier: str) -> str:
        """Get cache key"""
        pass
    
    @abstractmethod
    def get_cache_ttl(self) -> int:
        """Get cache TTL in seconds"""
        pass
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
