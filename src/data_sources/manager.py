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
Data Source Manager - Uses factory to get fetchers
"""
from src\1 import DataFetcherFactory
from src\1 import IDataFetcher
from typing import Dict, List, Any
import concurrent.futures

class DataSourceManager:
    """Manages all data sources"""
    
    def __init__(self):
        self.factory = DataFetcherFactory()
    
    def fetch_from_source(self, source: str, identifier: str = None) -> Dict:
        """Fetch data from specific source"""
        fetcher = self.factory.get_fetcher(source)
        if fetcher:
            return fetcher.fetch(identifier)
        return {}
    
    def fetch_from_all_sources(self, identifier: str = None) -> Dict[str, Dict]:
        """Fetch data from all sources concurrently"""
        results = {}
        fetchers = self.factory.get_all_fetchers()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_source = {
                executor.submit(fetcher.fetch, identifier): source_name
                for source_name, fetcher in fetchers.items()
            }
            
            for future in concurrent.futures.as_completed(future_to_source):
                source_name = future_to_source[future]
                try:
                    data = future.result(timeout=10)
                    results[source_name] = data
                except Exception as e:
                    results[source_name] = {'error': str(e)}
        
        return results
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
