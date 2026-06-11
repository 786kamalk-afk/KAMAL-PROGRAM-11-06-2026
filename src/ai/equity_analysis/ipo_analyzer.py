import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Complete IPO Analysis System with Real-time Indian Market Data
Sources: NSE, BSE, Screener.in, Moneycontrol, Economic Times, Chittorgarh, IPO Watch, Grey Market
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass, asdict
import requests
from bs4 import BeautifulSoup
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from enum import Enum
import warnings
warnings.filterwarnings('ignore')
import yfinance as yf
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import pickle
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from transformers import pipeline
from textblob import TextBlob

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database setup
Base = declarative_base()

class IPORecord(Base):
    __tablename__ = 'ipo_records'
    
    id = Column(Integer, primary_key=True)
    company_name = Column(String(200))
    symbol = Column(String(50))
    issue_date = Column(DateTime)
    listing_date = Column(DateTime)
    price_band_low = Column(Float)
    price_band_high = Column(Float)
    lot_size = Column(Integer)
    issue_size = Column(Float)
    listing_price = Column(Float)
    current_price = Column(Float)
    listing_gains = Column(Float)
    overall_score = Column(Float)
    recommendation = Column(String(50))
    analysis_date = Column(DateTime, default=datetime.now())
    raw_data = Column(Text)  # JSON string of all collected data

class Recommendation(Enum):
    """IPO recommendation categories"""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    NEUTRAL = "NEUTUAL"
    AVOID = "AVOID"
    STRONG_AVOID = "STRONG_AVOID"

@dataclass
class IPOAnalysis:
    """IPO analysis result"""
    company_name: str
    ipo_symbol: str
    issue_date: datetime
    listing_date: datetime
    price_band: Tuple[float, float]
    lot_size: int
    total_issue_size: float
    
    # Analysis scores (0-100)
    overall_score: float
    fundamental_score: float
    valuation_score: float
    growth_score: float
    market_sentiment_score: float
    grey_market_premium: float
    
    # Key metrics
    pe_ratio_pre_ipo: float
    pe_ratio_post_ipo: float
    industry_pe: float
    roe: float
    roce: float
    debt_to_equity: float
    revenue_growth_3y: float
    profit_growth_3y: float
    eps: float
    book_value: float
    
    # Subscription details
    qib_subscription: float
    hni_subscription: float
    retail_subscription: float
    total_subscription: float
    employee_subscription: float
    
    # Market data
    listing_price: Optional[float] = None
    current_price: Optional[float] = None
    listing_gains: Optional[float] = None
    current_gains: Optional[float] = None
    volatility: Optional[float] = None
    beta: Optional[float] = None
    
    # Sentiment analysis
    news_sentiment: float = 0.0
    social_sentiment: float = 0.0
    analyst_sentiment: float = 0.0
    
    # Red flags
    red_flags: List[str] = None
    
    # Raw data from sources
    raw_data: Dict = None
    
    def __post_init__(self):
        if self.red_flags is None:
            self.red_flags = []

