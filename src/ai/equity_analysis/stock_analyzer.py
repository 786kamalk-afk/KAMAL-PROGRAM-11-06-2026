import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Deep fundamental + technical analysis for individual stocks
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
import yfinance as yf
from bs4 import BeautifulSoup
import requests

logger = logging.getLogger(__name__)

@dataclass
class StockAnalysis:
    """Complete stock analysis result"""
    symbol: str
    timestamp: datetime
    overall_score: float  # 0-100
    
    # Fundamental Analysis
    fundamental_score: float
    financial_metrics: Dict[str, Any]
    valuation_metrics: Dict[str, Any]
    growth_metrics: Dict[str, Any]
    
    # Technical Analysis  
    technical_score: float
    trend_strength: float
    momentum_score: float
    volatility_metrics: Dict[str, float]
    
    # Sentiment Analysis
    sentiment_score: float
    news_sentiment: Dict[str, float]
    social_sentiment: Dict[str, float]
    
    # Quality Metrics
    quality_score: float
    management_score: float
    governance_score: float
    
    # Recommendations
    recommendation: str  # STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL
    confidence: float
    target_price: float
    time_horizon: str  # SHORT_TERM, MEDIUM_TERM, LONG_TERM
    
    # Risk Factors
    risk_level: str  # LOW, MEDIUM, HIGH
    risk_factors: List[str]
    
