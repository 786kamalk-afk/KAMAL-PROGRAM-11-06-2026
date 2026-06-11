import torch
import torch.nn as nn
import torch.optim as optim
import math

# -*- coding: utf-8 -*-
"""
Complete Data Pipeline with All Data Sources
Including Indian markets: MoneyControl, NSE, BSE, Economic Times
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple, Callable
from datetime import datetime, timedelta
import logging
import asyncio
import aiohttp
from dataclasses import dataclass, field
from enum import Enum
import pickle
import os
from pathlib import Path
import json
import time
import random
from threading import Thread, Event
import sys
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, MetaData, Table
from sqlalchemy.orm import sessionmaker
import yfinance as yf
import alpaca_trade_api as tradeapi
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
import re
import hashlib
import warnings
warnings.filterwarnings('ignore')

# Import config
sys.path.append(str(Path(__file__).parent.parent.parent.parent))
from config.settings import data_source_config, pipeline_config

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class DataSource(Enum):
    """All supported data sources"""
    # International
    YFINANCE = "yfinance"
    ALPACA = "alpaca"
    POLYGON = "polygon"
    TWELVE_DATA = "twelvedata"
    ALPHA_VANTAGE = "alpha_vantage"
    IEX_CLOUD = "iex_cloud"
    MARKETSTACK = "marketstack"
    
    # Indian Markets
    NSE = "nse"
    BSE = "bse"
    MONEYCONTROL = "moneycontrol"
    ECONOMIC_TIMES = "economic_times"
    TRADINGVIEW = "tradingview"
    
    # Economic Data
    FRED = "fred"
    
    # File Based
    CSV = "csv"
    JSON = "json"
    
    # Mock/Test
    MOCK = "mock"

@dataclass
class DataPipelineConfig:
    """Enhanced data pipeline configuration"""
    # Data sources
    primary_source: DataSource = DataSource.YFINANCE
    fallback_sources: List[DataSource] = field(default_factory=lambda: [
        DataSource.MOCK, DataSource.CSV
    ])
    
    # Indian market sources (if enabled)
    indian_market_sources: List[DataSource] = field(default_factory=lambda: [
        DataSource.NSE, DataSource.MONEYCONTROL, DataSource.BSE
    ])
    
    # Time settings
    data_frequency: str = "1min"
    history_days: int = 30
    realtime_update_interval: int = 60
    
    # Caching
    enable_caching: bool = True
    cache_dir: str = "./data_cache"
    cache_ttl_minutes: int = 15
    
    # Database
    database_url: str = data_source_config.DATABASE_URL
    enable_db_storage: bool = True
    
    # Rate limiting
    max_requests_per_minute: int = 60
    retry_attempts: int = 3
    
    # Data quality
    require_volume: bool = True
    min_data_points: int = 20
    fill_missing_data: bool = True
    
    # Feature engineering
    add_technical_indicators: bool = True
    add_ml_features: bool = False
    add_time_features: bool = True
    
    # Symbols to track
    default_symbols: List[str] = field(default_factory=lambda: pipeline_config.DEFAULT_US_SYMBOLS)
    indian_symbols: List[str] = field(default_factory=lambda: pipeline_config.DEFAULT_INDIAN_SYMBOLS)
    
    # API keys (from environment)
    api_keys: Dict[str, str] = field(default_factory=lambda: {
        'alpaca_key': data_source_config.ALPACA_API_KEY,
        'alpaca_secret': data_source_config.ALPACA_SECRET_KEY,
        'polygon_key': data_source_config.POLYGON_API_KEY,
        'alpha_vantage_key': data_source_config.ALPHA_VANTAGE_API_KEY,
        'iex_cloud_key': data_source_config.IEX_CLOUD_API_KEY,
        'marketstack_key': data_source_config.MARKETSTACK_API_KEY,
        'fred_key': data_source_config.FRED_API_KEY
    })

class DatabaseManager:
    """Database management for market data"""
    
    def __init__(self, db_url: str = data_source_config.DATABASE_URL):
        self.engine = create_engine(db_url)
        self.metadata = MetaData()
        self.Session = sessionmaker(bind=self.engine)
        self._init_tables()
    
    def _init_tables(self):
        """Initialize database tables"""
        # Historical OHLCV data
        self.historical_data = Table('historical_data', self.metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('symbol', String(50)),
            Column('timestamp', DateTime),
            Column('open', Float),
            Column('high', Float),
            Column('low', Float),
            Column('close', Float),
            Column('volume', Float),
            Column('source', String(50)),
            Column('market', String(20)),  # US, INDIA, etc.
            Column('created_at', DateTime, default=datetime.utcnow),
            Column('updated_at', DateTime, onupdate=datetime.utcnow)
        )
        
        # Real-time data
        self.realtime_data = Table('realtime_data', self.metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('symbol', String(50)),
            Column('timestamp', DateTime),
            Column('price', Float),
            Column('volume', Float),
            Column('bid', Float),
            Column('ask', Float),
            Column('bid_size', Integer),
            Column('ask_size', Integer),
            Column('source', String(50)),
            Column('created_at', DateTime, default=datetime.utcnow)
        )
        
        # Economic data
        self.economic_data = Table('economic_data', self.metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('indicator', String(100)),
            Column('timestamp', DateTime),
            Column('value', Float),
            Column('previous', Float),
            Column('change', Float),
            Column('change_pct', Float),
            Column('source', String(50)),
            Column('created_at', DateTime, default=datetime.utcnow)
        )
        
        # News data
        self.news_data = Table('news_data', self.metadata,
            Column('id', Integer, primary_key=True, autoincrement=True),
            Column('title', String(500)),
            Column('content', Text),
            Column('source', String(100)),
            Column('symbols', String(500)),  # Comma separated
            Column('sentiment', Float),
            Column('timestamp', DateTime),
            Column('created_at', DateTime, default=datetime.utcnow)
        )
        
        self.metadata.create_all(self.engine)
    
    def save_historical_data(self, symbol: str, df: pd.DataFrame, source: str, market: str = "US"):
        """Save historical data to database"""
        try:
            with self.engine.connect() as conn:
                # Clear existing data for this symbol and time range
                if not df.empty:
                    delete_stmt = self.historical_data.delete().where(
                        (self.historical_data.c.symbol == symbol) &
                        (self.historical_data.c.timestamp.between(
                            df.index.min(), df.index.max()
                        )) &
                        (self.historical_data.c.source == source)
                    )
                    conn.execute(delete_stmt)
                    
                    # Insert new data
                    for idx, row in df.iterrows():
                        insert_stmt = self.historical_data.insert().values(
                            symbol=symbol,
                            timestamp=idx,
                            open=row.get('open', 0),
                            high=row.get('high', 0),
                            low=row.get('low', 0),
                            close=row.get('close', 0),
                            volume=row.get('volume', 0),
                            source=source,
                            market=market
                        )
                        conn.execute(insert_stmt)
                    
                    conn.commit()
                    logger.debug(f"Saved {len(df)} records for {symbol} to database")
                    
        except Exception as e:
            logger.error(f"Error saving historical data for {symbol}: {e}")
    
    def load_historical_data(self, symbol: str, start_date: datetime, 
                           end_date: datetime, source: Optional[str] = None) -> pd.DataFrame:
        """Load historical data from database"""
        try:
            with self.engine.connect() as conn:
                query = self.historical_data.select().where(
                    (self.historical_data.c.symbol == symbol) &
                    (self.historical_data.c.timestamp.between(start_date, end_date))
                )
                
                if source:
                    query = query.where(self.historical_data.c.source == source)
                
                query = query.order_by(self.historical_data.c.timestamp)
                
                result = conn.execute(query)
                rows = result.fetchall()
                
                if rows:
                    df = pd.DataFrame(rows, columns=result.keys())
                    df.set_index('timestamp', inplace=True)
                    # Keep only OHLCV columns
                    keep_cols = ['open', 'high', 'low', 'close', 'volume']
                    df = df[[c for c in keep_cols if c in df.columns]]
                    return df
                
        except Exception as e:
            logger.error(f"Error loading historical data for {symbol}: {e}")
        
        return pd.DataFrame()

class IndianMarketDataFetcher:
    """Fetcher for Indian market data from various sources"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def fetch_nse_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from NSE India"""
        try:
            # Clean symbol
            clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
            
            # NSE URL for historical data
            url = f"https://www.nseindia.com/api/historical/cm/equity?symbol={clean_symbol}"
            
            response = self.session.get(url)
            if response.status_code == 200:
                data = response.json()
                
                if 'data' in data:
                    records = []
                    for item in data['data']:
                        records.append({
                            'timestamp': pd.to_datetime(item['CH_TIMESTAMP']),
                            'open': float(item['CH_OPENING_PRICE']),
                            'high': float(item['CH_TRADE_HIGH_PRICE']),
                            'low': float(item['CH_TRADE_LOW_PRICE']),
                            'close': float(item['CH_CLOSING_PRICE']),
                            'volume': float(item['CH_TOT_TRADED_QTY']),
                            'trades': int(item['CH_TOT_TRADED_VAL'])
                        })
                    
                    df = pd.DataFrame(records)
                    df.set_index('timestamp', inplace=True)
                    df.sort_index(inplace=True)
                    
                    # Filter by date range
                    mask = (df.index >= start_date) & (df.index <= end_date)
                    df = df[mask]
                    
                    return df
                    
        except Exception as e:
            logger.error(f"Error fetching NSE data for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def fetch_bse_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from BSE India"""
        try:
            # Clean symbol
            clean_symbol = symbol.replace('.BO', '').replace('.NS', '')
            
            # BSE API endpoint (simplified)
            url = f"https://api.bseindia.com/BseIndiaAPI/api/StockReachGraph/w"
            
            params = {
                'scripcode': clean_symbol,
                'flag': 'equity',
                'fromdate': start_date.strftime('%d/%m/%Y'),
                'todate': end_date.strftime('%d/%m/%Y')
            }
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                
                if 'Graph' in data:
                    records = []
                    for item in data['Graph']:
                        records.append({
                            'timestamp': pd.to_datetime(item['dttm']),
                            'open': float(item['open']),
                            'high': float(item['high']),
                            'low': float(item['low']),
                            'close': float(item['close']),
                            'volume': float(item['volume'])
                        })
                    
                    df = pd.DataFrame(records)
                    df.set_index('timestamp', inplace=True)
                    df.sort_index(inplace=True)
                    
                    return df
                    
        except Exception as e:
            logger.error(f"Error fetching BSE data for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def fetch_moneycontrol_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from MoneyControl"""
        try:
            # Map symbols to MoneyControl URLs
            mc_symbols = {
                'RELIANCE.NS': 'reliance-industries',
                'TCS.NS': 'tcs',
                'HDFCBANK.NS': 'hdfc-bank',
                'INFY.NS': 'infosys',
                'ICICIBANK.NS': 'icici-bank'
            }
            
            mc_symbol = mc_symbols.get(symbol, symbol.replace('.NS', '').lower())
            
            # MoneyControl historical data URL
            url = f"https://www.moneycontrol.com/tech_charts/nse/his/{mc_symbol}.csv"
            
            response = self.session.get(url)
            if response.status_code == 200:
                # Parse CSV data
                lines = response.text.strip().split('\n')
                records = []
                
                for line in lines[1:]:  # Skip header
                    parts = line.split(',')
                    if len(parts) >= 7:
                        try:
                            records.append({
                                'timestamp': pd.to_datetime(parts[0]),
                                'open': float(parts[1]),
                                'high': float(parts[2]),
                                'low': float(parts[3]),
                                'close': float(parts[4]),
                                'volume': float(parts[5]),
                                'oi': float(parts[6]) if len(parts) > 6 else 0
                            })
                        except:
                            continue
                
                df = pd.DataFrame(records)
                df.set_index('timestamp', inplace=True)
                df.sort_index(inplace=True)
                
                # Filter by date range
                mask = (df.index >= start_date) & (df.index <= end_date)
                df = df[mask]
                
                return df
                
        except Exception as e:
            logger.error(f"Error fetching MoneyControl data for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def fetch_economic_times_data(self, symbol: str) -> Dict[str, Any]:
        """Fetch company data from Economic Times"""
        try:
            # Clean symbol
            clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
            
            # Economic Times company page
            url = f"https://economictimes.indiatimes.com/{clean_symbol}/stocks/companyid-"
            
            response = self.session.get(url)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract key metrics
                data = {
                    'symbol': symbol,
                    'timestamp': datetime.now(),
                    'source': 'economic_times'
                }
                
                # Find price
                price_elem = soup.find('span', {'class': 'lastPrice'})
                if price_elem:
                    data['price'] = float(price_elem.text.replace(',', ''))
                
                # Find change
                change_elem = soup.find('span', {'class': 'change'})
                if change_elem:
                    change_text = change_elem.text
                    if 'up' in change_text.lower():
                        data['change'] = float(re.findall(r'\d+\.?\d*', change_text)[0])
                        data['change_pct'] = float(re.findall(r'\d+\.?\d*', change_text)[1])
                    elif 'down' in change_text.lower():
                        data['change'] = -float(re.findall(r'\d+\.?\d*', change_text)[0])
                        data['change_pct'] = -float(re.findall(r'\d+\.?\d*', change_text)[1])
                
                # Find market cap
                for elem in soup.find_all('div', {'class': 'keyMetrics'}):
                    if 'Market Cap' in elem.text:
                        cap_text = elem.find('span', {'class': 'value'})
                        if cap_text:
                            cap_str = cap_text.text.lower()
                            if 'cr' in cap_str:
                                data['market_cap'] = float(re.findall(r'\d+\.?\d*', cap_str)[0]) * 10000000
                            elif 'lac' in cap_str:
                                data['market_cap'] = float(re.findall(r'\d+\.?\d*', cap_str)[0]) * 100000
                
                return data
                
        except Exception as e:
            logger.error(f"Error fetching Economic Times data for {symbol}: {e}")
        
        return {}

class APIDataFetcher:
    """Fetcher for various API-based data sources"""
    
    def __init__(self, api_keys: Dict[str, str]):
        self.api_keys = api_keys
        self.session = requests.Session()
    
    def fetch_polygon_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from Polygon.io"""
        api_key = self.api_keys.get('polygon_key')
        if not api_key:
            return pd.DataFrame()
        
        try:
            # Convert to milliseconds
            start_ts = int(start_date.timestamp() * 1000)
            end_ts = int(end_date.timestamp() * 1000)
            
            # Polygon aggregates endpoint
            url = f"https://api.polygon.io/v2/aggs/ticker/{symbol}/range/1/minute/{start_date.strftime('%Y-%m-%d')}/{end_date.strftime('%Y-%m-%d')}"
            
            params = {
                'adjusted': 'true',
                'sort': 'asc',
                'limit': 50000,
                'apiKey': api_key
            }
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK' and data['resultsCount'] > 0:
                    records = []
                    for item in data['results']:
                        records.append({
                            'timestamp': pd.to_datetime(item['t'], unit='ms'),
                            'open': item['o'],
                            'high': item['h'],
                            'low': item['l'],
                            'close': item['c'],
                            'volume': item['v']
                        })
                    
                    df = pd.DataFrame(records)
                    df.set_index('timestamp', inplace=True)
                    return df
                    
        except Exception as e:
            logger.error(f"Error fetching Polygon data for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def fetch_alpha_vantage_data(self, symbol: str, interval: str = '1min') -> pd.DataFrame:
        """Fetch data from Alpha Vantage"""
        api_key = self.api_keys.get('alpha_vantage_key')
        if not api_key:
            return pd.DataFrame()
        
        try:
            # Map interval
            function_map = {
                '1min': 'TIME_SERIES_INTRADAY',
                '5min': 'TIME_SERIES_INTRADAY',
                '15min': 'TIME_SERIES_INTRADAY',
                '30min': 'TIME_SERIES_INTRADAY',
                '60min': 'TIME_SERIES_INTRADAY',
                'daily': 'TIME_SERIES_DAILY',
                'weekly': 'TIME_SERIES_WEEKLY',
                'monthly': 'TIME_SERIES_MONTHLY'
            }
            
            function = function_map.get(interval, 'TIME_SERIES_DAILY')
            
            url = f"https://www.alphavantage.co/query"
            params = {
                'function': function,
                'symbol': symbol,
                'interval': interval if interval in ['1min', '5min', '15min', '30min', '60min'] else None,
                'outputsize': 'full',
                'apikey': api_key
            }
            
            # Remove None values
            params = {k: v for k, v in params.items() if v is not None}
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                
                # Parse response based on function
                if function == 'TIME_SERIES_INTRADAY':
                    time_key = f'Time Series ({interval})'
                elif function == 'TIME_SERIES_DAILY':
                    time_key = 'Time Series (Daily)'
                elif function == 'TIME_SERIES_WEEKLY':
                    time_key = 'Weekly Time Series'
                elif function == 'TIME_SERIES_MONTHLY':
                    time_key = 'Monthly Time Series'
                else:
                    time_key = None
                
                if time_key and time_key in data:
                    records = []
                    for timestamp, values in data[time_key].items():
                        records.append({
                            'timestamp': pd.to_datetime(timestamp),
                            'open': float(values['1. open']),
                            'high': float(values['2. high']),
                            'low': float(values['3. low']),
                            'close': float(values['4. close']),
                            'volume': float(values['5. volume'])
                        })
                    
                    df = pd.DataFrame(records)
                    df.set_index('timestamp', inplace=True)
                    df.sort_index(inplace=True)
                    return df
                    
        except Exception as e:
            logger.error(f"Error fetching Alpha Vantage data for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def fetch_iex_cloud_data(self, symbol: str, range: str = '1m') -> pd.DataFrame:
        """Fetch data from IEX Cloud"""
        api_key = self.api_keys.get('iex_cloud_key')
        if not api_key:
            return pd.DataFrame()
        
        try:
            url = f"https://cloud.iexapis.com/stable/stock/{symbol}/chart/{range}"
            params = {
                'token': api_key,
                'chartCloseOnly': 'false'
            }
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                
                records = []
                for item in data:
                    records.append({
                        'timestamp': pd.to_datetime(item['date'] + ' ' + item.get('minute', '00:00')),
                        'open': item.get('open', item.get('uOpen', 0)),
                        'high': item.get('high', item.get('uHigh', 0)),
                        'low': item.get('low', item.get('uLow', 0)),
                        'close': item.get('close', item.get('uClose', 0)),
                        'volume': item.get('volume', item.get('uVolume', 0))
                    })
                
                df = pd.DataFrame(records)
                df.set_index('timestamp', inplace=True)
                df.sort_index(inplace=True)
                return df
                
        except Exception as e:
            logger.error(f"Error fetching IEX Cloud data for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def fetch_marketstack_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from MarketStack"""
        api_key = self.api_keys.get('marketstack_key')
        if not api_key:
            return pd.DataFrame()
        
        try:
            url = "http://api.marketstack.com/v1/eod"
            params = {
                'access_key': api_key,
                'symbols': symbol,
                'date_from': start_date.strftime('%Y-%m-%d'),
                'date_to': end_date.strftime('%Y-%m-%d'),
                'limit': 1000
            }
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                
                if 'data' in data and data['data']:
                    records = []
                    for item in data['data']:
                        records.append({
                            'timestamp': pd.to_datetime(item['date']),
                            'open': item['open'],
                            'high': item['high'],
                            'low': item['low'],
                            'close': item['close'],
                            'volume': item['volume']
                        })
                    
                    df = pd.DataFrame(records)
                    df.set_index('timestamp', inplace=True)
                    df.sort_index(inplace=True)
                    return df
                    
        except Exception as e:
            logger.error(f"Error fetching MarketStack data for {symbol}: {e}")
        
        return pd.DataFrame()

class EconomicDataFetcher:
    """Fetcher for economic data"""
    
    def __init__(self, api_keys: Dict[str, str]):
        self.api_keys = api_keys
        self.session = requests.Session()
    
    def fetch_fred_data(self, series_id: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch economic data from FRED"""
        api_key = self.api_keys.get('fred_key')
        if not api_key:
            return pd.DataFrame()
        
        try:
            url = f"https://api.stlouisfed.org/fred/series/observations"
            params = {
                'series_id': series_id,
                'api_key': api_key,
                'file_type': 'json',
                'observation_start': start_date.strftime('%Y-%m-%d'),
                'observation_end': end_date.strftime('%Y-%m-%d')
            }
            
            response = self.session.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                
                if 'observations' in data:
                    records = []
                    for obs in data['observations']:
                        try:
                            value = float(obs['value']) if obs['value'] != '.' else np.nan
                            records.append({
                                'timestamp': pd.to_datetime(obs['date']),
                                'value': value
                            })
                        except:
                            continue
                    
                    df = pd.DataFrame(records)
                    df.set_index('timestamp', inplace=True)
                    df.sort_index(inplace=True)
                    df = df.ffill().bfill()  # Fill missing values
                    return df
                    
        except Exception as e:
            logger.error(f"Error fetching FRED data for {series_id}: {e}")
        
        return pd.DataFrame()
    
    def get_economic_indicators(self) -> Dict[str, Any]:
        """Get key economic indicators"""
        indicators = {}
        
        # FRED series IDs for common indicators
        fred_series = {
            'gdp': 'GDP',
            'cpi': 'CPIAUCSL',
            'unemployment': 'UNRATE',
            'fed_funds': 'FEDFUNDS',
            'inflation': 'FPCPITOTLZGUSA',
            'retail_sales': 'RSAFS',
            'industrial_production': 'INDPRO'
        }
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * 5)  # 5 years
        
        for name, series_id in fred_series.items():
            try:
                data = self.fetch_fred_data(series_id, start_date, end_date)
                if not data.empty:
                    indicators[name] = {
                        'latest': data['value'].iloc[-1],
                        'previous': data['value'].iloc[-2] if len(data) > 1 else None,
                        'change': data['value'].iloc[-1] - data['value'].iloc[-2] if len(data) > 1 else None,
                        'trend': 'up' if data['value'].iloc[-1] > data['value'].iloc[-2] else 'down' if len(data) > 1 else 'flat'
                    }
            except Exception as e:
                logger.error(f"Error fetching {name} indicator: {e}")
        
        return indicators

class DataPipeline:
    """
    Complete Data Pipeline with All Sources
    """
    
    def __init__(self, config: Optional[DataPipelineConfig] = None):
        self.config = config or DataPipelineConfig()
        
        # Initialize components
        self.cache_dir = Path(self.config.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize fetchers
        self.indian_fetcher = IndianMarketDataFetcher()
        self.api_fetcher = APIDataFetcher(self.config.api_keys)
        self.economic_fetcher = EconomicDataFetcher(self.config.api_keys)
        
        # Database
        self.db_manager = DatabaseManager(self.config.database_url) if self.config.enable_db_storage else None
        
        # Data storage
        self.historical_data: Dict[str, pd.DataFrame] = {}
        self.realtime_data: Dict[str, pd.DataFrame] = {}
        self.economic_data: Dict[str, pd.DataFrame] = {}
        self.news_data: List[Dict] = []
        
        # Subscribers
        self.data_subscribers = []
        self.news_subscribers = []
        
        # Performance tracking
        self.metrics = {
            'requests': 0,
            'errors': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'db_reads': 0,
            'db_writes': 0
        }
        
        # Rate limiting
        self.requests = []
        self.request_lock = asyncio.Lock()
        
        # Real-time streaming
        self.is_streaming = False
        self.stream_thread = None
        self.stop_event = Event()
        
        logger.info(f"DataPipeline initialized with {len(self.config.fallback_sources) + 1} data sources")
    
    def _create_data_source(self, source_type: DataSource) -> Dict[str, Any]:
        """Create data source configuration"""
        if source_type == DataSource.YFINANCE:
            return {
                'type': DataSource.YFINANCE,
                'name': 'Yahoo Finance',
                'enabled': True,
                'supports_realtime': False,
                'supports_intraday': True,
                'rate_limit': 2000,
                'market': 'GLOBAL'
            }
        elif source_type == DataSource.ALPACA:
            return {
                'type': DataSource.ALPACA,
                'name': 'Alpaca Markets',
                'enabled': bool(self.config.api_keys.get('alpaca_key')),
                'supports_realtime': True,
                'supports_intraday': True,
                'rate_limit': 200,
                'market': 'US'
            }
        elif source_type == DataSource.POLYGON:
            return {
                'type': DataSource.POLYGON,
                'name': 'Polygon.io',
                'enabled': bool(self.config.api_keys.get('polygon_key')),
                'supports_realtime': True,
                'supports_intraday': True,
                'rate_limit': 5,
                'market': 'US'
            }
        elif source_type == DataSource.NSE:
            return {
                'type': DataSource.NSE,
                'name': 'NSE India',
                'enabled': True,
                'supports_realtime': False,
                'supports_intraday': True,
                'rate_limit': 10,
                'market': 'INDIA'
            }
        elif source_type == DataSource.BSE:
            return {
                'type': DataSource.BSE,
                'name': 'BSE India',
                'enabled': True,
                'supports_realtime': False,
                'supports_intraday': True,
                'rate_limit': 10,
                'market': 'INDIA'
            }
        elif source_type == DataSource.MONEYCONTROL:
            return {
                'type': DataSource.MONEYCONTROL,
                'name': 'MoneyControl',
                'enabled': True,
                'supports_realtime': False,
                'supports_intraday': True,
                'rate_limit': 5,
                'market': 'INDIA'
            }
        elif source_type == DataSource.ECONOMIC_TIMES:
            return {
                'type': DataSource.ECONOMIC_TIMES,
                'name': 'Economic Times',
                'enabled': True,
                'supports_realtime': False,
                'supports_intraday': False,
                'rate_limit': 5,
                'market': 'INDIA'
            }
        elif source_type == DataSource.ALPHA_VANTAGE:
            return {
                'type': DataSource.ALPHA_VANTAGE,
                'name': 'Alpha Vantage',
                'enabled': bool(self.config.api_keys.get('alpha_vantage_key')),
                'supports_realtime': False,
                'supports_intraday': True,
                'rate_limit': 5,
                'market': 'GLOBAL'
            }
        else:
            return {
                'type': DataSource.MOCK,
                'name': 'Mock Data',
                'enabled': True,
                'supports_realtime': True,
                'supports_intraday': True,
                'rate_limit': 1000,
                'market': 'TEST'
            }
    
    def get_historical_data(self,
                          symbol: str,
                          start_date: Optional[datetime] = None,
                          end_date: Optional[datetime] = None,
                          force_refresh: bool = False,
                          add_features: bool = True) -> Optional[pd.DataFrame]:
        """
        Get historical data from best available source
        """
        # Set default dates
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=self.config.history_days)
        
        # Check cache first
        cache_key = self._get_cache_key(symbol, start_date, end_date)
        if not force_refresh:
            cached_data = self._load_from_cache(cache_key)
            if cached_data is not None:
                self.metrics['cache_hits'] += 1
                self.historical_data[symbol] = cached_data
                return self._enhance_data(cached_data, symbol) if add_features else cached_data
        
        self.metrics['cache_misses'] += 1
        
        # Determine market
        market = self._detect_market(symbol)
        
        # Try sources based on market
        data = None
        
        if market == 'INDIA':
            data = self._fetch_indian_data(symbol, start_date, end_date)
        else:
            # Try primary source
            primary_source = self._create_data_source(self.config.primary_source)
            if primary_source['enabled']:
                data = self._fetch_from_source(primary_source, symbol, start_date, end_date)
            
            # Try fallbacks
            if data is None or data.empty:
                for source_type in self.config.fallback_sources:
                    source = self._create_data_source(source_type)
                    if source['enabled']:
                        fallback_data = self._fetch_from_source(source, symbol, start_date, end_date)
                        if fallback_data is not None and not fallback_data.empty:
                            data = fallback_data
                            logger.info(f"Using fallback source {source['name']} for {symbol}")
                            break
        
        # Process data
        if data is not None and not data.empty:
            # Validate
            quality_report = self._validate_data(data, symbol)
            
            # Add features
            if add_features:
                data = self._enhance_data(data, symbol)
            
            # Save to cache
            self._save_to_cache(cache_key, data)
            
            # Save to database
            if self.db_manager:
                source_name = 'unknown'
                if market == 'INDIA':
                    source_name = 'indian_market'
                elif self.config.primary_source:
                    source_name = self.config.primary_source.value
                
                self.db_manager.save_historical_data(symbol, data, source_name, market)
                self.metrics['db_writes'] += 1
            
            # Store in memory
            self.historical_data[symbol] = data
            
            logger.info(f"Loaded {len(data)} records for {symbol} (Market: {market}, Quality: {quality_report.get('score', 0):.2f})")
            return data
        
        logger.warning(f"Failed to load data for {symbol}")
        return None
    
    def _fetch_indian_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from Indian market sources"""
        for source_type in self.config.indian_market_sources:
            try:
                if source_type == DataSource.NSE:
                    data = self.indian_fetcher.fetch_nse_data(symbol, start_date, end_date)
                elif source_type == DataSource.BSE:
                    data = self.indian_fetcher.fetch_bse_data(symbol, start_date, end_date)
                elif source_type == DataSource.MONEYCONTROL:
                    data = self.indian_fetcher.fetch_moneycontrol_data(symbol, start_date, end_date)
                else:
                    continue
                
                if data is not None and not data.empty:
                    logger.info(f"Successfully fetched {symbol} from {source_type.value}")
                    return data
                    
            except Exception as e:
                logger.error(f"Error fetching from {source_type.value}: {e}")
                continue
        
        # Fallback to yfinance for Indian stocks
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date, interval=self.config.data_frequency)
            
            if not data.empty:
                data = data.rename(columns={
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low',
                    'Close': 'close',
                    'Volume': 'volume'
                })
                return data
                
        except Exception as e:
            logger.error(f"Error fetching {symbol} from yfinance: {e}")
        
        return pd.DataFrame()
    
    def _fetch_from_source(self, source: Dict, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from a specific source"""
        self.metrics['requests'] += 1
        
        try:
            source_type = source['type']
            
            if source_type == DataSource.YFINANCE:
                return self._fetch_yfinance_data(symbol, start_date, end_date)
            elif source_type == DataSource.ALPACA:
                return self._fetch_alpaca_data(symbol, start_date, end_date)
            elif source_type == DataSource.POLYGON:
                return self.api_fetcher.fetch_polygon_data(symbol, start_date, end_date)
            elif source_type == DataSource.ALPHA_VANTAGE:
                return self.api_fetcher.fetch_alpha_vantage_data(symbol, self.config.data_frequency)
            elif source_type == DataSource.IEX_CLOUD:
                return self.api_fetcher.fetch_iex_cloud_data(symbol, '1m')
            elif source_type == DataSource.MARKETSTACK:
                return self.api_fetcher.fetch_marketstack_data(symbol, start_date, end_date)
            elif source_type == DataSource.MOCK:
                return self._fetch_mock_data(symbol, start_date, end_date)
            else:
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error fetching from {source.get('name', 'unknown')}: {e}")
            self.metrics['errors'] += 1
            return pd.DataFrame()
    
    def _fetch_yfinance_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from Yahoo Finance"""
        try:
            # Map interval
            interval_map = {
                '1min': '1m', '5min': '5m', '15min': '15m', '30min': '30m',
                '1hour': '1h', '4hour': '4h', 'daily': '1d', 'weekly': '1wk',
                'monthly': '1mo'
            }
            
            interval = interval_map.get(self.config.data_frequency, '1d')
            
            # Download data
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start_date.strftime('%Y-%m-%d'),
                end=end_date.strftime('%Y-%m-%d'),
                interval=interval
            )
            
            if not df.empty:
                # Rename columns
                df = df.rename(columns={
                    'Open': 'open',
                    'High': 'high',
                    'Low': 'low',
                    'Close': 'close',
                    'Volume': 'volume'
                })
                
                # Ensure index is datetime
                if not isinstance(df.index, pd.DatetimeIndex):
                    df.index = pd.to_datetime(df.index)
                
                return df
            
        except Exception as e:
            logger.error(f"Yahoo Finance error for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def _fetch_alpaca_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Fetch data from Alpaca"""
        try:
            api_key = self.config.api_keys.get('alpaca_key')
            secret_key = self.config.api_keys.get('alpaca_secret')
            
            if not api_key or not secret_key:
                return pd.DataFrame()
            
            # Create Alpaca client
            client = tradeapi.REST(api_key, secret_key, 'https://paper-api.alpaca.markets')
            
            # Map timeframe
            timeframe_map = {
                '1min': tradeapi.TimeFrame.Minute,
                '5min': tradeapi.TimeFrame(5, tradeapi.TimeFrameUnit.Minute),
                '15min': tradeapi.TimeFrame(15, tradeapi.TimeFrameUnit.Minute),
                '1hour': tradeapi.TimeFrame.Hour,
                'daily': tradeapi.TimeFrame.Day
            }
            
            timeframe = timeframe_map.get(self.config.data_frequency, tradeapi.TimeFrame.Day)
            
            # Get bars
            bars = client.get_bars(
                symbol,
                timeframe,
                start=start_date.strftime('%Y-%m-%d'),
                end=end_date.strftime('%Y-%m-%d')
            ).df
            
            if not bars.empty:
                bars = bars.rename(columns={
                    'open': 'open',
                    'high': 'high',
                    'low': 'low',
                    'close': 'close',
                    'volume': 'volume'
                })
                
                return bars
                
        except Exception as e:
            logger.error(f"Alpaca error for {symbol}: {e}")
        
        return pd.DataFrame()
    
    def _fetch_mock_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Generate mock data"""
        try:
            # Create date range
            if self.config.data_frequency == 'daily':
                freq = 'D'
            elif 'hour' in self.config.data_frequency:
                freq = 'H'
            else:
                freq = 'T'  # minutes
            
            dates = pd.date_range(start=start_date, end=end_date, freq=freq)
            
            if len(dates) == 0:
                return pd.DataFrame()
            
            # Generate random price data
            np.random.seed(hash(symbol) % 2**32)
            
            base_price = 100 + (hash(symbol) % 900)
            returns = np.random.normal(0.0001, 0.02, len(dates))
            
            prices = base_price * np.exp(np.cumsum(returns))
            
            # Create DataFrame
            df = pd.DataFrame(index=dates)
            df['open'] = prices * (1 + np.random.normal(0, 0.001, len(dates)))
            df['high'] = df['open'] * (1 + np.abs(np.random.normal(0.01, 0.005, len(dates))))
            df['low'] = df['open'] * (1 - np.abs(np.random.normal(0.01, 0.005, len(dates))))
            df['close'] = df['open'] * (1 + np.random.normal(0, 0.005, len(dates)))
            df['volume'] = np.random.randint(1000000, 10000000, len(dates))
            
            return df
            
        except Exception as e:
            logger.error(f"Mock data error for {symbol}: {e}")
            return pd.DataFrame()
    
    def _detect_market(self, symbol: str) -> str:
        """Detect market from symbol"""
        if symbol.endswith('.NS'):
            return 'INDIA'
        elif symbol.endswith('.BO'):
            return 'INDIA'
        elif symbol.endswith('.NSE'):
            return 'INDIA'
        elif any(indicator in symbol.upper() for indicator in ['NIFTY', 'SENSEX', 'BANKNIFTY']):
            return 'INDIA'
        else:
            return 'US'
    
    def _get_cache_key(self, symbol: str, start_date: datetime, end_date: datetime) -> str:
        """Generate cache key"""
        key_str = f"{symbol}_{start_date.date()}_{end_date.date()}_{self.config.data_frequency}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _load_from_cache(self, cache_key: str) -> Optional[pd.DataFrame]:
        """Load from cache"""
        if not self.config.enable_caching:
            return None
        
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        
        if cache_file.exists():
            try:
                mtime = datetime.fromtimestamp(cache_file.stat().st_mtime)
                if datetime.now() - mtime < timedelta(minutes=self.config.cache_ttl_minutes):
                    with open(cache_file, 'rb') as f:
                        data = pickle.load(f)
                    logger.debug(f"Loaded from cache: {cache_key}")
                    return data
            except Exception as e:
                logger.warning(f"Error loading cache {cache_key}: {e}")
        
        return None
    
    def _save_to_cache(self, cache_key: str, data: pd.DataFrame):
        """Save to cache"""
        if not self.config.enable_caching:
            return
        
        try:
            cache_file = self.cache_dir / f"{cache_key}.pkl"
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
            logger.debug(f"Saved to cache: {cache_key}")
        except Exception as e:
            logger.warning(f"Error saving cache {cache_key}: {e}")
    
    def _validate_data(self, df: pd.DataFrame, symbol: str) -> Dict[str, Any]:
        """Validate data quality"""
        report = {
            'symbol': symbol,
            'timestamp': datetime.now(),
            'total_rows': len(df),
            'score': 1.0,
            'issues': []
        }
        
        if df.empty:
            report['score'] = 0.0
            report['issues'].append('Empty dataframe')
            return report
        
        # Check for required columns
        required = ['open', 'high', 'low', 'close']
        missing = [col for col in required if col not in df.columns]
        if missing:
            report['score'] -= 0.2
            report['issues'].append(f'Missing columns: {missing}')
        
        # Check for NaN values
        nan_count = df.isnull().sum().sum()
        if nan_count > 0:
            report['score'] -= 0.1
            report['issues'].append(f'NaN values: {nan_count}')
        
        # Check price validity
        if 'close' in df.columns:
            negative_prices = (df['close'] <= 0).sum()
            if negative_prices > 0:
                report['score'] -= 0.2
                report['issues'].append(f'Negative/zero prices: {negative_prices}')
        
        # Check volume if required
        if self.config.require_volume and 'volume' in df.columns:
            zero_volume = (df['volume'] <= 0).sum()
            if zero_volume > len(df) * 0.1:
                report['score'] -= 0.1
                report['issues'].append(f'High zero volume: {zero_volume}')
        
        # Ensure minimum data points
        if len(df) < self.config.min_data_points:
            report['score'] -= 0.3
            report['issues'].append(f'Insufficient data: {len(df)} < {self.config.min_data_points}')
        
        report['score'] = max(0.0, min(1.0, report['score']))
        
        return report
    
    def _enhance_data(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Add features to data"""
        if df.empty:
            return df
        
        df = df.copy()
        
        # Basic price features
        df['returns'] = df['close'].pct_change()
        df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        
        # Technical indicators if enabled
        if self.config.add_technical_indicators:
            # Moving averages
            for window in [5, 10, 20, 50, 100, 200]:
                df[f'sma_{window}'] = df['close'].rolling(window=window).mean()
                df[f'ema_{window}'] = df['close'].ewm(span=window, adjust=False).mean()
            
            # RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # MACD
            exp1 = df['close'].ewm(span=12, adjust=False).mean()
            exp2 = df['close'].ewm(span=26, adjust=False).mean()
            df['macd'] = exp1 - exp2
            df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        
        # Time features if enabled
        if self.config.add_time_features:
            df['hour'] = df.index.hour
            df['day_of_week'] = df.index.dayofweek
            df['month'] = df.index.month
            df['is_market_hours'] = ((df.index.hour >= 9) & (df.index.hour < 16)).astype(int)
        
        # Fill missing values
        if self.config.fill_missing_data:
            df = df.ffill().bfill()
        
        return df
    
    def get_economic_data(self, indicator: Optional[str] = None) -> Dict[str, Any]:
        """Get economic data"""
        if indicator:
            # Get specific indicator
            data = self.economic_fetcher.fetch_fred_data(indicator, 
                                                         datetime.now() - timedelta(days=365*5),
                                                         datetime.now())
            return {indicator: data}
        else:
            # Get all indicators
            return self.economic_fetcher.get_economic_indicators()
    
    def get_company_info(self, symbol: str) -> Dict[str, Any]:
        """Get company information"""
        market = self._detect_market(symbol)
        
        if market == 'INDIA':
            return self.indian_fetcher.fetch_economic_times_data(symbol)
        else:
            # For US stocks, use yfinance
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                return {
                    'symbol': symbol,
                    'name': info.get('longName', ''),
                    'sector': info.get('sector', ''),
                    'industry': info.get('industry', ''),
                    'market_cap': info.get('marketCap', 0),
                    'pe_ratio': info.get('trailingPE', 0),
                    'dividend_yield': info.get('dividendYield', 0),
                    'beta': info.get('beta', 0),
                    '52_week_high': info.get('fiftyTwoWeekHigh', 0),
                    '52_week_low': info.get('fiftyTwoWeekLow', 0),
                    'timestamp': datetime.now()
                }
            except Exception as e:
                logger.error(f"Error getting company info for {symbol}: {e}")
                return {}
    
    def get_pipeline_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics"""
        return {
            'requests': self.metrics['requests'],
            'errors': self.metrics['errors'],
            'cache_hits': self.metrics['cache_hits'],
            'cache_misses': self.metrics['cache_misses'],
            'cache_hit_rate': self.metrics['cache_hits'] / max(1, self.metrics['cache_hits'] + self.metrics['cache_misses']),
            'db_reads': self.metrics['db_reads'],
            'db_writes': self.metrics['db_writes'],
            'historical_symbols': list(self.historical_data.keys()),
            'is_streaming': self.is_streaming,
            'sources_available': [
                {'name': 'Yahoo Finance', 'enabled': True},
                {'name': 'Alpaca', 'enabled': bool(self.config.api_keys.get('alpaca_key'))},
                {'name': 'NSE India', 'enabled': True},
                {'name': 'BSE India', 'enabled': True},
                {'name': 'MoneyControl', 'enabled': True},
                {'name': 'Alpha Vantage', 'enabled': bool(self.config.api_keys.get('alpha_vantage_key'))}
            ]
        }
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop_real_time_stream()
        logger.info("Data pipeline cleanup completed")

# Example usage
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO, 
                       format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Create pipeline with Indian market support
    config = DataPipelineConfig(
        primary_source=DataSource.YFINANCE,
        fallback_sources=[DataSource.ALPHA_VANTAGE, DataSource.MOCK],
        indian_market_sources=[DataSource.NSE, DataSource.MONEYCONTROL, DataSource.BSE],
        data_frequency="1hour",
        history_days=30,
        add_technical_indicators=True,
        add_time_features=True
    )
    
    pipeline = DataPipeline(config)
    
    try:
        print("=" * 60)
        print("DATA PIPELINE DEMO")
        print("=" * 60)
        
        # Test US stock
        print("\n1. Fetching US stock data (AAPL)...")
        aapl_data = pipeline.get_historical_data("AAPL", days=7)
        if aapl_data is not None:
            print(f"   ✓ Got {len(aapl_data)} records for AAPL")
            print(f"   Latest: {aapl_data.iloc[-1]['close']:.2f}")
        
        # Test Indian stock
        print("\n2. Fetching Indian stock data (RELIANCE.NS)...")
        reliance_data = pipeline.get_historical_data("RELIANCE.NS", days=7)
        if reliance_data is not None:
            print(f"   ✓ Got {len(reliance_data)} records for RELIANCE")
            print(f"   Latest: {reliance_data.iloc[-1]['close']:.2f}")
        
        # Test Nifty
        print("\n3. Fetching Nifty index data...")
        nifty_data = pipeline.get_historical_data("^NSEI", days=7)
        if nifty_data is not None:
            print(f"   ✓ Got {len(nifty_data)} records for NIFTY")
            print(f"   Latest: {nifty_data.iloc[-1]['close']:.2f}")
        
        # Get company info
        print("\n4. Getting company information...")
        reliance_info = pipeline.get_company_info("RELIANCE.NS")
        if reliance_info:
            print(f"   ✓ Got info for RELIANCE")
            for key, value in list(reliance_info.items())[:5]:
                print(f"   {key}: {value}")
        
        # Get economic data
        print("\n5. Getting economic indicators...")
        economic_data = pipeline.get_economic_data()
        if economic_data:
            print(f"   ✓ Got {len(economic_data)} economic indicators")
            for key, value in list(economic_data.items())[:3]:
                print(f"   {key}: {value.get('latest', 'N/A')}")
        
        # Get pipeline stats
        print("\n6. Pipeline Statistics:")
        stats = pipeline.get_pipeline_stats()
        for key, value in stats.items():
            if isinstance(value, (int, float)):
                print(f"   {key}: {value}")
        
        print("\n" + "=" * 60)
        print("DEMO COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error during demo: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pipeline.cleanup()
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