class IPOMarketDataFetcher:
    """Fetches IPO data from various Indian market sources"""
    
    def __init__(self, use_selenium: bool = True):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.use_selenium = use_selenium
        self.driver = None
        
        # Cache to avoid repeated requests
        self.cache = {}
        self.cache_expiry = {}
        
        # API endpoints and URLs
        self.sources = {
            'nse': 'https://www.nseindia.com/api/ipo-current-issue',
            'bse': 'https://api.bseindia.com/BseIndiaAPI/api/ListofIPOs/w',
            'moneycontrol': 'https://www.moneycontrol.com/ipo/ipo-snapshot/',
            'economictimes': 'https://economictimes.indiatimes.com/ipo',
            'screener': 'https://www.screener.in/api/company/',
            'chittorgarh': 'https://www.chittorgarh.com/ajaxHandler/ipo_AjaxHandler.ashx',
            'ipowatch': 'https://www.ipowatch.in/',
            'grey_market': 'https://www.ipogmp.com/'
        }
        
    def init_selenium(self):
        """Initialize Selenium WebDriver for dynamic content"""
        if self.use_selenium and not self.driver:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def fetch_from_nse(self, symbol: str = None) -> Dict:
        """Fetch IPO data from NSE India"""
        try:
            url = "https://www.nseindia.com/api/ipo-master"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if symbol:
                    # Filter for specific IPO
                    for ipo in data.get('data', []):
                        if ipo.get('symbol', '').upper() == symbol.upper():
                            return self._parse_nse_data(ipo)
                
                # Return all current IPOs
                current_ipos = []
                for ipo in data.get('data', []):
                    if ipo.get('issueStatus') == 'CURRENT':
                        current_ipos.append(self._parse_nse_data(ipo))
                
                return {'current_ipos': current_ipos}
            
        except Exception as e:
            logger.error(f"NSE fetch error: {e}")
        
        return {}
    
    def _parse_nse_data(self, ipo_data: Dict) -> Dict:
        """Parse NSE IPO data"""
        return {
            'company_name': ipo_data.get('companyName', ''),
            'symbol': ipo_data.get('symbol', ''),
            'issue_date_start': self._parse_date(ipo_data.get('issueOpenDate')),
            'issue_date_end': self._parse_date(ipo_data.get('issueCloseDate')),
            'listing_date': self._parse_date(ipo_data.get('listingDate')),
            'price_band_low': float(ipo_data.get('priceBandFrom', 0)),
            'price_band_high': float(ipo_data.get('priceBandTo', 0)),
            'lot_size': int(ipo_data.get('marketLot', 0)),
            'issue_size': float(ipo_data.get('issueSize', 0)),
            'min_investment': float(ipo_data.get('minBidAmount', 0)),
            'max_investment': float(ipo_data.get('maxBidAmount', 0)),
            'face_value': float(ipo_data.get('faceValue', 10)),
            'source': 'nse'
        }
    
    def fetch_from_bse(self, symbol: str = None) -> Dict:
        """Fetch IPO data from BSE"""
        try:
            url = "https://api.bseindia.com/BseIndiaAPI/api/IPOAllData/w"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if symbol:
                    for ipo in data.get('Table', []):
                        if ipo.get('SCRIP_CD') == symbol or ipo.get('COMP_NAME', '').upper() == symbol.upper():
                            return self._parse_bse_data(ipo)
                
                current_ipos = []
                for ipo in data.get('Table', []):
                    if ipo.get('IPO_STATUS') == 'OPEN':
                        current_ipos.append(self._parse_bse_data(ipo))
                
                return {'current_ipos': current_ipos}
            
        except Exception as e:
            logger.error(f"BSE fetch error: {e}")
        
        return {}
    
    def _parse_bse_data(self, ipo_data: Dict) -> Dict:
        """Parse BSE IPO data"""
        return {
            'company_name': ipo_data.get('COMP_NAME', ''),
            'symbol': ipo_data.get('SCRIP_CD', ''),
            'issue_date_start': self._parse_date(ipo_data.get('ISSUE_OPEN_DATE')),
            'issue_date_end': self._parse_date(ipo_data.get('ISSUE_CLOSE_DATE')),
            'listing_date': self._parse_date(ipo_data.get('LISTING_DATE')),
            'price_band_low': float(ipo_data.get('PRICE_BAND_FROM', 0)),
            'price_band_high': float(ipo_data.get('PRICE_BAND_TO', 0)),
            'lot_size': int(ipo_data.get('MARKET_LOT', 0)),
            'issue_size': float(ipo_data.get('ISSUE_SIZE', 0)),
            'face_value': float(ipo_data.get('FACE_VALUE', 10)),
            'source': 'bse'
        }
    
    def fetch_from_moneycontrol(self, company_name: str) -> Dict:
        """Fetch detailed IPO data from Moneycontrol"""
        try:
            # Format company name for URL
            formatted_name = company_name.lower().replace(' ', '-').replace('.', '').replace(',', '')
            url = f"https://www.moneycontrol.com/ipo/{formatted_name}-ipo.html"
            
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            data = {
                'company_name': company_name,
                'source': 'moneycontrol'
            }
            
            # Extract key metrics
            key_metrics = soup.find_all('div', class_='keymetr')
            for metric in key_metrics:
                text = metric.get_text().strip()
                if 'Issue Price' in text:
                    data['issue_price'] = self._extract_number(text)
                elif 'Listing Price' in text:
                    data['listing_price'] = self._extract_number(text)
                elif 'Current Price' in text:
                    data['current_price'] = self._extract_number(text)
            
            # Extract subscription data
            sub_section = soup.find('div', {'id': 'subscription'})
            if sub_section:
                tables = sub_section.find_all('table')
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 2:
                            category = cells[0].get_text().strip()
                            value = cells[1].get_text().strip()
                            if 'QIB' in category:
                                data['qib_subscription'] = self._extract_number(value)
                            elif 'HNI' in category:
                                data['hni_subscription'] = self._extract_number(value)
                            elif 'Retail' in category:
                                data['retail_subscription'] = self._extract_number(value)
            
            # Extract financial data
            fin_section = soup.find('div', {'id': 'financials'})
            if fin_section:
                tables = fin_section.find_all('table')
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 2:
                            metric = cells[0].get_text().strip()
                            value = cells[1].get_text().strip()
                            if 'Revenue' in metric:
                                data['revenue'] = self._extract_number(value)
                            elif 'Profit' in metric:
                                data['profit'] = self._extract_number(value)
                            elif 'EPS' in metric:
                                data['eps'] = self._extract_number(value)
            
            return data
            
        except Exception as e:
            logger.error(f"Moneycontrol fetch error: {e}")
            return {}
    
    def fetch_from_economictimes(self, company_name: str) -> Dict:
        """Fetch IPO data from Economic Times"""
        try:
            formatted_name = company_name.lower().replace(' ', '-')
            url = f"https://economictimes.indiatimes.com/markets/ipos/fpos/{formatted_name}/ipo/companyid-"
            
            if self.use_selenium:
                self.init_selenium()
                self.driver.get(url)
                time.sleep(3)
                
                # Wait for page to load
                wait = WebDriverWait(self.driver, 10)
                page_source = self.driver.page_source
                soup = BeautifulSoup(page_source, 'html.parser')
            else:
                response = self.session.get(url, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
            
            data = {
                'company_name': company_name,
                'source': 'economictimes'
            }
            
            # Extract key information
            key_info = soup.find_all('div', class_='keyInfo')
            for info in key_info:
                rows = info.find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) >= 2:
                        key = cells[0].get_text().strip()
                        value = cells[1].get_text().strip()
                        
                        if 'Issue Size' in key:
                            data['issue_size'] = self._extract_number(value)
                        elif 'Price Band' in key:
                            prices = re.findall(r'\d+', value)
                            if len(prices) >= 2:
                                data['price_band_low'] = float(prices[0])
                                data['price_band_high'] = float(prices[1])
                        elif 'Listing Date' in key:
                            data['listing_date'] = self._parse_date(value)
            
            # Extract news sentiment
            news_section = soup.find('div', class_='newsList')
            if news_section:
                news_items = news_section.find_all('li')
                headlines = [item.get_text().strip() for item in news_items[:10]]
                data['news_headlines'] = headlines
                data['news_sentiment'] = self._analyze_sentiment(headlines)
            
            return data
            
        except Exception as e:
            logger.error(f"Economic Times fetch error: {e}")
            return {}
    
    def fetch_from_screener(self, company_name: str) -> Dict:
        """Fetch detailed financials from Screener.in"""
        try:
            formatted_name = company_name.lower().replace(' ', '-')
            url = f"https://www.screener.in/company/{formatted_name}/"
            
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            data = {
                'company_name': company_name,
                'source': 'screener'
            }
            
            # Extract key ratios
            ratios_section = soup.find('section', {'id': 'ratios'})
            if ratios_section:
                tables = ratios_section.find_all('table')
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 2:
                            metric = cells[0].get_text().strip()
                            value = cells[1].get_text().strip()
                            
                            if 'ROE' in metric:
                                data['roe'] = self._extract_number(value)
                            elif 'ROCE' in metric:
                                data['roce'] = self._extract_number(value)
                            elif 'Debt to equity' in metric:
                                data['debt_to_equity'] = self._extract_number(value)
                            elif 'P/E' in metric:
                                data['pe_ratio'] = self._extract_number(value)
                            elif 'Industry P/E' in metric:
                                data['industry_pe'] = self._extract_number(value)
            
            # Extract profit & loss
            pl_section = soup.find('section', {'id': 'profit-loss'})
            if pl_section:
                tables = pl_section.find_all('table')
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 5:  # Last 3 years data
                            metric = cells[0].get_text().strip()
                            if 'Revenue' in metric:
                                revenues = [self._extract_number(cells[i].get_text()) for i in range(1, 4)]
                                if len(revenues) == 3:
                                    data['revenue_3y'] = revenues
                                    data['revenue_growth'] = ((revenues[2] - revenues[0]) / revenues[0]) * 100
                            elif 'Net Profit' in metric:
                                profits = [self._extract_number(cells[i].get_text()) for i in range(1, 4)]
                                if len(profits) == 3:
                                    data['profit_3y'] = profits
                                    data['profit_growth'] = ((profits[2] - profits[0]) / profits[0]) * 100
            
            # Extract quarter results
            quarter_section = soup.find('section', {'id': 'quarters'})
            if quarter_section:
                tables = quarter_section.find_all('table')
                for table in tables:
                    rows = table.find_all('tr')
                    for row in rows:
                        cells = row.find_all('td')
                        if len(cells) >= 2:
                            metric = cells[0].get_text().strip()
                            if 'EPS' in metric:
                                data['eps'] = self._extract_number(cells[1].get_text())
            
            return data
            
        except Exception as e:
            logger.error(f"Screener fetch error: {e}")
            return {}
    
    def fetch_from_chittorgarh(self) -> Dict:
        """Fetch comprehensive IPO data from Chittorgarh"""
        try:
            url = "https://www.chittorgarh.com/ajaxHandler/ipo_AjaxHandler.ashx"
            payload = {
                'call': 'CurrentOpenIPO',
                'random': str(int(time.time()))
            }
            
            response = self.session.post(url, data=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_chittorgarh_data(data)
            
        except Exception as e:
            logger.error(f"Chittorgarh fetch error: {e}")
        
        return {}
    
    def _parse_chittorgarh_data(self, data: Dict) -> Dict:
        """Parse Chittorgarh IPO data"""
        ipos = []
        for item in data.get('data', []):
            ipo = {
                'company_name': item.get('CompanyName', ''),
                'symbol': item.get('Symbol', ''),
                'issue_date': self._parse_date(item.get('IssueOpenDate')),
                'issue_end_date': self._parse_date(item.get('IssueCloseDate')),
                'listing_date': self._parse_date(item.get('ListingDate')),
                'price_band_low': float(item.get('PriceBandFrom', 0)),
                'price_band_high': float(item.get('PriceBandTo', 0)),
                'lot_size': int(item.get('MarketLot', 0)),
                'issue_size': float(item.get('IssueSizeRsCr', 0)),
                'min_investment': float(item.get('MinInvestment', 0)),
                'listing_price': float(item.get('ListingPrice', 0)),
                'current_price': float(item.get('CMP', 0)),
                'listing_gains': float(item.get('ListingGains', 0)),
                'grey_market_premium': float(item.get('GMP', 0)),
                'qib_subscription': float(item.get('QIB', 0)),
                'hni_subscription': float(item.get('HNI', 0)),
                'retail_subscription': float(item.get('Retail', 0)),
                'total_subscription': float(item.get('Total', 0)),
                'source': 'chittorgarh'
            }
            ipos.append(ipo)
        
        return {'current_ipos': ipos}
    
    def fetch_grey_market_premium(self, company_name: str) -> Dict:
        """Fetch Grey Market Premium data"""
        try:
            # Multiple GMP sources
            sources = [
                "https://www.ipogmp.com/",
                "https://www.gmpi.in/",
                "https://www.ipoerm.com/"
            ]
            
            for source_url in sources:
                try:
                    response = self.session.get(source_url, timeout=5)
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Look for company in tables
                    tables = soup.find_all('table')
                    for table in tables:
                        rows = table.find_all('tr')
                        for row in rows:
                            cells = row.find_all('td')
                            if len(cells) >= 3:
                                name = cells[0].get_text().strip()
                                if company_name.lower() in name.lower():
                                    return {
                                        'company_name': name,
                                        'grey_market_premium': self._extract_number(cells[1].get_text()),
                                        'estimated_listing_price': self._extract_number(cells[2].get_text()),
                                        'source': source_url
                                    }
                except:
                    continue
            
        except Exception as e:
            logger.error(f"GMP fetch error: {e}")
        
        return {}
    
    def fetch_competitor_analysis(self, company_name: str, industry: str = None) -> Dict:
        """Fetch competitor analysis data"""
        try:
            # Use Yahoo Finance for peer comparison
            if not industry:
                # Try to determine industry from Screener
                screener_data = self.fetch_from_screener(company_name)
                industry = screener_data.get('industry', '')
            
            # Search for industry peers
            search_url = f"https://query2.finance.yahoo.com/v1/finance/search?q={industry}+sector"
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                peers = data.get('quotes', [])[:10]
                
                peer_data = []
                for peer in peers:
                    symbol = peer.get('symbol', '')
                    if symbol.endswith('.NS'):
                        try:
                            stock = yf.Ticker(symbol)
                            info = stock.info
                            
                            peer_info = {
                                'company': peer.get('longname', peer.get('shortname', '')),
                                'symbol': symbol,
                                'market_cap': info.get('marketCap', 0),
                                'pe_ratio': info.get('trailingPE', 0),
                                'roe': info.get('returnOnEquity', 0) * 100 if info.get('returnOnEquity') else 0,
                                'debt_to_equity': info.get('debtToEquity', 0),
                                'profit_margin': info.get('profitMargins', 0) * 100 if info.get('profitMargins') else 0
                            }
                            peer_data.append(peer_info)
                        except:
                            continue
                
                return {
                    'industry': industry,
                    'peers': peer_data,
                    'average_pe': np.mean([p.get('pe_ratio', 0) for p in peer_data if p.get('pe_ratio', 0) > 0]) if peer_data else 0,
                    'average_roe': np.mean([p.get('roe', 0) for p in peer_data if p.get('roe', 0) > 0]) if peer_data else 0
                }
            
        except Exception as e:
            logger.error(f"Competitor analysis error: {e}")
        
        return {}
    
    def fetch_all_sources(self, company_name: str) -> Dict:
        """Fetch data from all sources concurrently"""
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(self.fetch_from_nse, company_name): 'nse',
                executor.submit(self.fetch_from_bse, company_name): 'bse',
                executor.submit(self.fetch_from_moneycontrol, company_name): 'moneycontrol',
                executor.submit(self.fetch_from_economictimes, company_name): 'economictimes',
                executor.submit(self.fetch_from_screener, company_name): 'screener',
                executor.submit(self.fetch_grey_market_premium, company_name): 'gmp',
                executor.submit(self.fetch_competitor_analysis, company_name): 'competitors'
            }
            
            results = {}
            for future in as_completed(futures):
                source = futures[future]
                try:
                    data = future.result(timeout=10)
                    if data:
                        results[source] = data
                except Exception as e:
                    logger.error(f"Error fetching from {source}: {e}")
            
            return results
    
    def _extract_number(self, text: str) -> float:
        """Extract number from text string"""
        if not text:
            return 0.0
        
        # Remove commas and percentage signs
        text = text.replace(',', '').replace('%', '')
        
        # Extract number using regex
        numbers = re.findall(r'[-+]?\d*\.?\d+', text)
        if numbers:
            return float(numbers[0])
        return 0.0
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse various date formats"""
        if not date_str:
            return None
        
        try:
            # Try common formats
            formats = [
                '%d-%b-%Y', '%d/%m/%Y', '%Y-%m-%d',
                '%b %d, %Y', '%d %b %Y', '%d-%m-%Y'
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(date_str.strip(), fmt)
                except:
                    continue
            
            return None
        except:
            return None
    
    def _analyze_sentiment(self, texts: List[str]) -> float:
        """Analyze sentiment of news headlines"""
        if not texts:
            return 0.0
        
        sentiments = []
        for text in texts:
            blob = TextBlob(text)
            sentiments.append(blob.sentiment.polarity)
        
        return np.mean(sentiments) if sentiments else 0.0

class IPOAnalyzer:
    """Main IPO analysis engine"""
    
    def __init__(self, db_path: str = 'ipo_database.db'):
        self.fetcher = IPOMarketDataFetcher()
        self.sentiment_analyzer = pipeline("sentiment-analysis")
        
        # Initialize database
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        
        # Weight configuration for scoring
        self.weights = {
            'fundamental': 0.30,
            'valuation': 0.25,
            'growth': 0.20,
            'market_sentiment': 0.15,
            'risk': 0.10
        }
        
        # Thresholds
        self.thresholds = {
            'strong_buy': 80,
            'buy': 70,
            'neutral': 60,
            'avoid': 50
        }
    
    def analyze_ipo(self, company_name: str, use_cache: bool = True) -> IPOAnalysis:
        """Complete IPO analysis"""
        logger.info(f"Analyzing IPO for {company_name}")
        
        # Step 1: Fetch data from all sources
        if use_cache and company_name in self.fetcher.cache:
            raw_data = self.fetcher.cache[company_name]
        else:
            raw_data = self.fetcher.fetch_all_sources(company_name)
            self.fetcher.cache[company_name] = raw_data
        
        # Step 2: Consolidate data
        consolidated = self._consolidate_data(raw_data, company_name)
        
        # Step 3: Calculate scores
        scores = self._calculate_all_scores(consolidated)
        
        # Step 4: Identify red flags
        red_flags = self._identify_red_flags(consolidated, scores)
        
        # Step 5: Create analysis object
        analysis = IPOAnalysis(
            company_name=company_name,
            ipo_symbol=consolidated.get('symbol', ''),
            issue_date=consolidated.get('issue_date'),
            listing_date=consolidated.get('listing_date'),
            price_band=(
                consolidated.get('price_band_low', 0),
                consolidated.get('price_band_high', 0)
            ),
            lot_size=consolidated.get('lot_size', 0),
            total_issue_size=consolidated.get('issue_size', 0),
            
            overall_score=scores['overall'],
            fundamental_score=scores['fundamental'],
            valuation_score=scores['valuation'],
            growth_score=scores['growth'],
            market_sentiment_score=scores['market_sentiment'],
            grey_market_premium=consolidated.get('grey_market_premium', 0),
            
            pe_ratio_pre_ipo=consolidated.get('pe_ratio_pre', 0),
            pe_ratio_post_ipo=consolidated.get('pe_ratio_post', 0),
            industry_pe=consolidated.get('industry_pe', 0),
            roe=consolidated.get('roe', 0),
            roce=consolidated.get('roce', 0),
            debt_to_equity=consolidated.get('debt_to_equity', 0),
            revenue_growth_3y=consolidated.get('revenue_growth', 0),
            profit_growth_3y=consolidated.get('profit_growth', 0),
            eps=consolidated.get('eps', 0),
            book_value=consolidated.get('book_value', 0),
            
            qib_subscription=consolidated.get('qib_subscription', 0),
            hni_subscription=consolidated.get('hni_subscription', 0),
            retail_subscription=consolidated.get('retail_subscription', 0),
            total_subscription=consolidated.get('total_subscription', 0),
            employee_subscription=consolidated.get('employee_subscription', 0),
            
            listing_price=consolidated.get('listing_price'),
            current_price=consolidated.get('current_price'),
            listing_gains=consolidated.get('listing_gains'),
            current_gains=consolidated.get('current_gains'),
            volatility=consolidated.get('volatility'),
            beta=consolidated.get('beta'),
            
            news_sentiment=consolidated.get('news_sentiment', 0),
            social_sentiment=consolidated.get('social_sentiment', 0),
            analyst_sentiment=consolidated.get('analyst_sentiment', 0),
            
            red_flags=red_flags,
            raw_data=raw_data
        )
        
        # Step 6: Save to database
        self._save_to_database(analysis)
        
        return analysis
    
    def _consolidate_data(self, raw_data: Dict, company_name: str) -> Dict:
        """Consolidate data from multiple sources"""
        consolidated = {'company_name': company_name}
        
        # Priority order for data sources
        sources_priority = ['screener', 'chittorgarh', 'nse', 'bse', 'moneycontrol', 'economictimes']
        
        for source in sources_priority:
            if source in raw_data:
                data = raw_data[source]
                
                # Merge data, preferring non-zero values
                for key, value in data.items():
                    if key not in consolidated or (consolidated[key] == 0 and value != 0):
                        if isinstance(value, (int, float)) and not np.isnan(value):
                            consolidated[key] = value
        
        # Handle special cases
        if 'grey_market_premium' not in consolidated and 'gmp' in raw_data:
            consolidated['grey_market_premium'] = raw_data['gmp'].get('grey_market_premium', 0)
        
        return consolidated
    
    def _calculate_all_scores(self, data: Dict) -> Dict:
        """Calculate all component scores"""
        scores = {}
        
        scores['fundamental'] = self._calculate_fundamental_score(data)
        scores['valuation'] = self._calculate_valuation_score(data)
        scores['growth'] = self._calculate_growth_score(data)
        scores['market_sentiment'] = self._calculate_market_sentiment_score(data)
        scores['risk'] = self._calculate_risk_score(data)
        
        # Calculate overall score
        scores['overall'] = sum(
            scores[component] * weight 
            for component, weight in self.weights.items()
        )
        
        return scores
    
    def _calculate_fundamental_score(self, data: Dict) -> float:
        """Calculate fundamental analysis score"""
        score = 50  # Base score
        
        # ROE scoring
        roe = data.get('roe', 0)
        if roe > 25:
            score += 20
        elif roe > 18:
            score += 15
        elif roe > 12:
            score += 10
        elif roe > 8:
            score += 5
        elif roe < 5:
            score -= 15
        
        # ROCE scoring
        roce = data.get('roce', 0)
        if roce > 25:
            score += 15
        elif roce > 20:
            score += 10
        elif roce > 15:
            score += 5
        elif roce < 10:
            score -= 10
        
        # Debt to Equity scoring
        debt_to_equity = data.get('debt_to_equity', 0)
        if debt_to_equity < 0.5:
            score += 15
        elif debt_to_equity < 1:
            score += 10
        elif debt_to_equity < 2:
            score += 5
        elif debt_to_equity > 3:
            score -= 15
        elif debt_to_equity > 5:
            score -= 25
        
        # Profit margin consideration
        eps = data.get('eps', 0)
        if eps > 20:
            score += 10
        elif eps > 10:
            score += 5
        elif eps < 0:
            score -= 20
        
        return max(0, min(100, score))
    
    def _calculate_valuation_score(self, data: Dict) -> float:
        """Calculate valuation attractiveness score"""
        score = 50
        
        pe_post = data.get('pe_ratio_post_ipo', 0)
        industry_pe = data.get('industry_pe', 0)
        
        if industry_pe > 0 and pe_post > 0:
            # Compare with industry average
            pe_ratio = pe_post / industry_pe
            
            if pe_ratio < 0.7:
                score += 25  # Undervalued compared to industry
            elif pe_ratio < 0.9:
                score += 15
            elif pe_ratio < 1.1:
                score += 0  # Fairly valued
            elif pe_ratio < 1.3:
                score -= 10
            elif pe_ratio < 1.5:
                score -= 20
            else:
                score -= 30  # Overvalued
        
        # Absolute P/E check
        if pe_post > 0:
            if pe_post < 15:
                score += 15
            elif pe_post < 25:
                score += 5
            elif pe_post < 35:
                score -= 10
            elif pe_post < 50:
                score -= 20
            else:
                score -= 30
        
        # Price to Book Value check if available
        book_value = data.get('book_value', 0)
        if book_value > 0:
            avg_price = np.mean([data.get('price_band_low', 0), data.get('price_band_high', 0)])
            if avg_price > 0:
                pb_ratio = avg_price / book_value
                if pb_ratio < 2:
                    score += 10
                elif pb_ratio < 3:
                    score += 5
                elif pb_ratio > 5:
                    score -= 10
        
        return max(0, min(100, score))
    
    def _calculate_growth_score(self, data: Dict) -> float:
        """Calculate growth potential score"""
        score = 50
        
        revenue_growth = data.get('revenue_growth', 0)
        profit_growth = data.get('profit_growth', 0)
        
        # Revenue growth scoring
        if revenue_growth > 30:
            score += 20
        elif revenue_growth > 20:
            score += 15
        elif revenue_growth > 10:
            score += 10
        elif revenue_growth > 5:
            score += 5
        elif revenue_growth < 0:
            score -= 20
        
        # Profit growth scoring
        if profit_growth > 40:
            score += 20
        elif profit_growth > 25:
            score += 15
        elif profit_growth > 15:
            score += 10
        elif profit_growth > 5:
            score += 5
        elif profit_growth < 0:
            score -= 20
        
        # Consistency check (if we have yearly data)
        if 'revenue_3y' in data:
            revenues = data['revenue_3y']
            if len(revenues) == 3:
                # Check for consistent growth
                growth_rates = [(revenues[i] - revenues[i-1]) / revenues[i-1] for i in range(1, 3)]
                if all(g > 0 for g in growth_rates):
                    score += 10  # Consistent growth bonus
        
        return max(0, min(100, score))
    
    def _calculate_market_sentiment_score(self, data: Dict) -> float:
        """Calculate market sentiment score"""
        score = 50
        
        # Subscription data scoring
        retail_sub = data.get('retail_subscription', 0)
        qib_sub = data.get('qib_subscription', 0)
        hni_sub = data.get('hni_subscription', 0)
        total_sub = data.get('total_subscription', 0)
        
        # Retail subscription is key
        if retail_sub > 50:
            score += 25
        elif retail_sub > 20:
            score += 15
        elif retail_sub > 10:
            score += 10
        elif retail_sub > 3:
            score += 5
        elif retail_sub < 1:
            score -= 20
        
        # QIB subscription
        if qib_sub > 100:
            score += 15
        elif qib_sub > 50:
            score += 10
        elif qib_sub > 20:
            score += 5
        elif qib_sub < 1:
            score -= 10
        
        # HNI subscription
        if hni_sub > 200:
            score += 15
        elif hni_sub > 100:
            score += 10
        elif hni_sub > 50:
            score += 5
        elif hni_sub < 1:
            score -= 10
        
        # Grey Market Premium
        gmp = data.get('grey_market_premium', 0)
        if gmp > 30:
            score += 20  # Very positive sentiment
        elif gmp > 20:
            score += 15
        elif gmp > 10:
            score += 10
        elif gmp > 0:
            score += 5
        elif gmp < 0:
            score -= 25  # Negative GMP is bad sign
        elif gmp < -10:
            score -= 35
        
        # News sentiment
        news_sentiment = data.get('news_sentiment', 0)
        if news_sentiment > 0.3:
            score += 10
        elif news_sentiment > 0.1:
            score += 5
        elif news_sentiment < -0.1:
            score -= 10
        
        return max(0, min(100, score))
    
    def _calculate_risk_score(self, data: Dict) -> float:
        """Calculate risk assessment score (higher = lower risk)"""
        score = 70  # Base assuming moderate risk
        
        red_flags = self._identify_red_flags(data, {})
        
        # Deduct for each red flag
        for flag in red_flags:
            if 'HIGH' in flag or 'VERY HIGH' in flag or 'negative' in flag.lower():
                score -= 15
            elif 'WARNING' in flag or 'caution' in flag.lower():
                score -= 10
            elif 'NOTE' in flag:
                score -= 5
        
        # Company size consideration (larger companies = lower risk)
        issue_size = data.get('issue_size', 0)
        if issue_size > 1000:  # Large issue
            score += 10
        elif issue_size > 500:
            score += 5
        elif issue_size < 100:  # Small issue
            score -= 10
        
        # Debt level risk
        debt_to_equity = data.get('debt_to_equity', 0)
        if debt_to_equity > 3:
            score -= 15
        elif debt_to_equity > 2:
            score -= 10
        elif debt_to_equity < 0.5:
            score += 5
        
        return max(0, min(100, score))
    
    def _identify_red_flags(self, data: Dict, scores: Dict) -> List[str]:
        """Identify potential red flags"""
        red_flags = []
        
        # High P/E ratio
        if data.get('pe_ratio_post_ipo', 0) > 50:
            red_flags.append("HIGH: P/E ratio > 50 - Potentially overvalued")
        elif data.get('pe_ratio_post_ipo', 0) > 35:
            red_flags.append("WARNING: P/E ratio > 35 - Expensive valuation")
        
        # High debt
        if data.get('debt_to_equity', 0) > 3:
            red_flags.append("HIGH: Debt to Equity > 3 - High leverage risk")
        elif data.get('debt_to_equity', 0) > 2:
            red_flags.append("WARNING: Debt to Equity > 2 - Elevated debt levels")
        
        # Low ROE/ROCE
        if data.get('roe', 0) < 8:
            red_flags.append("WARNING: ROE < 8% - Poor return on equity")
        if data.get('roce', 0) < 12:
            red_flags.append("NOTE: ROCE < 12% - Below average capital efficiency")
        
        # Negative growth
        if data.get('revenue_growth', 0) < 0:
            red_flags.append("HIGH: Negative revenue growth - Business declining")
        if data.get('profit_growth', 0) < 0:
            red_flags.append("HIGH: Negative profit growth - Profitability issues")
        
        # Poor subscription
        if data.get('retail_subscription', 0) < 1:
            red_flags.append("VERY HIGH: Retail subscription < 1x - Low investor interest")
        elif data.get('retail_subscription', 0) < 3:
            red_flags.append("HIGH: Retail subscription < 3x - Weak retail demand")
        
        # Negative GMP
        if data.get('grey_market_premium', 0) < 0:
            red_flags.append("VERY HIGH: Negative Grey Market Premium - Expected listing loss")
        elif data.get('grey_market_premium', 0) < 5:
            red_flags.append("WARNING: Low GMP (<5%) - Weak grey market demand")
        
        # Small issue size
        if data.get('issue_size', 0) < 100:
            red_flags.append("NOTE: Small issue size (<100 Cr) - Higher volatility risk")
        
        # Check industry concentration if available
        if 'competitors' in data.get('raw_data', {}):
            industry_data = data['raw_data']['competitors']
            if industry_data.get('average_pe', 0) > 0:
                pe_ratio = data.get('pe_ratio_post_ipo', 0)
                industry_pe = industry_data['average_pe']
                if pe_ratio > industry_pe * 1.5:
                    red_flags.append(f"HIGH: P/E {pe_ratio:.1f} vs industry {industry_pe:.1f} - Overvalued relative to peers")
        
        return red_flags
    
    def get_recommendation(self, analysis: IPOAnalysis) -> Tuple[Recommendation, str, List[str]]:
        """Generate investment recommendation with detailed reasoning"""
        
        score = analysis.overall_score
        
        if score >= self.thresholds['strong_buy']:
            recommendation = Recommendation.STRONG_BUY
            reasoning = "Exceptional fundamentals, attractive valuation, strong growth prospects, and positive market sentiment."
        elif score >= self.thresholds['buy']:
            recommendation = Recommendation.BUY
            reasoning = "Strong fundamentals with reasonable valuation and good growth potential."
        elif score >= self.thresholds['neutral']:
            recommendation = Recommendation.NEUTRAL
            reasoning = "Average investment opportunity. Could consider for portfolio diversification but monitor closely."
        elif score >= self.thresholds['avoid']:
            recommendation = Recommendation.AVOID
            reasoning = "Below average metrics with several concerns. Better opportunities likely available."
        else:
            recommendation = Recommendation.STRONG_AVOID
            reasoning = "Poor fundamentals, overvaluation, weak market sentiment, or significant red flags."
        
        # Add score-based details
        reasoning += f"\n\nScore Breakdown:"
        reasoning += f"\n• Overall: {score:.1f}/100"
        reasoning += f"\n• Fundamentals: {analysis.fundamental_score:.1f}/100"
        reasoning += f"\n• Valuation: {analysis.valuation_score:.1f}/100"
        reasoning += f"\n• Growth: {analysis.growth_score:.1f}/100"
        reasoning += f"\n• Market Sentiment: {analysis.market_sentiment_score:.1f}/100"
        
        # Add key positive points
        positives = []
        if analysis.roe > 20:
            positives.append(f"High ROE ({analysis.roe:.1f}%)")
        if analysis.roce > 25:
            positives.append(f"Excellent ROCE ({analysis.roce:.1f}%)")
        if analysis.debt_to_equity < 0.5:
            positives.append(f"Low debt (D/E: {analysis.debt_to_equity:.2f})")
        if analysis.revenue_growth_3y > 25:
            positives.append(f"Strong revenue growth ({analysis.revenue_growth_3y:.1f}%)")
        if analysis.grey_market_premium > 20:
            positives.append(f"High GMP ({analysis.grey_market_premium:.1f}%)")
        if analysis.retail_subscription > 20:
            positives.append(f"Strong retail demand ({analysis.retail_subscription:.1f}x)")
        
        if positives:
            reasoning += f"\n\nKey Strengths: {', '.join(positives)}"
        
        # Add red flags if any
        if analysis.red_flags:
            reasoning += f"\n\nRed Flags Identified:"
            for flag in analysis.red_flags[:5]:  # Show top 5
                reasoning += f"\n• {flag}"
        
        return recommendation, reasoning, positives
    
    def generate_detailed_report(self, analysis: IPOAnalysis) -> str:
        """Generate comprehensive analysis report"""
        recommendation, reasoning, positives = self.get_recommendation(analysis)
        
        report = f"""
{'=' * 80}
IPO ANALYSIS REPORT: {analysis.company_name.upper()}
{'=' * 80}