class StockAnalyzer:
    """Comprehensive individual stock analyzer"""
    
    def __init__(self):
        self.data_pipeline = None  # Will be initialized from main
        
    def analyze_stock(self, symbol: str, analysis_depth: str = "COMPREHENSIVE") -> StockAnalysis:
        """
        Analyze individual stock comprehensively
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS", "TCS.NS")
            analysis_depth: "QUICK", "STANDARD", "COMPREHENSIVE"
        """
        logger.info(f"Starting analysis for {symbol}")
        
        # Collect all data
        data = self._collect_all_data(symbol, analysis_depth)
        
        # Run analyses
        fundamental = self._analyze_fundamentals(data, symbol)
        technical = self._analyze_technicals(data, symbol)
        sentiment = self._analyze_sentiment(symbol)
        quality = self._analyze_quality(data, symbol)
        
        # Combine scores
        overall_score = self._calculate_overall_score(fundamental, technical, sentiment, quality)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(overall_score, fundamental, technical)
        
        # Calculate target price
        target_price = self._calculate_target_price(data, fundamental, technical)
        
        # Assess risks
        risk_assessment = self._assess_risks(data, symbol)
        
        return StockAnalysis(
            symbol=symbol,
            timestamp=datetime.now(),
            overall_score=overall_score,
            fundamental_score=fundamental['score'],
            financial_metrics=fundamental['financial_metrics'],
            valuation_metrics=fundamental['valuation_metrics'],
            growth_metrics=fundamental['growth_metrics'],
            technical_score=technical['score'],
            trend_strength=technical['trend_strength'],
            momentum_score=technical['momentum_score'],
            volatility_metrics=technical['volatility_metrics'],
            sentiment_score=sentiment['score'],
            news_sentiment=sentiment['news'],
            social_sentiment=sentiment['social'],
            quality_score=quality['score'],
            management_score=quality['management'],
            governance_score=quality['governance'],
            recommendation=recommendation['action'],
            confidence=recommendation['confidence'],
            target_price=target_price,
            time_horizon=recommendation['horizon'],
            risk_level=risk_assessment['level'],
            risk_factors=risk_assessment['factors']
        )
    
    def _collect_all_data(self, symbol: str, depth: str) -> Dict[str, Any]:
        """Collect all required data for analysis"""
        data = {}
        
        try:
            # Get stock data
            ticker = yf.Ticker(symbol)
            
            # Fundamental data
            if depth in ["STANDARD", "COMPREHENSIVE"]:
                data['info'] = ticker.info
                data['financials'] = ticker.financials
                data['balance_sheet'] = ticker.balance_sheet
                data['cashflow'] = ticker.cashflow
                data['earnings'] = ticker.earnings
                data['quarterly_financials'] = ticker.quarterly_financials
            
            # Historical price data
            period = "1y" if depth == "QUICK" else "3y" if depth == "STANDARD" else "5y"
            data['historical'] = ticker.history(period=period, interval="1d")
            
            # Options data if available
            if depth == "COMPREHENSIVE":
                try:
                    data['options'] = ticker.options
                    if ticker.options:
                        data['option_chain'] = ticker.option_chain(ticker.options[0])
                except:
                    pass
            
            # Analyst recommendations
            if depth in ["STANDARD", "COMPREHENSIVE"]:
                try:
                    data['recommendations'] = ticker.recommendations
                    data['upgrades_downgrades'] = ticker.upgrades_downgrades
                except:
                    pass
            
            # Institutional holders
            if depth == "COMPREHENSIVE":
                try:
                    data['institutional_holders'] = ticker.institutional_holders
                    data['mutualfund_holders'] = ticker.mutualfund_holders
                except:
                    pass
            
        except Exception as e:
            logger.error(f"Error collecting data for {symbol}: {e}")
        
        return data
    
    def _analyze_fundamentals(self, data: Dict, symbol: str) -> Dict[str, Any]:
        """Comprehensive fundamental analysis"""
        fundamentals = {
            'score': 50.0,
            'financial_metrics': {},
            'valuation_metrics': {},
            'growth_metrics': {}
        }
        
        if 'info' not in data:
            return fundamentals
        
        info = data['info']
        
        # Financial Health Metrics
        financial_metrics = {}
        
        # Profitability
        financial_metrics['roce'] = info.get('returnOnCapitalEmployed', 0) * 100
        financial_metrics['roe'] = info.get('returnOnEquity', 0) * 100
        financial_metrics['roa'] = info.get('returnOnAssets', 0) * 100
        financial_metrics['operating_margin'] = info.get('operatingMargins', 0) * 100
        financial_metrics['net_margin'] = info.get('profitMargins', 0) * 100
        
        # Leverage & Liquidity
        financial_metrics['debt_to_equity'] = info.get('debtToEquity', 0)
        financial_metrics['current_ratio'] = info.get('currentRatio', 0)
        financial_metrics['quick_ratio'] = info.get('quickRatio', 0)
        
        # Efficiency
        financial_metrics['asset_turnover'] = info.get('assetTurnover', 0)
        
        fundamentals['financial_metrics'] = financial_metrics
        
        # Valuation Metrics
        valuation_metrics = {}
        
        current_price = info.get('currentPrice', 0)
        
        # Traditional valuation ratios
        valuation_metrics['pe_ratio'] = info.get('trailingPE', 0)
        valuation_metrics['forward_pe'] = info.get('forwardPE', 0)
        valuation_metrics['peg_ratio'] = info.get('pegRatio', 0)
        valuation_metrics['price_to_sales'] = info.get('priceToSalesTrailing12Months', 0)
        valuation_metrics['price_to_book'] = info.get('priceToBook', 0)
        valuation_metrics['ev_to_ebitda'] = info.get('enterpriseToEbitda', 0)
        valuation_metrics['ev_to_revenue'] = info.get('enterpriseToRevenue', 0)
        
        # Absolute valuation
        market_cap = info.get('marketCap', 0)
        book_value = info.get('bookValue', 0)
        earnings = info.get('trailingEps', 0)
        
        if book_value > 0:
            valuation_metrics['pb_ratio'] = current_price / book_value
        
        if earnings > 0:
            valuation_metrics['pe_ratio_calculated'] = current_price / earnings
        
        fundamentals['valuation_metrics'] = valuation_metrics
        
        # Growth Metrics
        growth_metrics = {}
        
        growth_metrics['revenue_growth_3y'] = info.get('revenueGrowth', 0) * 100
        growth_metrics['earnings_growth_3y'] = info.get('earningsGrowth', 0) * 100
        growth_metrics['eps_growth'] = info.get('earningsQuarterlyGrowth', 0) * 100
        
        # Future growth estimates
        growth_metrics['next_5y_growth'] = info.get('forwardEps', 0)
        
        fundamentals['growth_metrics'] = growth_metrics
        
        # Calculate fundamental score
        fundamental_score = self._calculate_fundamental_score(financial_metrics, 
                                                             valuation_metrics, 
                                                             growth_metrics)
        fundamentals['score'] = fundamental_score
        
        return fundamentals
    
    def _calculate_fundamental_score(self, financial: Dict, valuation: Dict, growth: Dict) -> float:
        """Calculate overall fundamental score (0-100)"""
        score = 50.0  # Base score
        
        # Financial health (40% weight)
        financial_indicators = []
        
        # ROCE (>15% good)
        roce = financial.get('roce', 0)
        if roce > 20:
            financial_indicators.append(1.0)
        elif roce > 15:
            financial_indicators.append(0.8)
        elif roce > 10:
            financial_indicators.append(0.6)
        elif roce > 5:
            financial_indicators.append(0.4)
        else:
            financial_indicators.append(0.2)
        
        # ROE (>15% good)
        roe = financial.get('roe', 0)
        if roe > 20:
            financial_indicators.append(1.0)
        elif roe > 15:
            financial_indicators.append(0.8)
        elif roe > 10:
            financial_indicators.append(0.6)
        elif roe > 5:
            financial_indicators.append(0.4)
        else:
            financial_indicators.append(0.2)
        
        # Debt to Equity (<1 good)
        dte = financial.get('debt_to_equity', 0)
        if dte < 0.5:
            financial_indicators.append(1.0)
        elif dte < 1:
            financial_indicators.append(0.8)
        elif dte < 2:
            financial_indicators.append(0.6)
        elif dte < 3:
            financial_indicators.append(0.4)
        else:
            financial_indicators.append(0.2)
        
        financial_score = np.mean(financial_indicators) * 100
        
        # Valuation (30% weight)
        valuation_indicators = []
        
        # P/E Ratio
        pe = valuation.get('pe_ratio', 0)
        if 0 < pe < 15:
            valuation_indicators.append(1.0)
        elif 15 <= pe < 25:
            valuation_indicators.append(0.7)
        elif 25 <= pe < 35:
            valuation_indicators.append(0.4)
        else:
            valuation_indicators.append(0.2)
        
        # P/B Ratio
        pb = valuation.get('price_to_book', 0)
        if 0 < pb < 3:
            valuation_indicators.append(1.0)
        elif 3 <= pb < 5:
            valuation_indicators.append(0.7)
        elif 5 <= pb < 8:
            valuation_indicators.append(0.4)
        else:
            valuation_indicators.append(0.2)
        
        valuation_score = np.mean(valuation_indicators) * 100 if valuation_indicators else 50
        
        # Growth (30% weight)
        growth_indicators = []
        
        # Revenue Growth
        rev_growth = growth.get('revenue_growth_3y', 0)
        if rev_growth > 20:
            growth_indicators.append(1.0)
        elif rev_growth > 15:
            growth_indicators.append(0.8)
        elif rev_growth > 10:
            growth_indicators.append(0.6)
        elif rev_growth > 5:
            growth_indicators.append(0.4)
        else:
            growth_indicators.append(0.2)
        
        growth_score = np.mean(growth_indicators) * 100 if growth_indicators else 50
        
        # Weighted average
        final_score = (financial_score * 0.4 + 
                      valuation_score * 0.3 + 
                      growth_score * 0.3)
        
        return min(max(final_score, 0), 100)
    
    def _analyze_technicals(self, data: Dict, symbol: str) -> Dict[str, Any]:
        """Technical analysis"""
        technicals = {
            'score': 50.0,
            'trend_strength': 0.0,
            'momentum_score': 0.0,
            'volatility_metrics': {}
        }
        
        if 'historical' not in data or data['historical'].empty:
            return technicals
        
        df = data['historical']
        
        # Calculate technical indicators
        closes = df['Close']
        highs = df['High']
        lows = df['Low']
        volumes = df['Volume']
        
        # Trend Analysis
        trend_score = self._calculate_trend_score(df)
        technicals['trend_strength'] = trend_score
        
        # Momentum Analysis
        momentum_score = self._calculate_momentum_score(df)
        technicals['momentum_score'] = momentum_score
        
        # Volatility Analysis
        volatility_metrics = {}
        
        # Historical volatility
        returns = closes.pct_change().dropna()
        volatility_metrics['hist_vol_20d'] = returns.rolling(20).std().iloc[-1] * np.sqrt(252) * 100
        volatility_metrics['hist_vol_50d'] = returns.rolling(50).std().iloc[-1] * np.sqrt(252) * 100
        
        # ATR (Average True Range)
        atr = self._calculate_atr(df, period=14)
        volatility_metrics['atr'] = atr.iloc[-1] if not atr.empty else 0
        volatility_metrics['atr_pct'] = (atr.iloc[-1] / closes.iloc[-1] * 100) if not atr.empty else 0
        
        technicals['volatility_metrics'] = volatility_metrics
        
        # Volume Analysis
        volume_score = self._analyze_volume(volumes, closes)
        
        # Combine technical scores
        technical_score = (trend_score * 0.4 + 
                          momentum_score * 0.3 + 
                          volume_score * 0.3)
        technicals['score'] = technical_score * 100
        
        return technicals
    
    def _calculate_trend_score(self, df: pd.DataFrame) -> float:
        """Calculate trend strength score (0-1)"""
        closes = df['Close']
        
        # Multiple timeframe trend analysis
        trend_indicators = []
        
        # SMA trends
        for short, long in [(20, 50), (50, 200)]:
            sma_short = closes.rolling(short).mean()
            sma_long = closes.rolling(long).mean()
            
            if len(sma_short) > 0 and len(sma_long) > 0:
                # Check if short above long (uptrend)
                if sma_short.iloc[-1] > sma_long.iloc[-1]:
                    trend_indicators.append(0.8)
                else:
                    trend_indicators.append(0.2)
        
        # ADX for trend strength
        adx_value = self._calculate_adx(df, period=14)
        if not pd.isna(adx_value):
            if adx_value > 25:  # Strong trend
                trend_indicators.append(0.9)
            elif adx_value > 20:  # Moderate trend
                trend_indicators.append(0.6)
            else:  # Weak/no trend
                trend_indicators.append(0.3)
        
        return np.mean(trend_indicators) if trend_indicators else 0.5
    
    def _calculate_momentum_score(self, df: pd.DataFrame) -> float:
        """Calculate momentum score (0-1)"""
        closes = df['Close']
        
        momentum_indicators = []
        
        # RSI
        rsi = self._calculate_rsi(closes, period=14)
        if not pd.isna(rsi):
            if rsi > 70:  # Overbought
                momentum_indicators.append(0.3)
            elif rsi < 30:  # Oversold
                momentum_indicators.append(0.8)  # Potential bounce
            elif rsi > 50:  # Bullish momentum
                momentum_indicators.append(0.7)
            else:  # Bearish momentum
                momentum_indicators.append(0.4)
        
        # MACD
        macd_signal = self._calculate_macd_signal(closes)
        if macd_signal == 'BULLISH':
            momentum_indicators.append(0.8)
        elif macd_signal == 'BEARISH':
            momentum_indicators.append(0.3)
        else:
            momentum_indicators.append(0.5)
        
        # Price momentum
        momentum_20 = (closes.iloc[-1] / closes.iloc[-20] - 1) * 100 if len(closes) >= 20 else 0
        momentum_50 = (closes.iloc[-1] / closes.iloc[-50] - 1) * 100 if len(closes) >= 50 else 0
        
        if momentum_20 > 5 and momentum_50 > 10:
            momentum_indicators.append(0.9)
        elif momentum_20 > 0 and momentum_50 > 0:
            momentum_indicators.append(0.7)
        elif momentum_20 < 0 and momentum_50 < 0:
            momentum_indicators.append(0.3)
        else:
            momentum_indicators.append(0.5)
        
        return np.mean(momentum_indicators) if momentum_indicators else 0.5
    
    def _analyze_volume(self, volumes: pd.Series, closes: pd.Series) -> float:
        """Analyze volume patterns"""
        if len(volumes) < 20:
            return 0.5
        
        volume_indicators = []
        
        # Volume trend
        volume_sma_20 = volumes.rolling(20).mean()
        current_volume = volumes.iloc[-1]
        avg_volume = volume_sma_20.iloc[-1]
        
        if current_volume > avg_volume * 1.5:
            volume_indicators.append(0.8)  # High volume - significant move
        elif current_volume > avg_volume:
            volume_indicators.append(0.6)
        else:
            volume_indicators.append(0.4)
        
        # Volume Price Trend
        price_change = closes.pct_change().iloc[-1] if len(closes) > 1 else 0
        if price_change > 0 and current_volume > avg_volume:
            volume_indicators.append(0.9)  # Volume confirms uptrend
        elif price_change < 0 and current_volume > avg_volume:
            volume_indicators.append(0.2)  # Volume confirms downtrend
        else:
            volume_indicators.append(0.5)
        
        return np.mean(volume_indicators) if volume_indicators else 0.5
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI"""
        if len(prices) < period:
            return np.nan
        
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.iloc[-1] if not rsi.empty else np.nan
    
    def _calculate_macd_signal(self, prices: pd.Series) -> str:
        """Calculate MACD signal"""
        if len(prices) < 26:
            return 'NEUTRAL'
        
        exp1 = prices.ewm(span=12, adjust=False).mean()
        exp2 = prices.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9, adjust=False).mean()
        
        if macd.iloc[-1] > signal.iloc[-1]:
            return 'BULLISH'
        elif macd.iloc[-1] < signal.iloc[-1]:
            return 'BEARISH'
        else:
            return 'NEUTRAL'
    
    def _calculate_adx(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate ADX"""
        # Simplified ADX calculation
        high = df['High']
        low = df['Low']
        close = df['Close']
        
        if len(df) < period * 2:
            return np.nan
        
        # Calculate True Range
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate Directional Movement
        up_move = high - high.shift()
        down_move = low.shift() - low
        
        plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
        
        # Smooth the values
        atr = tr.rolling(period).mean()
        plus_di = 100 * pd.Series(plus_dm).rolling(period).mean() / atr
        minus_di = 100 * pd.Series(minus_dm).rolling(period).mean() / atr
        
        # Calculate ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(period).mean()
        
        return adx.iloc[-1] if not adx.empty else np.nan
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high = df['High']
        low = df['Low']
        close = df['Close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()
        
        return atr
    
    def _analyze_sentiment(self, symbol: str) -> Dict[str, Any]:
        """Analyze news and social sentiment"""
        sentiment = {
            'score': 50.0,
            'news': {},
            'social': {}
        }
        
        # News sentiment (simplified)
        try:
            news_sentiment = self._get_news_sentiment(symbol)
            sentiment['news'] = news_sentiment
        except:
            sentiment['news'] = {'overall': 0.5, 'count': 0}
        
        # Social sentiment (simplified)
        try:
            social_sentiment = self._get_social_sentiment(symbol)
            sentiment['social'] = social_sentiment
        except:
            sentiment['social'] = {'overall': 0.5, 'mentions': 0}
        
        # Combine sentiment scores
        news_score = sentiment['news'].get('overall', 0.5) * 100
        social_score = sentiment['social'].get('overall', 0.5) * 100
        
        sentiment['score'] = (news_score * 0.6 + social_score * 0.4)
        
        return sentiment
    
    def _get_news_sentiment(self, symbol: str) -> Dict[str, float]:
        """Get news sentiment from various sources"""
        # This would integrate with news APIs
        # For now, return mock data
        return {
            'overall': np.random.uniform(0.3, 0.8),
            'count': np.random.randint(5, 50),
            'positive': np.random.randint(3, 30),
            'negative': np.random.randint(1, 15),
            'neutral': np.random.randint(1, 10)
        }
    
    def _get_social_sentiment(self, symbol: str) -> Dict[str, float]:
        """Get social media sentiment"""
        # This would integrate with Twitter/Reddit APIs
        return {
            'overall': np.random.uniform(0.3, 0.8),
            'mentions': np.random.randint(10, 100),
            'bullish': np.random.randint(5, 60),
            'bearish': np.random.randint(2, 30)
        }
    
    def _analyze_quality(self, data: Dict, symbol: str) -> Dict[str, Any]:
        """Analyze quality factors (management, governance, moat)"""
        quality = {
            'score': 50.0,
            'management': 50.0,
            'governance': 50.0,
            'economic_moat': 50.0
        }
        
        if 'info' not in data:
            return quality
        
        info = data['info']
        
        # Management quality indicators
        management_score = 50.0
        
        # Check for promoter holding
        if 'heldPercentInsiders' in info:
            promoter_holding = info['heldPercentInsiders'] * 100
            if promoter_holding > 50:
                management_score += 20
            elif promoter_holding > 30:
                management_score += 10
        
        # Check for FII/DII holding
        if 'heldPercentInstitutions' in info:
            inst_holding = info['heldPercentInstitutions'] * 100
            if inst_holding > 30:
                management_score += 10
        
        # Governance indicators
        governance_score = 50.0
        
        # Check company age
        if 'companyAge' in info:
            age = info['companyAge']
            if age > 20:
                governance_score += 15
            elif age > 10:
                governance_score += 8
        
        # Economic moat indicators
        moat_score = 50.0
        
        # Check for competitive advantages
        if 'sector' in info:
            sector = info['sector']
            # Strong moat sectors
            strong_moat_sectors = ['Technology', 'Consumer Defensive', 'Healthcare', 'Utilities']
            if sector in strong_moat_sectors:
                moat_score += 15
        
        # Market leadership (market cap)
        if 'marketCap' in info:
            market_cap = info['marketCap']
            if market_cap > 1e12:  # > 1 lakh crore
                moat_score += 20
            elif market_cap > 5e11:  # > 50k crore
                moat_score += 15
            elif market_cap > 1e11:  # > 10k crore
                moat_score += 10
        
        quality['management'] = min(max(management_score, 0), 100)
        quality['governance'] = min(max(governance_score, 0), 100)
        quality['economic_moat'] = min(max(moat_score, 0), 100)
        
        # Overall quality score
        quality['score'] = (quality['management'] * 0.4 + 
                           quality['governance'] * 0.3 + 
                           quality['economic_moat'] * 0.3)
        
        return quality
    
    def _calculate_overall_score(self, fundamental: Dict, technical: Dict, 
                               sentiment: Dict, quality: Dict) -> float:
        """Calculate overall stock score (0-100)"""
        
        weights = {
            'fundamental': 0.35,
            'technical': 0.25,
            'sentiment': 0.15,
            'quality': 0.25
        }
        
        overall = (fundamental['score'] * weights['fundamental'] +
                  technical['score'] * weights['technical'] +
                  sentiment['score'] * weights['sentiment'] +
                  quality['score'] * weights['quality'])
        
        return min(max(overall, 0), 100)
    
    def _generate_recommendation(self, overall_score: float, 
                               fundamental: Dict, technical: Dict) -> Dict[str, Any]:
        """Generate trading recommendation"""
        
        # Determine action based on score
        if overall_score >= 80:
            action = "STRONG_BUY"
            confidence = 0.85
            horizon = "LONG_TERM"
        elif overall_score >= 70:
            action = "BUY"
            confidence = 0.75
            horizon = "MEDIUM_TERM"
        elif overall_score >= 60:
            action = "HOLD"
            confidence = 0.65
            horizon = "SHORT_TERM"
        elif overall_score >= 50:
            action = "HOLD"
            confidence = 0.55
            horizon = "VERY_SHORT_TERM"
        elif overall_score >= 40:
            action = "SELL"
            confidence = 0.65
            horizon = "SHORT_TERM"
        else:
            action = "STRONG_SELL"
            confidence = 0.75
            horizon = "MEDIUM_TERM"
        
        # Adjust based on technical momentum
        momentum = technical.get('momentum_score', 0.5)
        if action in ["BUY", "STRONG_BUY"] and momentum < 0.4:
            # Reduce confidence if momentum is weak
            confidence *= 0.8
            horizon = "VERY_SHORT_TERM"
        
        return {
            'action': action,
            'confidence': confidence,
            'horizon': horizon
        }
    
    def _calculate_target_price(self, data: Dict, fundamental: Dict, 
                              technical: Dict) -> float:
        """Calculate target price using multiple methods"""
        
        if 'info' not in data or data['historical'].empty:
            return 0.0
        
        current_price = data['info'].get('currentPrice', 0)
        if current_price == 0:
            current_price = data['historical']['Close'].iloc[-1]
        
        # Method 1: Fundamental valuation
        fundamental_target = self._calculate_fundamental_target(data, fundamental)
        
        # Method 2: Technical target
        technical_target = self._calculate_technical_target(data['historical'])
        
        # Method 3: Analyst consensus (if available)
        analyst_target = data['info'].get('targetMeanPrice', 0) or \
                        data['info'].get('targetHighPrice', 0) * 0.7 + \
                        data['info'].get('targetLowPrice', 0) * 0.3
        
        # Weighted average
        targets = []
        weights = []
        
        if fundamental_target > 0:
            targets.append(fundamental_target)
            weights.append(0.4)
        
        if technical_target > 0:
            targets.append(technical_target)
            weights.append(0.3)
        
        if analyst_target > 0:
            targets.append(analyst_target)
            weights.append(0.3)
        
        if not targets:
            return current_price * 1.1  # Default 10% upside
        
        # Normalize weights
        total_weight = sum(weights)
        weights = [w/total_weight for w in weights]
        
        target_price = sum(t * w for t, w in zip(targets, weights))
        
        return round(target_price, 2)
    
    def _calculate_fundamental_target(self, data: Dict, fundamental: Dict) -> float:
        """Calculate fundamental target price"""
        if 'info' not in data:
            return 0.0
        
        info = data['info']
        current_price = info.get('currentPrice', 0)
        
        if current_price == 0:
            return 0.0
        
        # P/E based target
        pe_target = 0.0
        if 'trailingEps' in info and info['trailingEps'] > 0:
            industry_pe = info.get('industryPe', 20)  # Default industry PE
            fair_pe = min(max(industry_pe * 0.9, 15), 30)  # Reasonable range
            pe_target = info['trailingEps'] * fair_pe
        
        # P/B based target
        pb_target = 0.0
        if 'bookValue' in info and info['bookValue'] > 0:
            industry_pb = 2.5  # Default industry P/B
            fair_pb = min(max(industry_pb * 0.8, 1.5), 4.0)
            pb_target = info['bookValue'] * fair_pb
        
        # Growth adjusted target
        growth_target = current_price
        growth_rate = fundamental['growth_metrics'].get('revenue_growth_3y', 0) / 100
        if growth_rate > 0:
            # Apply growth premium
            growth_target = current_price * (1 + min(growth_rate * 0.5, 0.3))  # Max 30% premium
        
        # Average the methods
        targets = [t for t in [pe_target, pb_target, growth_target] if t > 0]
        if not targets:
            return 0.0
        
        return np.mean(targets)
    
    def _calculate_technical_target(self, historical: pd.DataFrame) -> float:
        """Calculate technical target price"""
        if historical.empty:
            return 0.0
        
        closes = historical['Close']
        current_price = closes.iloc[-1]
        
        # Resistance levels
        resistance_levels = []
        
        # Recent highs
        recent_high = closes.rolling(20).max().iloc[-1]
        if recent_high > current_price * 1.02:  # At least 2% above
            resistance_levels.append(recent_high)
        
        # Fibonacci extensions
        if len(closes) >= 60:
            swing_low = closes.rolling(60).min().iloc[-1]
            swing_high = closes.rolling(60).max().iloc[-1]
            swing_range = swing_high - swing_low
            
            fib_138 = swing_low + swing_range * 1.382
            fib_161 = swing_low + swing_range * 1.618
            
            if fib_138 > current_price:
                resistance_levels.append(fib_138)
            if fib_161 > current_price:
                resistance_levels.append(fib_161)
        
        if resistance_levels:
            return min(resistance_levels)  # Nearest resistance
        else:
            # Default: 15% above current
            return current_price * 1.15
    
    def _assess_risks(self, data: Dict, symbol: str) -> Dict[str, Any]:
        """Assess risks for the stock"""
        risk_factors = []
        
        # Volatility risk
        if 'historical' in data and not data['historical'].empty:
            returns = data['historical']['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252)
            if volatility > 0.4:  # 40% annual volatility
                risk_factors.append("High volatility (>40% annual)")
        
        # Valuation risk
        if 'info' in data:
            info = data['info']
            pe = info.get('trailingPE', 0)
            if pe > 50:
                risk_factors.append("High P/E ratio (>50)")
            
            pb = info.get('priceToBook', 0)
            if pb > 5:
                risk_factors.append("High Price-to-Book (>5)")
        
        # Liquidity risk
        if 'info' in data:
            avg_volume = info.get('averageVolume', 0)
            if avg_volume < 100000:  # Less than 1 lakh shares daily
                risk_factors.append("Low trading volume")
        
        # Sector-specific risks
        if 'info' in data:
            sector = info.get('sector', '')
            if sector in ['Technology', 'Biotechnology']:
                risk_factors.append("High competition in sector")
            elif sector in ['Oil & Gas', 'Metals & Mining']:
                risk_factors.append("Commodity price risk")
        
        # Determine overall risk level
        risk_count = len(risk_factors)
        if risk_count >= 3:
            risk_level = "HIGH"
        elif risk_count >= 2:
            risk_level = "MEDIUM_HIGH"
        elif risk_count >= 1:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            'level': risk_level,
            'factors': risk_factors
        }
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
