#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
===========================================================================================
🔥 KOTAK NEO ADAPTER – INSTITUTIONAL GRADE IV ENGINE (FINAL V2.2)
===========================================================================================
✅ FIX 1: Cache key includes expiry (strike_type_expiry)
✅ FIX 2: Smart smoothing (>8% IV jumps, accepts full change)
✅ FIX 3: Invalid IV returns None (not fake 15)
✅ FIX 4: Skip far OTM strikes (>5% away from spot)
✅ FIX 5: IV capped at 60% (realistic Indian market range)
✅ FIX 6: Flat chain skips options with None IV (no downstream crash)
✅ FIX 7: Straddle IV uses mibian IVs (consistent source)
✅ FIX 8: IV cache fully clears when >500 entries (no memory leak)
✅ FIX 9: Rate limit fix - DEFAULT_ATM_LANE=6, DEFAULT_ROTATING=6
✅ FIX 10: Deep ITM IV fallback to approximation
✅ FIX 11: Flow Delta calculation for momentum signal
✅ V2.0 FIX: Rate limit optimized with smart caching
✅ V2.1 FIX: Imbalance fallback using volume delta
✅ V2.2 FIX: OI-Based imbalance calculation (institutional method)
===========================================================================================
"""

import requests
import pandas as pd
import sys
from datetime import datetime, timedelta
import time
import logging
from threading import Lock
from typing import Optional, Dict, List, Any
import os
import json
from collections import deque
import numpy as np
import math

# ============================================================================
# 🔥 MIBIAN IMPORT CHECK
# ============================================================================
print("\n" + "="*70)
print("🔧 CHECKING DEPENDENCIES...")
print("="*70)

try:
    import mibian
    MIBIAN_AVAILABLE = True
    print("✅ mibian available - using Black-Scholes IV calculation")
except ImportError:
    MIBIAN_AVAILABLE = False
    print("⚠️ mibian not available - using approximation IV calculation")
    print("   Install: pip install mibian")

# ==============================
# 🔐 YOUR CREDENTIALS
# ==============================
CONSUMER_KEY = "ae84bc33-0bbb-4a7c-99bf-dbb9524e629d"
MOBILE = "+919891982336"
UCC = "Y98LA"
MPIN = "233698"

# ==============================
# ⚙️ OPTIMIZED CONSTANTS
# ==============================
NSE_FO_EXPIRY_OFFSET = 315511200
MAX_REQUESTS_PER_MINUTE = 12
REQUEST_DELAY = 0.8
SPOT_CACHE_TTL = 10
CHAIN_CACHE_TTL = 30
CACHE_TTL = CHAIN_CACHE_TTL
HISTORY_LENGTH = 100
MIN_VOLUME = 0
STRIKE_RANGE_LIMIT = 1500
HISTORY_SERIES_LENGTH = 100

# 🔥 ENHANCED WINDOW SETTINGS - FIX 9: CHAIN SIZE BADHAO
ADAPTIVE_WINDOW = True
DEFAULT_ATM_LANE = 6    # 🔥 FIX 9: 6 ATM strikes (was 3)
DEFAULT_ROTATING = 6    # 🔥 FIX 9: 6 rotating strikes (was 3)
ROTATION_SPEED = 2      # 🔥 FIX 9: Faster rotation
# Total API calls per scan = (6+6) × 2 = 24 (manageable with rate limit)

# 🔥 AI READY STRICT CONDITIONS
MIN_STRIKES_FOR_AI = 8   # 🔥 Minimum strikes for AI Ready
MIN_PCR_VALUE = 0.3
MIN_STRADDLE = 50

# 🔥 DEBUG FLAG
DEBUG = True

# 🔥 FINNIFTY (disabled by default)
ENABLE_FINNIFTY = False

MCX_OPTIONS_ENABLED = False
MCX_SYMBOLS = {'GOLD': 'GOLD', 'CRUDEOIL': 'CRUDEOIL'}

NSE_INDICES = {
    'NIFTY': 'Nifty 50',
    'BANKNIFTY': 'Nifty Bank',
    'FINNIFTY': 'Nifty Fin Service',
}

BASE_SYMBOLS = ['NIFTY', 'BANKNIFTY']
if ENABLE_FINNIFTY:
    ACTIVE_SYMBOLS = BASE_SYMBOLS + ['FINNIFTY']
else:
    ACTIVE_SYMBOLS = BASE_SYMBOLS

STRIKE_STEP = {
    "NIFTY": 50,
    "BANKNIFTY": 100,
    "FINNIFTY": 50,
}

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("KotakNeo")


class HealthMonitor:
    """Track system health"""
    def __init__(self):
        self.api_calls = 0
        self.rate_limit_hits = 0
        self.latencies = deque(maxlen=100)
        self.start_time = time.time()
    
    def log_call(self, latency):
        self.api_calls += 1
        self.latencies.append(latency)
    
    def log_rate_limit(self):
        self.rate_limit_hits += 1
    
    def get_status(self):
        avg_latency = sum(self.latencies) / len(self.latencies) if self.latencies else 0
        uptime = time.time() - self.start_time
        return {
            'api_calls': self.api_calls,
            'rate_limit_hits': self.rate_limit_hits,
            'avg_latency_ms': round(avg_latency * 1000, 1),
            'uptime_seconds': round(uptime, 0),
            'status': 'HEALTHY' if self.rate_limit_hits == 0 else 'WARNING'
        }


class SmartCache:
    """Smart cache that invalidates on significant spot movement"""
    def __init__(self, ttl=CACHE_TTL, spot_threshold=50):
        self.cache = {}
        self.cache_time = {}
        self.last_spot = {}
        self.ttl = ttl
        self.spot_threshold = spot_threshold
    
    def get(self, symbol, current_spot):
        if symbol in self.cache:
            age = time.time() - self.cache_time.get(symbol, 0)
            spot_change = abs(current_spot - self.last_spot.get(symbol, current_spot))
            if age < self.ttl and spot_change < self.spot_threshold:
                print(f"      📦 Cache HIT for {symbol} (age: {age:.1f}s, spot change: {spot_change:.1f})")
                return self.cache[symbol]
            else:
                print(f"      ⏰ Cache MISS for {symbol} (age: {age:.1f}s, spot change: {spot_change:.1f})")
        return None
    
    def set(self, symbol, data, spot):
        self.cache[symbol] = data
        self.cache_time[symbol] = time.time()
        self.last_spot[symbol] = spot
        print(f"      💾 Cache SET for {symbol} @ ₹{spot:.2f}")


class KotakNeoTerminal:
    def __init__(self):
        print("\n" + "="*80)
        print("🔥 INITIALIZING KOTAK NEO TERMINAL (INSTITUTIONAL IV - FINAL V2.2)")
        print("="*80)
        
        self.consumer_key = CONSUMER_KEY
        self.base_url = None
        self.logged_in = False
        self.session_token = None
        self.sid = None
        self.lock = Lock()
        self.request_timestamps = []
        self.rate_limit_lock = Lock()
        self.spot_cache = {}
        
        # Sliding window
        self.strike_pointer = {}
        self.full_chain = {}
        self.chain_completion = {}
        self.prev_snapshots = {}
        
        # History
        self.history = {}
        self.series_history = {}
        self.prev_spot = {}
        
        # 🔥 OHLC history
        self.ohlc_history = {}
        
        # Master data
        self.master_dfs = {}
        self.expiry_cache = {}
        self.expiry_locked = {}
        
        # Token maps
        self.nse_futures = {}
        self.nse_options = {}
        self.mcx_futures = {}
        
        # Smart cache
        self.smart_cache = SmartCache(ttl=CHAIN_CACHE_TTL, spot_threshold=50)
        
        # Health monitor
        self.health = HealthMonitor()
        
        # Rate limit tracking
        self.first_request_time = None
        
        # 🔥 IV Smoothing Cache (key includes expiry)
        self._iv_cache = {}
        
        # 🔥 Full Chain Cache
        self._full_chain_cache = {}
        self._cache_timestamps = {}
        
        # 🔥 FIX 11: Flow Delta tracking
        self.prev_flow = {}
        self.prev_volume = {}
        
        # 🔥 V2.1: Volume history for imbalance fallback
        self._volume_history = {}  # cache_key -> prev_volume
        
        # 🔥 V2.2: OI history for OI-based imbalance
        self._prev_oi = {}  # cache_key -> previous OI
        
        # 🔥 V2.0: Quote cache for rate limit optimization
        self._quote_cache = {}
        self._quote_cache_ttl = 60  # 1 minute quote cache
        
        self._mobile = MOBILE
        self._ucc = UCC
        self._mpin = MPIN
        
        self.running = True
        
        os.makedirs("data/instruments", exist_ok=True)
        
        for symbol in ACTIVE_SYMBOLS:
            self.strike_pointer[symbol] = 0
            self.full_chain[symbol] = {}
            self.chain_completion[symbol] = 0
            self.expiry_locked[symbol] = None
            self.history[symbol] = deque(maxlen=HISTORY_LENGTH)
            self.prev_snapshots[symbol] = {}
            self.ohlc_history[symbol] = deque(maxlen=HISTORY_SERIES_LENGTH)
            self.series_history[symbol] = {
                'spot': deque(maxlen=HISTORY_SERIES_LENGTH),
                'momentum': deque(maxlen=HISTORY_SERIES_LENGTH),
                'pcr': deque(maxlen=HISTORY_SERIES_LENGTH),
                'straddle': deque(maxlen=HISTORY_SERIES_LENGTH),
                'flow': deque(maxlen=HISTORY_SERIES_LENGTH),
                'iv': deque(maxlen=HISTORY_SERIES_LENGTH),
                'imbalance': deque(maxlen=HISTORY_SERIES_LENGTH),
                'chain_completion': deque(maxlen=HISTORY_SERIES_LENGTH),
                'open': deque(maxlen=HISTORY_SERIES_LENGTH),
                'high': deque(maxlen=HISTORY_SERIES_LENGTH),
                'low': deque(maxlen=HISTORY_SERIES_LENGTH),
                'close': deque(maxlen=HISTORY_SERIES_LENGTH),
                'change': deque(maxlen=HISTORY_SERIES_LENGTH),
                'per_change': deque(maxlen=HISTORY_SERIES_LENGTH),
            }
        
        print(f"✅ Active symbols: {ACTIVE_SYMBOLS}")
        print(f"✅ Window: {DEFAULT_ATM_LANE} ATM + {DEFAULT_ROTATING} rotating = {DEFAULT_ATM_LANE + DEFAULT_ROTATING} strikes")
        print(f"✅ API calls per scan: {(DEFAULT_ATM_LANE + DEFAULT_ROTATING) * 2} (limit: {MAX_REQUESTS_PER_MINUTE}/min)")
        print(f"✅ 🔥 IV CALCULATION: {'MIBIAN' if MIBIAN_AVAILABLE else 'APPROXIMATION'}")
        print(f"✅ 🔥 FIX 9: Chain size increased (6+6=12 strikes)")
        print(f"✅ 🔥 FIX 11: Flow Delta tracking ENABLED")
        print(f"✅ 🔥 V2.0: Quote cache ENABLED (rate limit optimized)")
        print(f"✅ 🔥 V2.1: Imbalance fallback using volume delta")
        print(f"✅ 🔥 V2.2: OI-Based imbalance calculation (institutional method)")
        print("="*80 + "\n")

    # -----------------------------------------------------------------
    # 🔥🔥🔥 INSTITUTIONAL IV CALCULATION (ALL FIXES)
    # -----------------------------------------------------------------
    def _calculate_iv_from_option(self, option_price: float, spot: float, strike: float, 
                                    days_to_expiry: int, option_type: str, expiry: str = None) -> Optional[float]:
        """
        🔥 INSTITUTIONAL GRADE IV CALCULATION
        Returns: IV or None (if invalid)
        """
        print(f"\n         📊 IV CALCULATION for {strike}{option_type}:")
        print(f"            Option Price: ₹{option_price:.2f}")
        print(f"            Spot: ₹{spot:.2f}")
        print(f"            DTE: {days_to_expiry} days")
        
        # 🔥 FIX 3: Return None for invalid inputs
        if option_price <= 0 or spot <= 0 or strike <= 0 or days_to_expiry <= 0:
            print(f"            ⚠️ Invalid inputs - returning None")
            return None
        
        # 🔥 FIX 4: Skip far OTM strikes (>5% away)
        distance_pct = abs(strike - spot) / spot
        if distance_pct > 0.05:
            print(f"            ⚠️ Far OTM ({distance_pct*100:.1f}% away) - skipping IV")
            return None
        
        try:
            # Try mibian first
            if MIBIAN_AVAILABLE:
                try:
                    print(f"            🔬 Using MIBIAN Black-Scholes...")
                    r = 0.065  # 6.5% risk-free rate
                    
                    if option_type == "CE":
                        model = mibian.BS([spot, strike, r, days_to_expiry], callPrice=option_price)
                    else:
                        model = mibian.BS([spot, strike, r, days_to_expiry], putPrice=option_price)
                    
                    raw_iv = model.impliedVolatility
                    
                    # 🔥 FIX 10: Deep ITM detection (mibian returns 0% for deep ITM)
                    if raw_iv < 1.0:
                        is_deep_itm = False
                        if option_type == "CE" and strike < spot * 0.95:
                            is_deep_itm = True
                            print(f"            ⚠️ Deep ITM Call detected - mibian returned 0%")
                        elif option_type == "PE" and strike > spot * 1.05:
                            is_deep_itm = True
                            print(f"            ⚠️ Deep ITM Put detected - mibian returned 0%")
                        
                        if is_deep_itm:
                            raw_iv = self._calculate_iv_approximation(option_price, spot, strike, days_to_expiry, option_type)
                            if raw_iv:
                                print(f"            📊 ITM Approximation IV: {raw_iv:.1f}%")
                    
                    if raw_iv is None:
                        print(f"            ⚠️ mibian returned None, using approximation")
                        raw_iv = self._calculate_iv_approximation(option_price, spot, strike, days_to_expiry, option_type)
                        if raw_iv:
                            print(f"            📊 Approximation IV: {raw_iv:.1f}%")
                    else:
                        print(f"            ✅ mibian IV: {raw_iv:.1f}%")
                    
                except Exception as e:
                    print(f"            ⚠️ mibian failed: {e}, using approximation")
                    raw_iv = self._calculate_iv_approximation(option_price, spot, strike, days_to_expiry, option_type)
                    if raw_iv is None:
                        return None
                    print(f"            📊 Approximation IV: {raw_iv:.1f}%")
            else:
                print(f"            ⚠️ mibian not installed - using approximation")
                raw_iv = self._calculate_iv_approximation(option_price, spot, strike, days_to_expiry, option_type)
                if raw_iv is None:
                    return None
                print(f"            📊 Approximation IV: {raw_iv:.1f}%")
            
            if raw_iv is None:
                return None
            
            # 🔥 FIX 5: Cap at 60% (realistic Indian market)
            raw_iv = max(5.0, min(60.0, raw_iv))
            
            # 🔥 FIX 1: Cache key includes expiry
            if expiry is None:
                expiry = "unknown"
            cache_key = f"{strike}_{option_type}_{expiry}"
            
            # 🔥 FIX 2: Smart smoothing (detects big moves)
            if cache_key in self._iv_cache:
                old_iv = self._iv_cache[cache_key]
                iv_change = abs(raw_iv - old_iv)
                
                if iv_change > 8.0:
                    smoothed_iv = raw_iv
                    print(f"            ⚡ BIG IV MOVE: {old_iv:.1f}% → {raw_iv:.1f}% (change: {iv_change:.1f}%)")
                    print(f"            🔥 Accepting full change (no smoothing)")
                else:
                    smoothed_iv = old_iv * 0.7 + raw_iv * 0.3
                    print(f"            🔄 IV Smoothed: {old_iv:.1f}% → {smoothed_iv:.1f}% (70/30 blend)")
            else:
                smoothed_iv = raw_iv
                print(f"            🆕 New IV cached: {smoothed_iv:.1f}%")
            
            # Update cache
            self._iv_cache[cache_key] = smoothed_iv
            
            # 🔥 FIX 8: Simple cache clear
            if len(self._iv_cache) > 500:
                self._iv_cache.clear()
                print(f"            🧹 IV cache FULLY cleared (was >500 entries)")
            
            print(f"            🎯 FINAL IV: {smoothed_iv:.1f}%")
            
            return round(smoothed_iv, 1)
            
        except Exception as e:
            print(f"            ❌ IV calculation error: {e}")
            return None
    
    def _calculate_iv_approximation(self, option_price: float, spot: float, strike: float,
                                     days_to_expiry: int, option_type: str) -> Optional[float]:
        """Fallback approximation when mibian fails"""
        try:
            t = days_to_expiry / 365.0
            
            if option_type == "CE":
                intrinsic = max(0, spot - strike)
            else:
                intrinsic = max(0, strike - spot)
            
            if option_price <= intrinsic:
                return None
            
            extrinsic = option_price - intrinsic
            if extrinsic <= 0:
                return None
            
            iv = (extrinsic / spot) / (t ** 0.5) * 100 if t > 0 else None
            
            if iv is None:
                return None
            
            return max(5.0, min(60.0, iv))
            
        except Exception:
            return None

    # -----------------------------------------------------------------
    # 1. 🔐 LOGIN
    # -----------------------------------------------------------------
    def login(self, totp: str):
        print("\n" + "="*60)
        print("🔐 LOGIN PROCESS STARTED")
        print("="*60)
        
        try:
            login_headers = {
                "Authorization": self.consumer_key,
                "neo-fin-key": "neotradeapi",
                "Content-Type": "application/json"
            }
            login_body = {
                "mobileNumber": self._mobile,
                "ucc": self._ucc,
                "totp": totp
            }
            
            print("📡 Step 1: tradeApiLogin...")
            r1 = requests.post(
                "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin",
                headers=login_headers, json=login_body, timeout=15
            )
            if r1.status_code != 200:
                raise Exception(f"Login failed: {r1.text}")
            
            view_token = r1.json()["data"]["token"]
            view_sid = r1.json()["data"]["sid"]
            print(f"   ✅ Got view token")

            validate_headers = {
                "Authorization": self.consumer_key,
                "neo-fin-key": "neotradeapi",
                "sid": view_sid,
                "Auth": view_token,
                "Content-Type": "application/json"
            }
            validate_body = {"mpin": self._mpin}
            
            print("📡 Step 2: tradeApiValidate...")
            r2 = requests.post(
                "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate",
                headers=validate_headers, json=validate_body, timeout=15
            )
            if r2.status_code != 200:
                raise Exception(f"MPIN validation failed: {r2.text}")
            
            trade_data = r2.json()["data"]
            self.base_url = trade_data["baseUrl"]
            self.session_token = trade_data["token"]
            self.sid = trade_data["sid"]
            self.logged_in = True
            
            print(f"\n✅ LOGIN SUCCESSFUL!")
            print(f"   Base URL: {self.base_url}")
            
            print("\n📥 Loading master data...")
            self.load_master_csv('nse_fo')
            self.load_master_csv('mcx_fo')
            print("✅ Master data loaded")
            
            self._lock_expiries()
            
            print("="*60 + "\n")
            
            return self
            
        except Exception as e:
            print(f"❌ Login failed: {e}")
            raise

    def _lock_expiries(self):
        print("\n🔒 Locking expiries...")
        for symbol in ACTIVE_SYMBOLS:
            if symbol in self.nse_options:
                options = self.nse_options[symbol]
                expiries = sorted(set([opt.get('expiry') for opt in options if opt.get('expiry')]))
                today = datetime.now().strftime("%Y-%m-%d")
                valid_expiries = [e for e in expiries if e > today]
                
                if valid_expiries:
                    self.expiry_locked[symbol] = valid_expiries[0]
                    print(f"   🔒 {symbol} expiry: {self.expiry_locked[symbol]}")
                elif expiries:
                    self.expiry_locked[symbol] = expiries[-1]
                    print(f"   🔒 {symbol} expiry (fallback): {self.expiry_locked[symbol]}")

    def _ensure_session(self):
        if not self.logged_in:
            raise Exception("Not logged in. Call login() first.")

    def _check_rate_limit(self):
        with self.rate_limit_lock:
            now = time.time()
            self.request_timestamps = [t for t in self.request_timestamps if now - t < 60]
            self.request_timestamps.append(now)
            
            if len(self.request_timestamps) > MAX_REQUESTS_PER_MINUTE:
                print(f"   ⚠️ Rate limit approaching: {len(self.request_timestamps)}/{MAX_REQUESTS_PER_MINUTE} requests")

    def _make_request(self, method: str, url: str, headers: dict = None, timeout: int = 15):
        with self.lock:
            self._check_rate_limit()
            
            if self.first_request_time is None:
                self.first_request_time = time.time()
                print(f"   📍 First API call at {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
            
            start = time.time()
            time.sleep(REQUEST_DELAY)
            
            try:
                if method.upper() == 'GET':
                    resp = requests.get(url, headers=headers, timeout=timeout)
                else:
                    resp = requests.post(url, headers=headers, timeout=timeout)
                resp.raise_for_status()
                
                latency = time.time() - start
                self.health.log_call(latency)
                
                if DEBUG:
                    print(f"      ⏱️ API call latency: {latency*1000:.0f}ms")
                
                return resp
            except Exception as e:
                logger.error(f"Request failed: {e}")
                raise

    # -----------------------------------------------------------------
    # 2. 📦 MASTER CSV
    # -----------------------------------------------------------------
    def get_master_links(self) -> List[str]:
        self._ensure_session()
        url = f"{self.base_url}/script-details/1.0/masterscrip/file-paths"
        headers = {"Authorization": self.consumer_key}
        resp = self._make_request('GET', url, headers=headers)
        return resp.json()["data"]["filesPaths"]

    def load_master_csv(self, segment: str):
        print(f"\n📥 Loading {segment} master data...")
        
        if segment in self.master_dfs:
            print(f"   ✅ {segment} already loaded")
            return self.master_dfs[segment]
        
        all_links = self.get_master_links()
        csv_url = None
        for link in all_links:
            if segment in link.lower():
                csv_url = link
                break
        
        if not csv_url:
            raise Exception(f"Master CSV not found: {segment}")
        
        print(f"   📡 Fetching from: {csv_url[:50]}...")
        df = pd.read_csv(csv_url)
        df.columns = df.columns.str.strip()
        
        if segment in ['nse_fo', 'cde_fo']:
            if 'lExpiryDate' in df.columns:
                df['expiry_date'] = pd.to_datetime(df['lExpiryDate'] + NSE_FO_EXPIRY_OFFSET, unit='s')
                df['expiry_str'] = df['expiry_date'].dt.strftime('%Y-%m-%d')
        elif segment in ['mcx_fo', 'bse_fo']:
            if 'lExpiryDate' in df.columns:
                df['expiry_date'] = pd.to_datetime(df['lExpiryDate'], unit='s')
                df['expiry_str'] = df['expiry_date'].dt.strftime('%Y-%m-%d')
        
        for col in df.columns:
            if 'strike' in col.lower():
                df['strike_price'] = pd.to_numeric(df[col], errors='coerce')
                break
        
        self.master_dfs[segment] = df
        print(f"   ✅ Loaded {segment}: {len(df)} instruments")
        self._build_token_maps(segment, df)
        return df

    def _build_token_maps(self, segment: str, df: pd.DataFrame):
        if segment == 'nse_fo':
            nse_futures = df[df['pInstType'] == 'FUTIDX']
            for _, row in nse_futures.iterrows():
                symbol = row.get('pSymbolName', '')
                if symbol in ACTIVE_SYMBOLS:
                    self.nse_futures[symbol] = row['pSymbol']
            
            nse_options = df[df['pInstType'] == 'OPTIDX']
            for _, row in nse_options.iterrows():
                symbol = row.get('pSymbolName', '')
                if symbol in ACTIVE_SYMBOLS:
                    if symbol not in self.nse_options:
                        self.nse_options[symbol] = []
                    strike_val = row.get('strike_price', 0)
                    if pd.notna(strike_val):
                        self.nse_options[symbol].append({
                            'token': str(row['pSymbol']),
                            'strike': float(strike_val) / 100,
                            'type': row.get('pOptionType', ''),
                            'expiry': row.get('expiry_str', ''),
                        })
            
            print(f"   📊 Built token maps for {len(self.nse_options)} symbols")

    # -----------------------------------------------------------------
    # 3. 📊 QUOTE - WITH CACHE (V2.0 OPTIMIZATION)
    # -----------------------------------------------------------------
    def _safe_float(self, value, default=0):
        if value is None or value == '':
            return default
        try:
            return float(value)
        except (ValueError, TypeError):
            return default

    def _safe_int(self, value, default=0):
        if value is None or value == '':
            return default
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return default

    def get_quote(self, exchange_segment: str, instrument: str) -> Optional[Dict]:
        self._ensure_session()
        
        # 🔥 V2.0: Check quote cache first
        cache_key = f"{exchange_segment}|{instrument}"
        if cache_key in self._quote_cache:
            cache_entry = self._quote_cache[cache_key]
            if time.time() - cache_entry["timestamp"] < self._quote_cache_ttl:
                if DEBUG:
                    print(f"      📦 Quote cache HIT for {instrument[:15]}...")
                return cache_entry["data"]
        
        url = f"{self.base_url}/script-details/1.0/quotes/neosymbol/{exchange_segment}|{instrument}/all"
        headers = {"Authorization": self.consumer_key}
        
        try:
            if DEBUG:
                print(f"      🔍 get_quote: {exchange_segment}|{instrument[:15]}...")
            
            resp = self._make_request('GET', url, headers=headers)
            data = resp.json()
            if not data:
                if DEBUG:
                    print(f"         ⚠️ Empty response")
                return None
            
            quote = data[0]
            
            ltp = self._safe_float(quote.get('ltp'), 0)
            bid = self._safe_float(quote.get('best_bid_price'), 0)
            ask = self._safe_float(quote.get('best_ask_price'), 0)
            bid_qty = self._safe_int(quote.get('best_bid_qty'), 0)
            ask_qty = self._safe_int(quote.get('best_ask_qty'), 0)
            
            volume = (
                self._safe_int(quote.get('volume')) or
                self._safe_int(quote.get('tradedVolume')) or
                self._safe_int(quote.get('tradeVolume')) or
                self._safe_int(quote.get('totalVolume')) or
                self._safe_int(quote.get('vol')) or
                self._safe_int(quote.get('last_volume')) or
                self._safe_int(quote.get('last_traded_qty')) or
                self._safe_int(quote.get('ltq')) or
                0
            )
            
            oi = (
                self._safe_int(quote.get('open_interest')) or
                self._safe_int(quote.get('oi')) or
                self._safe_int(quote.get('total_oi')) or
                self._safe_int(quote.get('openInterest')) or
                self._safe_int(quote.get('oi_qty')) or
                self._safe_int(quote.get('oiQty')) or
                self._safe_int(quote.get('open_int')) or
                self._safe_int(quote.get('openint')) or
                0
            )
            
            change = self._safe_float(quote.get('change'), 0)
            per_change = self._safe_float(quote.get('per_change'), 0)
            
            open_price = None
            high = None
            low = None
            close = None
            
            if 'ohlc' in quote and isinstance(quote['ohlc'], dict):
                ohlc = quote['ohlc']
                open_price = self._safe_float(ohlc.get('open'), 0)
                high = self._safe_float(ohlc.get('high'), 0)
                low = self._safe_float(ohlc.get('low'), 0)
                close = self._safe_float(ohlc.get('close'), 0)
            
            result = {
                'ltp': ltp if ltp > 0 else None,
                'bid': bid if bid > 0 else None,
                'ask': ask if ask > 0 else None,
                'bid_qty': bid_qty,
                'ask_qty': ask_qty,
                'volume': volume,
                'oi': oi,
                'change': change,
                'per_change': per_change,
                'open': open_price,
                'high': high,
                'low': low,
                'close': close,
            }
            
            if result['bid'] is None and ltp > 0:
                result['bid'] = ltp * 0.98
            if result['ask'] is None and ltp > 0:
                result['ask'] = ltp * 1.02
            
            # 🔥 V2.0: Store in quote cache
            self._quote_cache[cache_key] = {
                "data": result,
                "timestamp": time.time()
            }
            
            if DEBUG and ltp > 0:
                print(f"         ✅ LTP: {ltp:.2f}, Bid: {result['bid']:.2f}, Ask: {result['ask']:.2f}, Vol: {volume}, OI: {oi}")
            
            return result
        except Exception as e:
            if DEBUG:
                print(f"         ❌ get_quote error: {e}")
            return None

    # -----------------------------------------------------------------
    # 4. 🎯 SPOT
    # -----------------------------------------------------------------
    def get_spot(self, symbol: str):
        now = time.time()
        if symbol in self.spot_cache:
            ts, quote = self.spot_cache[symbol]
            if now - ts < SPOT_CACHE_TTL:
                if DEBUG:
                    print(f"      📦 Spot cache HIT for {symbol}")
                return quote
        
        if symbol not in ACTIVE_SYMBOLS:
            return None
        
        if symbol in NSE_INDICES:
            if DEBUG:
                print(f"      🔍 Fetching spot for {symbol}")
            quote = self.get_quote('nse_cm', NSE_INDICES[symbol])
            if quote and quote.get('ltp') is not None and quote['ltp'] > 0:
                self.spot_cache[symbol] = (now, quote)
                if DEBUG:
                    print(f"      ✅ Spot {symbol}: {quote['ltp']:.2f}")
            return quote
        return None

    def get_spot_with_features(self, symbol: str) -> Dict:
        print(f"\n   📊 Getting spot with features for {symbol}...")
        quote = self.get_spot(symbol)
        if not quote or quote.get('ltp') is None:
            print(f"      ❌ No spot data")
            return None
        
        current_spot = quote['ltp']
        prev_spot = self.prev_spot.get(symbol)
        self.prev_spot[symbol] = current_spot
        momentum = current_spot - prev_spot if prev_spot is not None else 0.0
        
        ohlc_data = {
            'open': quote.get('open', current_spot),
            'high': quote.get('high', current_spot),
            'low': quote.get('low', current_spot),
            'close': current_spot,
            'change': quote.get('change', 0),
            'per_change': quote.get('per_change', 0),
        }
        self.ohlc_history[symbol].append(ohlc_data)
        
        print(f"      ✅ Spot: ₹{current_spot:.2f} | Change: {ohlc_data['change']:+.2f} ({ohlc_data['per_change']:+.2f}%) | Momentum: {momentum:+.2f}")
        
        return {
            'ltp': current_spot,
            'change': quote.get('change', 0),
            'per_change': quote.get('per_change', 0),
            'momentum': momentum,
            'open': quote.get('open', current_spot),
            'high': quote.get('high', current_spot),
            'low': quote.get('low', current_spot),
            'close': quote.get('close', current_spot),
        }

    def get_locked_expiry(self, symbol: str) -> Optional[str]:
        return self.expiry_locked.get(symbol)
    
    def get_days_to_expiry(self, expiry_date_str: str) -> int:
        try:
            expiry_date = datetime.strptime(expiry_date_str, "%Y-%m-%d")
            days = (expiry_date - datetime.now()).days
            return max(days, 1)
        except:
            return 30

    def get_token(self, segment: str, symbol: str, instrument_type: str, strike: float, option_type: str, expiry: str = None) -> Optional[str]:
        """Get token for option - used by MoneyBrain"""
        if symbol not in self.nse_options:
            return None
        
        options = self.nse_options[symbol]
        for opt in options:
            if opt['strike'] == strike and opt['type'] == option_type:
                if expiry is None or opt['expiry'] == expiry:
                    return opt['token']
        return None

    # -----------------------------------------------------------------
    # 5. 🔥 ENRICHMENT ENGINE (V2.2 FINAL - OI-BASED IMBALANCE)
    # -----------------------------------------------------------------
    def enrich_option_data(self, option: Dict, spot: float, days_to_expiry: int, 
                           strike: float, is_ce: bool, expiry: str = None) -> Dict:
        """Enrich option data with IV, imbalance, and other metrics"""
        enriched = option.copy()
        
        ltp = option.get('ltp', 0)
        option_type = "CE" if is_ce else "PE"
        
        print(f"         🔧 Enriching {strike}{option_type}: LTP=₹{ltp:.2f}")
        
        # =========================================================
        # 🔥 IV CALCULATION (unchanged)
        # =========================================================
        if ltp and ltp > 0 and spot > 0 and days_to_expiry > 0:
            iv = self._calculate_iv_from_option(ltp, spot, strike, days_to_expiry, option_type, expiry)
            enriched['iv'] = iv
            if iv is None:
                print(f"            ⚠️ IV calculation returned None")
        else:
            enriched['iv'] = None
            print(f"            ⚠️ Cannot calculate IV - missing data")
        
        # OI fallback
        oi = option.get('oi')
        if not oi or oi == 0:
            volume = option.get('volume', 0)
            oi = volume * 10 if volume else 0
            enriched['oi_synthetic'] = True
            print(f"            📊 Synthetic OI: {oi}")
        else:
            enriched['oi_synthetic'] = False
        enriched['oi'] = oi
        
        # =========================================================
        # 🔥 V2.2 FINAL: IMBALANCE CALCULATION (OI-BASED + PRINT)
        # =========================================================
        bid_qty = option.get('bid_qty', 0) or 0
        ask_qty = option.get('ask_qty', 0) or 0
        
        # Create cache key for tracking
        cache_key = f"{strike}_{option_type}"
        
        print(f"            🔍 IMBALANCE CALCULATION:")
        print(f"               Bid Qty: {bid_qty}, Ask Qty: {ask_qty}")
        
        if bid_qty > 0 or ask_qty > 0:
            # PRIMARY: Use actual bid/ask volumes if available
            total_qty = bid_qty + ask_qty
            if total_qty > 0:
                imbalance = (bid_qty - ask_qty) / total_qty
                print(f"               ✅ METHOD 1 (Bid/Ask): {imbalance:.3f}")
                print(f"                  Formula: ({bid_qty} - {ask_qty}) / {total_qty} = {imbalance:.3f}")
            else:
                imbalance = 0
                print(f"               ⚠️ METHOD 1: Total Qty = 0 → imbalance = 0")
        else:
            # 🔥 SECONDARY: OI-based imbalance (institutional method)
            current_oi = option.get('oi', 0) or 0
            prev_oi = self._prev_oi.get(cache_key, 0)
            current_volume = option.get('volume', 0) or 0
            prev_volume = self._volume_history.get(cache_key, 0)
            
            # Store for next time
            self._prev_oi[cache_key] = current_oi
            self._volume_history[cache_key] = current_volume
            
            # Calculate OI change percentage
            if prev_oi > 0:
                oi_change_pct = ((current_oi - prev_oi) / prev_oi) * 100
            else:
                oi_change_pct = 0
            
            # Calculate LTP change
            ltp_change = ltp - enriched.get('prev_ltp', ltp)
            enriched['prev_ltp'] = ltp
            
            # Volume change
            volume_delta = current_volume - prev_volume
            
            print(f"               📊 METHOD 2 (OI-Based):")
            print(f"                  Current OI: {current_oi:,}")
            print(f"                  Previous OI: {prev_oi:,}")
            print(f"                  OI Change: {oi_change_pct:+.1f}%")
            print(f"                  LTP Change: {ltp_change:+.2f}")
            print(f"                  Volume Delta: {volume_delta:+,}")
            
            # Determine imbalance based on OI + Price + Volume
            if oi_change_pct > 5 and ltp_change > 0:
                # OI up + Price up = Aggressive buying
                imbalance = 0.30
                print(f"               ✅ RULE 1: OI↑ ({oi_change_pct:+.1f}%) + Price↑ ({ltp_change:+.2f})")
                print(f"                  → AGGRESSIVE BUYING PRESSURE")
                print(f"                  → IMBALANCE = +0.30")
            elif oi_change_pct > 5 and ltp_change < 0:
                # OI up + Price down = Aggressive selling
                imbalance = -0.30
                print(f"               ✅ RULE 2: OI↑ ({oi_change_pct:+.1f}%) + Price↓ ({ltp_change:+.2f})")
                print(f"                  → AGGRESSIVE SELLING PRESSURE")
                print(f"                  → IMBALANCE = -0.30")
            elif oi_change_pct < -5 and ltp_change > 0:
                # OI down + Price up = Short covering
                imbalance = 0.15
                print(f"               ✅ RULE 3: OI↓ ({oi_change_pct:+.1f}%) + Price↑ ({ltp_change:+.2f})")
                print(f"                  → SHORT COVERING")
                print(f"                  → IMBALANCE = +0.15")
            elif oi_change_pct < -5 and ltp_change < 0:
                # OI down + Price down = Long unwinding
                imbalance = -0.15
                print(f"               ✅ RULE 4: OI↓ ({oi_change_pct:+.1f}%) + Price↓ ({ltp_change:+.2f})")
                print(f"                  → LONG UNWINDING")
                print(f"                  → IMBALANCE = -0.15")
            elif abs(oi_change_pct) > 3:
                # Moderate OI change
                imbalance = 0.10 if ltp_change > 0 else -0.10
                print(f"               ⚠️ RULE 5: Moderate OI change ({oi_change_pct:+.1f}%)")
                print(f"                  → IMBALANCE = {imbalance:+.2f}")
            elif abs(volume_delta) > 10000:
                # Fallback to volume delta
                imbalance = 0.10 if volume_delta > 0 else -0.10
                print(f"               ⚠️ RULE 6: Volume delta fallback ({volume_delta:+,})")
                print(f"                  → IMBALANCE = {imbalance:+.2f}")
            else:
                imbalance = 0.00
                print(f"               ⚖️ RULE 7: Neutral (no significant change)")
                print(f"                  → IMBALANCE = 0.00")
        
        enriched['imbalance'] = round(imbalance, 4)
        
        # Moneyness calculation
        moneyness = (strike - spot) / spot
        enriched['moneyness'] = round(moneyness, 4)
        
        # Gamma proxy
        if abs(moneyness) < 0.01:
            enriched['gamma_proxy'] = 0.5
        elif abs(moneyness) < 0.02:
            enriched['gamma_proxy'] = 0.3
        elif abs(moneyness) < 0.03:
            enriched['gamma_proxy'] = 0.15
        else:
            enriched['gamma_proxy'] = 0.05
        
        iv_display = f"{enriched.get('iv', 'N/A')}%" if enriched.get('iv') is not None else "None"
        print(f"            ✅ FINAL: IV={iv_display}, OI={oi}, Imbalance={enriched['imbalance']:.3f}")
        print(f"            {'='*50}")
        
        return enriched

    # -----------------------------------------------------------------
    # 6. 🔥 CHAIN AGGREGATION
    # -----------------------------------------------------------------
    def merge_chain(self, existing: Dict, new_data: Dict) -> Dict:
        for strike, data in new_data.items():
            if strike not in existing:
                existing[strike] = data
            else:
                for option_type in ['CE', 'PE']:
                    if option_type in data:
                        for key, value in data[option_type].items():
                            if value is not None and value > 0:
                                existing[strike][option_type][key] = value
        return existing

    # 🔥 FIX 6: Skip options with None IV
    def convert_chain_to_flat_format(self, chain_dict: Dict, expiry: str, symbol: str, spot: float) -> List[Dict]:
        flat_chain = []
        
        for strike, data in chain_dict.items():
            if strike == '_spot':
                continue
            
            ce_data = data.get('CE', {})
            if ce_data and ce_data.get('ltp', 0) > 0:
                iv_val = ce_data.get('iv')
                if iv_val is None:
                    continue
                
                flat_chain.append({
                    "strike": strike, "type": "CE",
                    "ltp": ce_data.get('ltp', 0), "bid": ce_data.get('bid', 0), "ask": ce_data.get('ask', 0),
                    "volume": ce_data.get('volume', 0), "oi": ce_data.get('oi', 0), "iv": iv_val,
                    "imbalance": ce_data.get('imbalance', 0), "moneyness": (strike - spot) / max(spot, 1),
                    "gamma_proxy": ce_data.get('gamma_proxy', 0.05), "expiry": expiry, "symbol": symbol,
                })
            
            pe_data = data.get('PE', {})
            if pe_data and pe_data.get('ltp', 0) > 0:
                iv_val = pe_data.get('iv')
                if iv_val is None:
                    continue
                
                flat_chain.append({
                    "strike": strike, "type": "PE",
                    "ltp": pe_data.get('ltp', 0), "bid": pe_data.get('bid', 0), "ask": pe_data.get('ask', 0),
                    "volume": pe_data.get('volume', 0), "oi": pe_data.get('oi', 0), "iv": iv_val,
                    "imbalance": pe_data.get('imbalance', 0), "moneyness": (strike - spot) / max(spot, 1),
                    "gamma_proxy": pe_data.get('gamma_proxy', 0.05), "expiry": expiry, "symbol": symbol,
                })
        
        return flat_chain

    # 🔥 FIX 7: Straddle IV uses mibian IVs
    def calculate_straddle_iv(self, chain: Dict, atm_strike: float, spot: float, days_to_expiry: int) -> Optional[float]:
        if atm_strike not in chain:
            return None
        
        ce_data = chain[atm_strike].get('CE', {})
        pe_data = chain[atm_strike].get('PE', {})
        
        ce_iv = ce_data.get('iv')
        pe_iv = pe_data.get('iv')
        
        if ce_iv is not None and pe_iv is not None:
            avg_iv = (ce_iv + pe_iv) / 2
            print(f"   📊 Straddle IV (from mibian): {avg_iv:.2f}% (CE: {ce_iv:.1f}%, PE: {pe_iv:.1f}%)")
            return round(avg_iv, 2)
        
        ce_ltp = ce_data.get('ltp', 0)
        pe_ltp = pe_data.get('ltp', 0)
        straddle = ce_ltp + pe_ltp
        
        if straddle > 0 and spot > 0 and days_to_expiry > 0:
            iv = (straddle / spot) * (365 / days_to_expiry) ** 0.5 * 100
            print(f"   ⚠️ Straddle IV (approximation fallback): {iv:.2f}%")
            return round(iv, 2)
        
        return None

    def calculate_market_imbalance(self, chain: Dict) -> float:
        total_ce_volume = 0
        total_pe_volume = 0
        
        for strike, data in chain.items():
            if strike == '_spot':
                continue
            ce_vol = data['CE'].get('volume', 0) or 0
            pe_vol = data['PE'].get('volume', 0) or 0
            total_ce_volume += ce_vol
            total_pe_volume += pe_vol
        
        total = total_ce_volume + total_pe_volume
        if total > 0:
            imbalance = (total_ce_volume - total_pe_volume) / total
            return round(imbalance, 4)
        return 0.0

    def get_adaptive_window(self, symbol: str) -> tuple:
        return DEFAULT_ATM_LANE, DEFAULT_ROTATING, ROTATION_SPEED

    def wait_for_rate_limit_reset(self):
        if self.first_request_time is not None:
            elapsed = time.time() - self.first_request_time
            if elapsed < 60:
                wait_time = 60 - elapsed
                if wait_time > 0.1:
                    print(f"⏳ Rate limit wait: {wait_time:.1f}s")
                    time.sleep(wait_time)
        self.first_request_time = None

    def _create_empty_snapshot(self, symbol: str, reason: str = "No data") -> Dict:
        print(f"⚠️ Creating empty snapshot for {symbol} - Reason: {reason}")
        
        spot_data = self.get_spot_with_features(symbol)
        if not spot_data:
            spot_data = {'ltp': 0, 'momentum': 0, 'open': 0, 'high': 0, 'low': 0, 'close': 0, 'change': 0, 'per_change': 0}
        
        spot = spot_data['ltp']
        expiry = self.get_locked_expiry(symbol) or 'UNKNOWN'
        
        return {
            'symbol': symbol, 'spot': spot, 'momentum': spot_data.get('momentum', 0), 'trend': 'NEUTRAL',
            'atm_strike': 0, 'expiry': expiry, 'chain': [], 'chain_dict': {},
            'features': {'symbol': symbol, 'spot': spot, 'ai_ready': False, 'days_to_expiry': 30},
            'ohlc': {'open': spot, 'high': spot, 'low': spot, 'close': spot, 'change': 0, 'per_change': 0},
            'timestamp': datetime.now().isoformat(), '_error_reason': reason
        }

    # -----------------------------------------------------------------
    # 11. 🎯 OPTION CHAIN – MAIN FUNCTION
    # -----------------------------------------------------------------
    def get_option_chain_sliding(self, symbol: str) -> Dict:
        print(f"\n{'='*80}")
        print(f"🔥 FETCHING OPTION CHAIN FOR {symbol}")
        print(f"{'='*80}")
        
        try:
            spot_data = self.get_spot_with_features(symbol)
            if not spot_data:
                print(f"❌ No spot data for {symbol}")
                return self._create_empty_snapshot(symbol, "No spot data")
            spot = spot_data['ltp']
            
            cached = self.smart_cache.get(symbol, spot)
            if cached:
                if cached.get('chain') is None:
                    cached['chain'] = []
                print(f"   ✅ Returning CACHED chain ({len(cached.get('chain', []))} options)")
                return cached
            
            if 'nse_fo' not in self.master_dfs:
                self.load_master_csv('nse_fo')
            
            if symbol not in self.nse_options:
                return self._create_empty_snapshot(symbol, f"No options data for {symbol}")
            
            options = self.nse_options[symbol]
            expiry = self.get_locked_expiry(symbol)
            if not expiry:
                return self._create_empty_snapshot(symbol, "No expiry locked")
            
            days_to_expiry = self.get_days_to_expiry(expiry)
            print(f"   📅 Expiry: {expiry} ({days_to_expiry} days)")
            
            current_options = [opt for opt in options if opt['expiry'] == expiry]
            
            if not current_options:
                return self._create_empty_snapshot(symbol, f"No options for expiry {expiry}")
            
            all_strikes = sorted(set([opt['strike'] for opt in current_options]))
            total_strikes = len(all_strikes)
            print(f"   📊 Total strikes available: {total_strikes}")
            
            near_strikes = [s for s in all_strikes if abs(s - spot) <= STRIKE_RANGE_LIMIT]
            print(f"   📊 Strikes within range (±{STRIKE_RANGE_LIMIT}): {len(near_strikes)}")
            
            atm_lane = DEFAULT_ATM_LANE
            rotating_size = DEFAULT_ROTATING
            
            atm_strikes = sorted(near_strikes, key=lambda x: abs(x - spot))[:atm_lane]
            remaining = [s for s in near_strikes if s not in atm_strikes]
            
            if remaining:
                ptr = self.strike_pointer.get(symbol, 0)
                rotating = remaining[ptr:ptr + rotating_size]
                new_ptr = ptr + ROTATION_SPEED
                if new_ptr >= len(remaining):
                    new_ptr = 0
                self.strike_pointer[symbol] = new_ptr
                print(f"   🔄 Rotating pointer: {ptr} → {new_ptr} (of {len(remaining)})")
            else:
                rotating = []
            
            selected_strikes = list(set(atm_strikes + rotating))
            print(f"\n   🎯 SELECTED STRIKES: {len(selected_strikes)}")
            print(f"      ATM strikes: {len(atm_strikes)}")
            print(f"      Rotating strikes: {len(rotating)}")
            
            new_slice = {}
            success_count = 0
            
            print(f"\n   📡 FETCHING QUOTES...")
            for strike in selected_strikes:
                ce_opt = next((o for o in current_options if o['strike'] == strike and o['type'] == 'CE'), None)
                pe_opt = next((o for o in current_options if o['strike'] == strike and o['type'] == 'PE'), None)
                
                ce_quote = self.get_quote('nse_fo', ce_opt['token']) if ce_opt else None
                pe_quote = self.get_quote('nse_fo', pe_opt['token']) if pe_opt else None
                
                if not ce_quote or not pe_quote:
                    print(f"      ⚠️ Strike {strike}: Missing quote")
                    continue
                
                ce_enriched = self.enrich_option_data(ce_quote, spot, days_to_expiry, strike, True, expiry)
                pe_enriched = self.enrich_option_data(pe_quote, spot, days_to_expiry, strike, False, expiry)
                
                if ce_enriched.get('ltp') is None or pe_enriched.get('ltp') is None:
                    print(f"      ⚠️ Strike {strike}: Missing LTP")
                    continue
                
                new_slice[strike] = {'CE': ce_enriched, 'PE': pe_enriched}
                success_count += 1
            
            print(f"\n   📊 Successfully fetched {success_count}/{len(selected_strikes)} strikes")
            
            existing = self.full_chain.get(symbol, {})
            self.full_chain[symbol] = self.merge_chain(existing, new_slice)
            chain_dict = self.full_chain[symbol]
            
            if not chain_dict:
                print(f"   ❌ No chain data collected")
                return self._create_empty_snapshot(symbol, "No chain data collected")
            
            chain_dict['_spot'] = spot
            
            completion = round(len(chain_dict) / len(near_strikes) * 100, 1) if len(near_strikes) > 0 else 0
            self.chain_completion[symbol] = completion
            print(f"   📊 Chain completion: {completion}% ({len(chain_dict)}/{len(near_strikes)} strikes)")
            
            # 🔥 FIX: ATM selection from valid strikes
            valid_strikes_both = [
                k for k in chain_dict.keys() 
                if k != '_spot'
                and chain_dict[k].get('CE', {}).get('iv') is not None
                and chain_dict[k].get('PE', {}).get('iv') is not None
            ]
            
            if valid_strikes_both:
                atm_strike_actual = min(valid_strikes_both, key=lambda x: abs(x - spot))
                print(f"   📍 ATM Strike: {atm_strike_actual} (both CE/PE IV valid)")
            else:
                valid_strikes_one = [
                    k for k in chain_dict.keys()
                    if k != '_spot'
                    and (chain_dict[k].get('CE', {}).get('iv') is not None 
                         or chain_dict[k].get('PE', {}).get('iv') is not None)
                ]
                if valid_strikes_one:
                    atm_strike_actual = min(valid_strikes_one, key=lambda x: abs(x - spot))
                    print(f"   ⚠️ ATM Strike: {atm_strike_actual} (one side IV valid)")
                else:
                    all_strikes = [k for k in chain_dict.keys() if k != '_spot']
                    if all_strikes:
                        atm_strike_actual = min(all_strikes, key=lambda x: abs(x - spot))
                        print(f"   🚨 ATM Strike: {atm_strike_actual} (NO valid IV)")
                    else:
                        return self._create_empty_snapshot(symbol, "No valid strikes")
            
            ce_atm = chain_dict[atm_strike_actual]['CE']['ltp']
            pe_atm = chain_dict[atm_strike_actual]['PE']['ltp']
            
            # 🔥 FIX: Use FULL chain for volume/OI calculations
            full_chain_data = self.full_chain.get(symbol, chain_dict)
            
            total_ce_oi = 0
            total_pe_oi = 0
            total_ce_volume = 0
            total_pe_volume = 0
            
            for k, data in full_chain_data.items():
                if k == '_spot':
                    continue
                ce_data = data.get('CE', {})
                pe_data = data.get('PE', {})
                total_ce_oi += ce_data.get('oi', 0) or 0
                total_pe_oi += pe_data.get('oi', 0) or 0
                total_ce_volume += ce_data.get('volume', 0) or 0
                total_pe_volume += pe_data.get('volume', 0) or 0
            
            pcr_oi = round(total_pe_oi / total_ce_oi, 3) if total_ce_oi > 0 else None
            flow = total_ce_volume - total_pe_volume
            
            # 🔥 FIX 11: Flow Delta calculation
            prev_flow = self.prev_flow.get(symbol, 0)
            flow_delta = flow - prev_flow
            self.prev_flow[symbol] = flow
            
            if flow_delta > 100000:
                flow_signal = "STRONG_INFLOW"
            elif flow_delta > 0:
                flow_signal = "INFLOW"
            elif flow_delta < -100000:
                flow_signal = "STRONG_OUTFLOW"
            elif flow_delta < 0:
                flow_signal = "OUTFLOW"
            else:
                flow_signal = "NEUTRAL"
            
            straddle = ce_atm + pe_atm
            straddle_iv = self.calculate_straddle_iv(chain_dict, atm_strike_actual, spot, days_to_expiry)
            market_imbalance = self.calculate_market_imbalance(chain_dict)
            
            trend = "UP" if spot_data['momentum'] > 0 else "DOWN" if spot_data['momentum'] < 0 else "NEUTRAL"
            
            flat_chain = self.convert_chain_to_flat_format(chain_dict, expiry, symbol, spot)
            
            # Cache full chain
            if symbol not in self._full_chain_cache:
                self._full_chain_cache[symbol] = {}
            cache = self._full_chain_cache[symbol]
            for opt in flat_chain:
                strike = opt['strike']
                opt_type = opt['type']
                if strike not in cache:
                    cache[strike] = {}
                cache[strike][opt_type] = {'ltp': opt.get('ltp'), 'oi': opt.get('oi'), 'volume': opt.get('volume'), 'iv': opt.get('iv')}
            
            is_ai_ready = len(flat_chain) >= MIN_STRIKES_FOR_AI and pcr_oi is not None and straddle > MIN_STRADDLE
            
            print(f"\n   {'='*50}")
            print(f"   📊 CHAIN SUMMARY:")
            print(f"   {'='*50}")
            print(f"      Spot: ₹{spot:.2f}")
            print(f"      ATM Strike: {atm_strike_actual}")
            print(f"      ATM Straddle: ₹{straddle:.2f}")
            if straddle_iv:
                print(f"      Straddle IV: {straddle_iv:.2f}%")
            print(f"      PCR (OI - full chain): {pcr_oi}")
            print(f"      Flow: {flow:+,.0f} (Delta: {flow_delta:+,.0f}) [{flow_signal}]")
            print(f"      Market Imbalance: {market_imbalance:+.3f}")
            print(f"      Chain Size: {len(flat_chain)} options")
            print(f"      Cached Strikes: {len(cache)}")
            print(f"      AI Ready: {'✅ YES' if is_ai_ready else '❌ NO'}")
            print(f"   {'='*50}\n")
            
            features = {
                'symbol': symbol, 'timestamp': datetime.now().isoformat(),
                'spot': round(spot, 2), 'momentum': round(spot_data['momentum'], 2), 'trend': trend,
                'atm_strike': atm_strike_actual, 'ce_atm': round(ce_atm, 2), 'pe_atm': round(pe_atm, 2),
                'straddle': round(straddle, 2), 'pcr_oi': pcr_oi, 'iv_straddle': straddle_iv,
                'volatility_regime': "HIGH" if straddle > 500 else "MEDIUM" if straddle > 200 else "LOW",
                'total_ce_volume': total_ce_volume, 'total_pe_volume': total_pe_volume,
                'flow': flow, 'flow_delta': flow_delta, 'flow_signal': flow_signal,
                'flow_strength': round(abs(flow)/(total_ce_volume+total_pe_volume+1), 3),
                'market_imbalance': market_imbalance, 'active_strikes': len(flat_chain),
                'near_strikes': len(near_strikes), 'total_strikes': total_strikes,
                'chain_completion': completion, 'expiry': expiry, 'days_to_expiry': days_to_expiry,
                'ai_ready': is_ai_ready, 'cached_strikes': len(cache),
                'open': spot_data['open'], 'high': spot_data['high'], 'low': spot_data['low'], 'close': spot_data['close'],
                'change': spot_data['change'], 'per_change': spot_data['per_change'],
            }
            
            result = {
                'symbol': symbol, 'spot': spot, 'momentum': spot_data['momentum'], 'trend': trend,
                'atm_strike': atm_strike_actual, 'expiry': expiry, 'chain': flat_chain, 'chain_dict': chain_dict,
                'features': features, 'full_chain_cache': cache,
                'ohlc': {'open': spot_data['open'], 'high': spot_data['high'], 'low': spot_data['low'],
                         'close': spot_data['close'], 'change': spot_data['change'], 'per_change': spot_data['per_change']},
                'timestamp': datetime.now().isoformat()
            }
            
            self.history[symbol].append(result)
            self.smart_cache.set(symbol, result, spot)
            
            return result
            
        except Exception as e:
            logger.error(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return self._create_empty_snapshot(symbol, f"Exception: {str(e)}")

    # -----------------------------------------------------------------
    # 12. 🤖 AI PAYLOAD
    # -----------------------------------------------------------------
    def get_ai_payload(self, symbol: str) -> Optional[Dict]:
        print(f"\n🤖 Generating AI payload for {symbol}...")
        snapshot = self.get_option_chain_sliding(symbol)
        if not snapshot:
            return None
        
        if snapshot.get('chain') is None:
            snapshot['chain'] = []
        
        f = snapshot['features']
        
        ai_input = {
            "symbol": symbol, "spot": f['spot'], "atm": f['atm_strike'],
            "expiry": f['expiry'], "days_to_expiry": f['days_to_expiry'],
            "chain_completion": f['chain_completion'], "active_strikes": f['active_strikes'],
            "chain": snapshot['chain'],
            "ohlc": {"open": f['open'], "high": f['high'], "low": f['low'], "close": f['close'],
                     "change": f['change'], "per_change": f['per_change']},
            "metrics": {"pcr": f['pcr_oi'], "straddle": f['straddle'], "flow": f['flow'],
                        "flow_delta": f.get('flow_delta', 0), "flow_signal": f.get('flow_signal', 'NEUTRAL'),
                        "momentum": f['momentum'], "volatility_regime": f['volatility_regime'],
                        "iv_straddle": f['iv_straddle'], "market_imbalance": f['market_imbalance']},
            "ai_ready": f['ai_ready'], "timestamp": f['timestamp']
        }
        
        print(f"   ✅ AI Payload ready: {f['ai_ready']}")
        
        return {
            'current': snapshot, 'ai_input': ai_input,
            'health': self.health.get_status(), 'ai_ready': f['ai_ready'],
            'timestamp': datetime.now().isoformat()
        }

    # -----------------------------------------------------------------
    # 🔥 get_market_snapshot() FOR COMPATIBILITY
    # -----------------------------------------------------------------
    def get_market_snapshot(self, symbol: str) -> Optional[Dict]:
        spot_data = self.get_spot_with_features(symbol)
        if not spot_data:
            return None
        
        return {
            'symbol': symbol, 'ltp': spot_data.get('ltp', 0), 'spot': spot_data.get('ltp', 0),
            'open': spot_data.get('open', 0), 'high': spot_data.get('high', 0),
            'low': spot_data.get('low', 0), 'close': spot_data.get('close', 0),
            'change': spot_data.get('change', 0), 'change_pct': spot_data.get('per_change', 0),
            'timestamp': datetime.now().isoformat()
        }

    # -----------------------------------------------------------------
    # 13. 🔄 CONTINUOUS FEED
    # -----------------------------------------------------------------
    def continuous_feed(self, max_iterations: int = None):
        print(f"\n{'='*80}")
        print(f"🔥 CONTINUOUS FEED STARTED")
        print(f"{'='*80}")
        print(f"   Active symbols: {ACTIVE_SYMBOLS}")
        print(f"   Window: {DEFAULT_ATM_LANE} ATM + {DEFAULT_ROTATING} rotating = {DEFAULT_ATM_LANE + DEFAULT_ROTATING} strikes")
        print(f"   IV Method: {'MIBIAN BLACK-SCHOLES' if MIBIAN_AVAILABLE else 'APPROXIMATION'}")
        print(f"   🔥 Flow Delta: ENABLED")
        print(f"   🔥 V2.1: Imbalance fallback using volume delta")
        print(f"   🔥 V2.2: OI-Based imbalance calculation (institutional method)")
        print(f"{'='*80}\n")
        
        iteration = 0
        
        while self.running:
            for symbol in ACTIVE_SYMBOLS:
                self.wait_for_rate_limit_reset()
                iteration += 1
                
                print(f"\n{'='*80}")
                print(f"📊 CYCLE #{iteration} - {symbol} - {datetime.now().strftime('%H:%M:%S')}")
                print(f"{'='*80}")
                
                start_time = time.time()
                payload = self.get_ai_payload(symbol)
                elapsed = time.time() - start_time
                
                if payload:
                    f = payload['current']['features']
                    print(f"\n   ✅ Cycle complete in {elapsed:.1f}s")
                    print(f"   AI Ready: {'✅ YES' if f['ai_ready'] else '⏳ NO'}")
                    
                    if payload['ai_ready']:
                        print(f"\n🎯🎯🎯 AI READY! {symbol} - FULL DATA READY FOR TRADING! 🎯🎯🎯")
                else:
                    print(f"\n   ❌ No data for {symbol}")
            
            if max_iterations and iteration >= max_iterations:
                break


# ========================================================================
# 🚀 MAIN
# ========================================================================
def main():
    print("\n" + "="*80)
    print("🔥 KOTAK NEO – INSTITUTIONAL GRADE IV ENGINE (FINAL V2.2)")
    print("="*80)
    print(f"✅ Symbols: {ACTIVE_SYMBOLS}")
    print(f"✅ Window: {DEFAULT_ATM_LANE} ATM + {DEFAULT_ROTATING} rotating = {DEFAULT_ATM_LANE + DEFAULT_ROTATING} strikes")
    print(f"✅ IV Method: {'MIBIAN BLACK-SCHOLES' if MIBIAN_AVAILABLE else 'APPROXIMATION'}")
    print(f"✅ All Fixes Applied (1-11) + V2.0 Quote Cache + V2.1 Volume Delta + V2.2 OI-Based Imbalance")
    print("="*80 + "\n")

    totp = input("🔑 Enter TOTP: ")
    
    term = KotakNeoTerminal()
    term.login(totp)
    term.continuous_feed(max_iterations=None)


if __name__ == "__main__":
    main()