BASIC DETAILS:
{'-' * 40}
• Company Name: {analysis.company_name}
• IPO Symbol: {analysis.ipo_symbol}
• Issue Dates: {analysis.issue_date.strftime('%d-%b-%Y') if analysis.issue_date else 'N/A'} to {analysis.listing_date.strftime('%d-%b-%Y') if analysis.listing_date else 'N/A'}
• Price Band: ₹{analysis.price_band[0]:.2f} - ₹{analysis.price_band[1]:.2f}
• Lot Size: {analysis.lot_size} shares (₹{analysis.lot_size * (analysis.price_band[0] + analysis.price_band[1]) / 2:.0f} approx)
• Issue Size: ₹{analysis.total_issue_size:,.0f} Cr

PERFORMANCE SCORES (0-100):
{'-' * 40}
• Overall Score: {analysis.overall_score:.1f} ██████████ ({analysis.overall_score:.0f}%)
• Fundamental Score: {analysis.fundamental_score:.1f}
• Valuation Score: {analysis.valuation_score:.1f}
• Growth Score: {analysis.growth_score:.1f}
• Market Sentiment Score: {analysis.market_sentiment_score:.1f}

FINANCIAL METRICS:
{'-' * 40}
• P/E Ratio (Post-IPO): {analysis.pe_ratio_post_ipo:.1f}
• Industry P/E: {analysis.industry_pe:.1f}
• Return on Equity (ROE): {analysis.roe:.1f}%
• Return on Capital Employed (ROCE): {analysis.roce:.1f}%
• Debt to Equity Ratio: {analysis.debt_to_equity:.2f}
• 3-Year Revenue Growth: {analysis.revenue_growth_3y:+.1f}%
• 3-Year Profit Growth: {analysis.profit_growth_3y:+.1f}%
• EPS: ₹{analysis.eps:.2f}
• Book Value: ₹{analysis.book_value:.2f}

