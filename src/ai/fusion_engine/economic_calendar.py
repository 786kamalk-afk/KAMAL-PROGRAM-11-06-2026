import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import math
import random

# -*- coding: utf-8 -*-
"""
Economic calendar integration
"""
import pandas as pd
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
from bs4 import BeautifulSoup
import json

logger = logging.getLogger(__name__)

class EconomicCalendar:
    """Economic calendar data fetcher and analyzer"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.events = {}
        self.impact_levels = {
            'high': ['NFP', 'CPI', 'GDP', 'FOMC', 'Interest Rate'],
            'medium': ['Retail Sales', 'PMI', 'Unemployment', 'Housing Starts'],
            'low': ['Consumer Confidence', 'Business Inventories', 'Trade Balance']
        }
    
    def fetch_events(self, country: str = 'US', 
                    days_ahead: int = 7) -> pd.DataFrame:
        """Fetch economic calendar events"""
        events = []
        
        try:
            # Try multiple sources
            sources = [
                self._fetch_from_fxstreet,
                self._fetch_from_investing,
                self._fetch_from_forexfactory
            ]
            
            for source in sources:
                try:
                    source_events = source(country, days_ahead)
                    if source_events:
                        events.extend(source_events)
                        break  # Use first successful source
                except Exception as e:
                    logger.debug(f"Failed to fetch from {source.__name__}: {e}")
                    continue
            
            if events:
                df = pd.DataFrame(events)
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date')
                
                # Calculate impact score
                df['impact_score'] = df.apply(self._calculate_impact_score, axis=1)
                
                # Store in cache
                cache_key = f"{country}_{datetime.now().date()}"
                self.events[cache_key] = df
                
                return df
            
        except Exception as e:
            logger.error(f"Error fetching economic events: {e}")
        
        return pd.DataFrame()
    
    def _fetch_from_fxstreet(self, country: str, days_ahead: int) -> List[Dict]:
        """Fetch from FXStreet"""
        events = []
        
        url = f"https://www.fxstreet.com/economic-calendar"
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Parse events (simplified - actual parsing would be more complex)
                event_elements = soup.find_all('div', class_='economic-calendar__event')
                
                for element in event_elements[:20]:  # Limit to 20 events
                    try:
                        event = {
                            'date': self._parse_date(element),
                            'country': self._parse_country(element),
                            'event': self._parse_event_name(element),
                            'previous': self._parse_previous(element),
                            'forecast': self._parse_forecast(element),
                            'actual': self._parse_actual(element),
                            'impact': self._parse_impact(element),
                            'source': 'fxstreet'
                        }
                        events.append(event)
                    except:
                        continue
                
        except Exception as e:
            logger.error(f"FXStreet fetch error: {e}")
        
        return events
    
    def _fetch_from_investing(self, country: str, days_ahead: int) -> List[Dict]:
        """Fetch from Investing.com"""
        # Similar implementation for Investing.com
        return []
    
    def _fetch_from_forexfactory(self, country: str, days_ahead: int) -> List[Dict]:
        """Fetch from ForexFactory"""
        # Similar implementation for ForexFactory
        return []
    
    def _parse_date(self, element) -> str:
        """Parse date from element"""
        # Implementation depends on source HTML structure
        return datetime.now().strftime('%Y-%m-%d')
    
    def _parse_country(self, element) -> str:
        """Parse country from element"""
        return 'US'
    
    def _parse_event_name(self, element) -> str:
        """Parse event name from element"""
        return 'Economic Event'
    
    def _parse_previous(self, element) -> float:
        """Parse previous value"""
        return 0.0
    
    def _parse_forecast(self, element) -> float:
        """Parse forecast value"""
        return 0.0
    
    def _parse_actual(self, element) -> float:
        """Parse actual value"""
        return 0.0
    
    def _parse_impact(self, element) -> str:
        """Parse impact level"""
        return 'medium'
    
    def _calculate_impact_score(self, row) -> float:
        """Calculate impact score for event"""
        impact_map = {'high': 1.0, 'medium': 0.5, 'low': 0.2}
        base_score = impact_map.get(row.get('impact', 'low'), 0.1)
        
        # Adjust based on deviation from forecast
        if 'actual' in row and 'forecast' in row:
            try:
                actual = float(row['actual'])
                forecast = float(row['forecast'])
                if forecast != 0:
                    deviation = abs(actual - forecast) / abs(forecast)
                    # Higher deviation increases impact
                    base_score *= (1 + min(deviation, 2))  # Cap at 3x
            except:
                pass
        
        return min(base_score, 1.0)
    
    def get_market_impact(self, symbol: str, event_date: datetime) -> float:
        """Estimate market impact of economic events on symbol"""
        # Load events if not cached
        cache_key = f"US_{event_date.date()}"
        if cache_key not in self.events:
            self.fetch_events('US', 1)
        
        if cache_key in self.events:
            events = self.events[cache_key]
            if not events.empty:
                # Filter events for the specific date
                date_events = events[events['date'].dt.date == event_date.date()]
                
                if not date_events.empty:
                    # Calculate total impact score
                    total_impact = date_events['impact_score'].sum()
                    
                    # Adjust based on symbol type
                    if 'BANK' in symbol or 'FIN' in symbol:
                        # Financial stocks more sensitive to economic events
                        total_impact *= 1.5
                    
                    return min(total_impact, 1.0)
        
        return 0.0
    
    def get_upcoming_events(self, symbol: str = None, 
                           days_ahead: int = 3) -> pd.DataFrame:
        """Get upcoming economic events"""
        events = self.fetch_events('US', days_ahead)
        
        if symbol and not events.empty:
            # Filter events that might impact this symbol
            symbol_sector = self._get_symbol_sector(symbol)
            
            # Add relevance score
            events['relevance'] = events.apply(
                lambda x: self._calculate_relevance(x, symbol_sector),
                axis=1
            )
            
            # Sort by relevance
            events = events.sort_values('relevance', ascending=False)
        
        return events
    
    def _get_symbol_sector(self, symbol: str) -> str:
        """Get sector for symbol (simplified)"""
        # This would normally come from a database or API
        sector_map = {
            'AAPL': 'Technology',
            'MSFT': 'Technology',
            'JPM': 'Financial',
            'XOM': 'Energy',
            'JNJ': 'Healthcare'
        }
        return sector_map.get(symbol, 'General')
    
    def _calculate_relevance(self, event: pd.Series, sector: str) -> float:
        """Calculate relevance of event to sector"""
        relevance = 0.5  # Base relevance
        
        # Sector-specific relevance adjustments
        sector_impact = {
            'Technology': ['Tech Data', 'Semiconductor', 'Software'],
            'Financial': ['Interest Rate', 'NFP', 'Bank Lending'],
            'Energy': ['Oil', 'Gas', 'Energy Production'],
            'Healthcare': ['Healthcare', 'Pharma', 'FDA']
        }
        
        event_name = event.get('event', '').lower()
        
        if sector in sector_impact:
            for keyword in sector_impact[sector]:
                if keyword.lower() in event_name:
                    relevance = 0.8
                    break
        
        # Adjust by impact level
        impact = event.get('impact', 'low')
        if impact == 'high':
            relevance *= 1.5
        elif impact == 'medium':
            relevance *= 1.2
        
        return min(relevance, 1.0)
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