SUBSCRIPTION DETAILS (Times):
{'-' * 40}
• QIB: {analysis.qib_subscription:.1f}x
• HNI: {analysis.hni_subscription:.1f}x
• Retail: {analysis.retail_subscription:.1f}x
• Total: {analysis.total_subscription:.1f}x
• Employee: {analysis.employee_subscription:.1f}x

MARKET INDICATORS:
{'-' * 40}
• Grey Market Premium: {analysis.grey_market_premium:+.1f}%
• Estimated Listing Price: ₹{analysis.price_band[1] * (1 + analysis.grey_market_premium/100):.2f}
• News Sentiment: {'Positive' if analysis.news_sentiment > 0.1 else 'Negative' if analysis.news_sentiment < -0.1 else 'Neutral'}
• Current Price: {'₹' + str(analysis.current_price) if analysis.current_price else 'N/A'}
• Listing Gains: {analysis.listing_gains:+.1f}% if analysis.listing_gains else 'N/A'}

RED FLAGS ({len(analysis.red_flags)} identified):
{'-' * 40}
"""
        
        for flag in analysis.red_flags:
            report += f"• {flag}\n"
        
        if not analysis.red_flags:
            report += "• No significant red flags identified\n"
        
        report += f"""
INVESTMENT RECOMMENDATION:
{'-' * 40}
{recommendation.value}: {reasoning}

RISK ASSESSMENT:
{'-' * 40}
"""
        
        # Risk level based on overall score
        if analysis.overall_score >= 80:
            risk_level = "LOW"
        elif analysis.overall_score >= 70:
            risk_level = "MODERATE-LOW"
        elif analysis.overall_score >= 60:
            risk_level = "MODERATE"
        elif analysis.overall_score >= 50:
            risk_level = "MODERATE-HIGH"
        else:
            risk_level = "HIGH"
        
        report += f"• Risk Level: {risk_level}\n"
        report += f"• Suitable for: {'Conservative' if analysis.overall_score >= 75 else 'Moderate' if analysis.overall_score >= 60 else 'Aggressive'} investors\n"
        
        report += f"""
{'=' * 80}
Report Generated: {datetime.now().strftime('%d-%b-%Y %H:%M:%S')}
Disclaimer: This analysis is for informational purposes only. Consult a financial advisor before investing.
{'=' * 80}
"""
        
        return report
    
    def generate_visual_report(self, analysis: IPOAnalysis, save_path: str = None):
        """Generate visual charts and graphs"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Performance Scores', 'Financial Metrics', 
                           'Subscription Details', 'Growth Indicators'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}],
                   [{'type': 'bar'}, {'type': 'bar'}]]
        )
        
        # Performance Scores
        scores = ['Fundamental', 'Valuation', 'Growth', 'Market Sentiment']
        values = [analysis.fundamental_score, analysis.valuation_score, 
                  analysis.growth_score, analysis.market_sentiment_score]
        
        fig.add_trace(
            go.Bar(x=scores, y=values, name='Scores', 
                   marker_color=['green' if v > 70 else 'orange' if v > 50 else 'red' for v in values]),
            row=1, col=1
        )
        
        # Financial Metrics
        metrics = ['P/E Ratio', 'ROE (%)', 'ROCE (%)', 'Debt/Equity']
        metric_values = [analysis.pe_ratio_post_ipo, analysis.roe, 
                        analysis.roce, analysis.debt_to_equity]
        
        fig.add_trace(
            go.Bar(x=metrics, y=metric_values, name='Metrics'),
            row=1, col=2
        )
        
        # Subscription Details
        subscription_types = ['QIB', 'HNI', 'Retail', 'Total']
        subscription_values = [analysis.qib_subscription, analysis.hni_subscription,
                              analysis.retail_subscription, analysis.total_subscription]
        
        fig.add_trace(
            go.Bar(x=subscription_types, y=subscription_values, name='Subscription',
                   marker_color=['blue', 'purple', 'green', 'red']),
            row=2, col=1
        )
        
        # Growth Indicators
        growth_metrics = ['Revenue Growth', 'Profit Growth']
        growth_values = [analysis.revenue_growth_3y, analysis.profit_growth_3y]
        
        fig.add_trace(
            go.Bar(x=growth_metrics, y=growth_values, name='Growth',
                   marker_color=['lightblue' if v > 0 else 'pink' for v in growth_values]),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text=f'IPO Analysis: {analysis.company_name}',
            showlegend=False,
            height=800
        )
        
        if save_path:
            fig.write_image(f"{save_path}/{analysis.company_name.replace(' ', '_')}_analysis.png")
        
        return fig
    
    def compare_with_peers(self, analysis: IPOAnalysis):
        """Compare IPO with industry peers"""
        if 'competitors' not in analysis.raw_data:
            return None
        
        peer_data = analysis.raw_data['competitors'].get('peers', [])
        
        if not peer_data:
            return None
        
        # Create comparison DataFrame
        comparison_data = []
        
        # Add IPO data
        comparison_data.append({
            'Company': analysis.company_name,
            'P/E': analysis.pe_ratio_post_ipo,
            'ROE (%)': analysis.roe,
            'Debt/Equity': analysis.debt_to_equity,
            'Market Cap (Cr)': analysis.total_issue_size * 10  # Rough estimate
        })
        
        # Add peer data
        for peer in peer_data[:5]:  # Top 5 peers
            comparison_data.append({
                'Company': peer.get('company', ''),
                'P/E': peer.get('pe_ratio', 0),
                'ROE (%)': peer.get('roe', 0),
                'Debt/Equity': peer.get('debt_to_equity', 0),
                'Market Cap (Cr)': peer.get('market_cap', 0) / 10000000  # Convert to Cr
            })
        
        df = pd.DataFrame(comparison_data)
        return df
    
    def _save_to_database(self, analysis: IPOAnalysis):
        """Save analysis to database"""
        try:
            record = IPORecord(
                company_name=analysis.company_name,
                symbol=analysis.ipo_symbol,
                issue_date=analysis.issue_date,
                listing_date=analysis.listing_date,
                price_band_low=analysis.price_band[0],
                price_band_high=analysis.price_band[1],
                lot_size=analysis.lot_size,
                issue_size=analysis.total_issue_size,
                listing_price=analysis.listing_price,
                current_price=analysis.current_price,
                listing_gains=analysis.listing_gains,
                overall_score=analysis.overall_score,
                recommendation=self.get_recommendation(analysis)[0].value,
                raw_data=json.dumps(analysis.raw_data, default=str) if analysis.raw_data else None
            )
            
            self.session.add(record)
            self.session.commit()
            logger.info(f"Saved analysis for {analysis.company_name} to database")
            
        except Exception as e:
            logger.error(f"Error saving to database: {e}")
            self.session.rollback()
    
    def get_historical_performance(self, days_back: int = 365):
        """Get historical IPO performance data"""
        query = f"""
        SELECT * FROM ipo_records 
        WHERE issue_date >= date('now', '-{days_back} days')
        ORDER BY issue_date DESC
        """
        
        df = pd.read_sql(query, self.engine)
        return df
    
    def analyze_multiple_ipos(self, company_names: List[str]) -> List[IPOAnalysis]:
        """Analyze multiple IPOs concurrently"""
        analyses = []
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(self.analyze_ipo, name): name for name in company_names}
            
            for future in as_completed(futures):
                company = futures[future]
                try:
                    analysis = future.result(timeout=30)
                    analyses.append(analysis)
                    logger.info(f"Completed analysis for {company}")
                except Exception as e:
                    logger.error(f"Error analyzing {company}: {e}")
        
        # Sort by overall score
        analyses.sort(key=lambda x: x.overall_score, reverse=True)
        return analyses

class IPOPortfolioManager:
    """Manage IPO investment portfolio"""
    
    def __init__(self, analyzer: IPOAnalyzer):
        self.analyzer = analyzer
        self.portfolio = {}
    
    def add_to_portfolio(self, analysis: IPOAnalysis, allocation: float):
        """Add IPO to portfolio with allocation percentage"""
        self.portfolio[analysis.company_name] = {
            'analysis': analysis,
            'allocation': allocation,
            'entry_price': (analysis.price_band[0] + analysis.price_band[1]) / 2,
            'added_date': datetime.now()
        }
    
    def get_portfolio_summary(self):
        """Get portfolio summary"""
        if not self.portfolio:
            return "Portfolio is empty"
        
        total_allocation = sum(item['allocation'] for item in self.portfolio.values())
        avg_score = np.mean([item['analysis'].overall_score for item in self.portfolio.values()])
        
        summary = f"""
Portfolio Summary:
• Total IPOs: {len(self.portfolio)}
• Total Allocation: {total_allocation:.1f}%
• Average Score: {avg_score:.1f}/100

Holdings:
"""
        for company, data in self.portfolio.items():
            analysis = data['analysis']
            summary += f"\n{company}:"
            summary += f"\n  • Allocation: {data['allocation']:.1f}%"
            summary += f"\n  • Score: {analysis.overall_score:.1f}/100"
            summary += f"\n  • Recommendation: {self.analyzer.get_recommendation(analysis)[0].value}"
            summary += f"\n  • Entry Price: ₹{data['entry_price']:.2f}"
        
        return summary

# CLI Interface
def main():
    """Main CLI interface"""
    print("\n" + "="*60)
    print("        COMPLETE IPO ANALYSIS SYSTEM")
    print("="*60)
    
    analyzer = IPOAnalyzer()
    
    while True:
        print("\nOptions:")
        print("1. Analyze Single IPO")
        print("2. Compare Multiple IPOs")
        print("3. View Historical Performance")
        print("4. Generate Visual Report")
        print("5. Portfolio Management")
        print("6. Exit")
        
        choice = input("\nEnter choice (1-6): ").strip()
        
        if choice == '1':
            company_name = input("Enter company name: ").strip()
            if company_name:
                print(f"\nAnalyzing {company_name}...")
                analysis = analyzer.analyze_ipo(company_name)
                report = analyzer.generate_detailed_report(analysis)
                print(report)
                
                # Save report to file
                with open(f"{company_name.replace(' ', '_')}_analysis.txt", "w") as f:
                    f.write(report)
                print(f"Report saved to {company_name.replace(' ', '_')}_analysis.txt")
        
        elif choice == '2':
            companies = input("Enter company names (comma-separated): ").strip()
            company_list = [c.strip() for c in companies.split(',')]
            
            if company_list:
                print(f"\nAnalyzing {len(company_list)} IPOs...")
                analyses = analyzer.analyze_multiple_ipos(company_list)
                
                print("\n" + "="*80)
                print("COMPARISON RESULTS (Sorted by Overall Score)")
                print("="*80)
                print(f"{'Company':<30} {'Score':<10} {'P/E':<10} {'ROE%':<10} {'Debt/Eq':<10} {'GMP%':<10} {'Recommendation':<15}")
                print("-"*80)
                
                for analysis in analyses:
                    rec = analyzer.get_recommendation(analysis)[0]
                    print(f"{analysis.company_name[:28]:<30} {analysis.overall_score:<10.1f} "
                          f"{analysis.pe_ratio_post_ipo:<10.1f} {analysis.roe:<10.1f} "
                          f"{analysis.debt_to_equity:<10.2f} {analysis.grey_market_premium:<10.1f} "
                          f"{rec.value:<15}")
        
        elif choice == '3':
            days = input("Enter days to look back (default 365): ").strip()
            days = int(days) if days.isdigit() else 365
            
            df = analyzer.get_historical_performance(days)
            
            if not df.empty:
                print(f"\nHistorical IPO Performance (Last {days} days):")
                print(f"Total IPOs analyzed: {len(df)}")
                print(f"Average Score: {df['overall_score'].mean():.1f}")
                print(f"Best Performing: {df.loc[df['listing_gains'].idxmax()]['company_name'] if 'listing_gains' in df.columns and df['listing_gains'].notna().any() else 'N/A'}")
                print(f"\nRecent Analyses:")
                print(df[['company_name', 'issue_date', 'overall_score', 'recommendation']].head(10).to_string())
            else:
                print("No historical data found")
        
        elif choice == '4':
            company_name = input("Enter company name for visual report: ").strip()
            if company_name:
                analysis = analyzer.analyze_ipo(company_name)
                fig = analyzer.generate_visual_report(analysis, save_path=".")
                print(f"Visual report generated for {company_name}")
                fig.show()
        
        elif choice == '5':
            portfolio_manager = IPOPortfolioManager(analyzer)
            print("\nPortfolio Management")
            print("1. View Portfolio")
            print("2. Add to Portfolio")
            print("3. Back to Main")
            
            sub_choice = input("Enter choice: ").strip()
            
            if sub_choice == '1':
                print(portfolio_manager.get_portfolio_summary())
            elif sub_choice == '2':
                company_name = input("Enter company name: ").strip()
                allocation = float(input("Enter allocation percentage: ").strip())
                
                analysis = analyzer.analyze_ipo(company_name)
                portfolio_manager.add_to_portfolio(analysis, allocation)
                print(f"Added {company_name} to portfolio with {allocation}% allocation")
        
        elif choice == '6':
            print("\nThank you for using IPO Analysis System!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    # Example usage
    main()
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
