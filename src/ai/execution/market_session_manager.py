"""
🔥 MARKET SESSION MANAGER - EXECUTION FOLDER
==============================================
SINGLE AUTHORITY FOR:
- Login management (Paper/Live mode with Live Data)
- Session persistence
- Market timing (NSE/MCX hours)
- Symbol validation
- Holiday/Event detection

📌 LOCATION: src/ai/execution/market_session_manager.py
📌 AUTHORITY: ONLY THIS FILE MANAGES LOGIN AND MARKET STATUS
"""

import time
import os
import pickle
from datetime import datetime, timedelta, date
from typing import Dict, Optional, Tuple, Any, List
import threading

# Import config for mode
try:
    from config.trading_config import MODE, PAPER_STARTING_CAPITAL, ENABLE_LIVE_DATA
    CONFIG_AVAILABLE = True
except ImportError:
    CONFIG_AVAILABLE = False
    MODE = "paper"
    PAPER_STARTING_CAPITAL = 100000
    ENABLE_LIVE_DATA = True


class MarketSessionManager:
    """
    SINGLE AUTHORITY for:
    ✅ Login management (Paper/Live mode with Live Data)
    ✅ Session persistence
    ✅ Market hours
    ✅ Symbol validation
    ✅ Holiday/Event detection
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._initialized = True
        self.session_file = "kotak_session.pkl"
        self.adapter = None
        self.logged_in = False
        self.user_name = None
        self.login_time = None
        self.mode = MODE  # "paper" or "live"
        self.enable_live_data = ENABLE_LIVE_DATA
        
        # Indian market holidays (2025)
        self.known_holidays = self._get_indian_holidays()
        
        # Major economic events
        self.known_events = self._get_major_events()
        
        # Load session if live data enabled (paper mode me bhi)
        if self.enable_live_data:
            self._load_session()
        
        print("\n" + "="*70)
        print("🔥 MARKET SESSION MANAGER - CENTRAL AUTHORITY")
        print("="*70)
        print(f"   Mode: {self.mode.upper()}")
        print(f"   Live Data Enabled: {self.enable_live_data}")
        print(f"   Login status: {'✅ LOGGED IN' if self.logged_in else '❌ NOT LOGGED IN'}")
        if self.mode == "paper":
            print(f"   📌 Paper Mode: No real trades, but LIVE DATA for scanning")
        print("="*70)
    
    # =================================================================
    # 🔐 LOGIN MANAGEMENT - SINGLE AUTHORITY
    # =================================================================
    
    def _get_indian_holidays(self) -> List[str]:
        """Get list of Indian market holidays (2025)"""
        return [
            "2025-01-26", "2025-03-08", "2025-03-31", "2025-04-10",
            "2025-04-14", "2025-04-18", "2025-05-01", "2025-08-15",
            "2025-08-27", "2025-10-02", "2025-10-21", "2025-10-22",
            "2025-11-05", "2025-12-25"
        ]
    
    def _get_major_events(self) -> List[Dict]:
        """Get list of major economic events (2025)"""
        return [
            {"date": "2025-02-01", "name": "Union Budget", "type": "DOMESTIC"},
            {"date": "2025-06-06", "name": "RBI Policy", "type": "DOMESTIC"},
            {"date": "2025-03-15", "name": "FOMC Meeting", "type": "GLOBAL"},
            {"date": "2025-09-18", "name": "FOMC Meeting", "type": "GLOBAL"},
            {"date": "2025-12-11", "name": "FOMC Meeting", "type": "GLOBAL"},
            {"date": "2025-01-29", "name": "US Fed Meeting", "type": "GLOBAL"},
            {"date": "2025-07-30", "name": "US Fed Meeting", "type": "GLOBAL"},
        ]
    
    def _load_session(self):
        """Load saved session from file"""
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, 'rb') as f:
                    session = pickle.load(f)
                    session_time = session.get('timestamp', 0)
                    
                    # Session valid for 23 hours
                    if time.time() - session_time < 82800:
                        self.logged_in = True
                        self.user_name = session.get('user_name', 'Unknown')
                        self.login_time = datetime.fromtimestamp(session_time)
                        print(f"   ✅ Loaded session from {self.login_time.strftime('%H:%M')}")
                    else:
                        print(f"   ⚠️ Session expired")
                        self.logged_in = False
            except Exception as e:
                print(f"   ⚠️ Error loading session: {e}")
                self.logged_in = False
    
    def _save_session(self):
        """Save session to file"""
        try:
            with open(self.session_file, 'wb') as f:
                pickle.dump({
                    'timestamp': time.time(),
                    'user_name': self.user_name
                }, f)
            print(f"   ✅ Session saved")
        except Exception as e:
            print(f"   ⚠️ Failed to save session: {e}")
    
    def set_adapter(self, adapter):
        """Set the Kotak Neo adapter instance"""
        self.adapter = adapter
        # 🔥 FIX: Paper mode me bhi adapter set karo
        if adapter and hasattr(adapter, 'logged_in'):
            self.logged_in = adapter.logged_in
            if hasattr(adapter, 'user_name'):
                self.user_name = adapter.user_name
            if self.logged_in:
                self.login_time = datetime.now()
                self._save_session()
    
    # =================================================================
    # 🔥 NEW: GET ADAPTER METHOD - FOR ACCESS FROM OTHER CLASSES
    # =================================================================
    def get_adapter(self):
        """
        Get the current Kotak Neo adapter instance
        Returns None if not set
        """
        return self.adapter
    
    def login(self, totp: str) -> bool:
        """
        Login to Kotak Neo
        🔥 Paper mode me bhi login allow for live data
        """
        if not self.adapter:
            print(f"   ❌ No adapter available")
            return False
        
        try:
            print(f"   🔄 Logging in to Kotak Neo...")
            success = self.adapter.login(totp)
            if success:
                self.logged_in = True
                self.adapter.logged_in = True  # ✅ FIX: Update adapter's logged_in flag
                self.user_name = getattr(self.adapter, 'user_name', 'Unknown')
                self.login_time = datetime.now()
                self._save_session()
                print(f"   ✅ Login successful! Welcome: {self.user_name}")
            else:
                self.logged_in = False
                print(f"   ❌ Login failed")
            return success
        except Exception as e:
            print(f"   ❌ Login error: {e}")
            self.logged_in = False
            return False
    
    def logout(self):
        """Clear session"""
        self.logged_in = False
        self.user_name = None
        self.login_time = None
        if os.path.exists(self.session_file):
            try:
                os.remove(self.session_file)
                print(f"   ✅ Session cleared")
            except:
                pass
    
    def is_logged_in(self) -> bool:
        """Check if logged in"""
        return self.logged_in
    
    def require_login(self) -> bool:
        """
        Check if login is required
        🔥 Paper mode me bhi login required for live data
        """
        if not self.enable_live_data:
            return False
        return not self.logged_in
    
    def auto_login_if_needed(self):
        """
        Auto login if live data enabled
        🔥 FIXED: Always allow login even if market closed
        Session should be created on weekend so Monday websocket connects instantly
        """
        if not self.enable_live_data:
            print("📌 Live data disabled in config")
            return False
        
        # 🔥 FIX: Remove market status check - always allow login
        # This ensures session is created even on weekends
        # So Monday morning websocket connects instantly
        
        if self.logged_in:
            print("✅ Already logged in")
            return True
        
        print("\n🔐 PAPER MODE WITH LIVE DATA - Login required")
        print("   (This will NOT execute real trades)")
        print("   📡 Initializing Kotak session...")
        
        try:
            from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
            totp = input("🔑 Enter TOTP: ").strip()
            
            if len(totp) != 6:
                print("❌ Invalid TOTP")
                return False
            
            # ✅ FIX: Only create adapter if not exists
            if not self.adapter:
                print("   🔧 Creating new Kotak adapter...")
                self.adapter = KotakNeoTerminal()
            
            # Login using existing adapter
            print("   🔄 Attempting login...")
            success = self.adapter.login(totp)
            
            if success:
                self.logged_in = True
                self.adapter.logged_in = True  # ✅ FIX: Update adapter's logged_in flag
                self.user_name = getattr(self.adapter, 'user_name', 'Unknown')
                self.login_time = datetime.now()
                self._save_session()
                print("✅ Live data connected (PAPER MODE)")
                print(f"   👤 User: {self.user_name}")
                print(f"   🕐 Login time: {self.login_time.strftime('%Y-%m-%d %H:%M:%S')}")
                return True
            else:
                print("❌ Login failed - using mock data")
                return False
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    # =================================================================
    # 📅 MARKET HOURS - SINGLE SOURCE OF TRUTH
    # =================================================================
    
    def get_market_status(self, now: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Get current market status for all exchanges
        Returns: {
            'nse': bool,
            'mcx': bool,
            'bse': bool,
            'any_open': bool,
            'active_market': str,
            'time_until_close': str,
            'is_holiday': bool,
            'is_half_day': bool,
            'event_today': dict
        }
        """
        if now is None:
            now = datetime.now()
        
        hour = now.hour
        minute = now.minute
        weekday = now.weekday()
        today_str = now.strftime("%Y-%m-%d")
        
        # Check for holiday
        is_holiday = today_str in self.known_holidays
        
        # Check for event
        event_today = None
        for event in self.known_events:
            if event["date"] == today_str:
                event_today = event
                break
        
        # Saturday is half-day in India
        is_half_day = weekday == 5  # Saturday
        
        # Default closed
        nse_open = False
        mcx_open = False
        bse_open = False
        
        # Weekend check - no trading on weekends or holidays
        if weekday < 5 and not is_holiday:  # Monday to Friday, not holiday
            # NSE: 9:15 AM to 3:30 PM
            nse_open = (hour == 9 and minute >= 15) or (9 < hour < 15) or (hour == 15 and minute <= 30)
            
            # BSE: Same as NSE
            bse_open = nse_open
            
            # MCX: 9:00 AM to 11:30/11:55 PM
            if hour >= 9 and hour < 17:  # Morning session
                mcx_open = True
            elif hour >= 17 and hour < 23:  # Evening session
                mcx_open = True
            elif hour == 23 and minute <= 55:  # Late evening
                mcx_open = True
        
        # Determine active market
        if nse_open:
            active = "NSE"
        elif mcx_open:
            active = "MCX"
        else:
            active = "CLOSED"
        
        # Calculate time until close
        time_until_close = "N/A"
        if active == "NSE":
            close_time = now.replace(hour=15, minute=30, second=0)
            if now > close_time:
                close_time += timedelta(days=1)
            delta = close_time - now
            time_until_close = f"{delta.seconds//3600}h {(delta.seconds//60)%60}m"
        elif active == "MCX":
            if hour < 17:
                close_time = now.replace(hour=17, minute=0, second=0)
            else:
                close_time = now.replace(hour=23, minute=55 if hour >= 23 else 30, second=0)
            delta = close_time - now
            time_until_close = f"{delta.seconds//3600}h {(delta.seconds//60)%60}m"
        
        return {
            'nse': nse_open,
            'mcx': mcx_open,
            'bse': bse_open,
            'any_open': nse_open or mcx_open or bse_open,
            'active_market': active,
            'time_until_close': time_until_close,
            'is_holiday': is_holiday,
            'is_half_day': is_half_day,
            'event_today': event_today,
            'timestamp': now.isoformat()
        }
    
    def is_market_open(self, symbol: str = None) -> bool:
        """
        Check if market is open for specific symbol
        If symbol is None, checks if any market is open
        """
        status = self.get_market_status()
        
        if symbol is None:
            return status['any_open']
        
        # Commodity symbols (MCX)
        commodity_symbols = ["GOLD", "SILVER", "CRUDE", "COPPER", "NATURALGAS",
                            "ZINC", "LEAD", "ALUMINIUM", "NICKEL", "COTTON"]
        if symbol in commodity_symbols:
            return status['mcx']
        
        # Index symbols (NSE/BSE)
        index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]
        if symbol in index_symbols:
            return status['nse'] or status['bse']
        
        return status['any_open']
    
    def get_active_market(self) -> str:
        """Get currently active market"""
        return self.get_market_status()['active_market']
    
    # =================================================================
    # 🔍 SYMBOL VALIDATION
    # =================================================================
    
    def get_symbol_market(self, symbol: str) -> str:
        """Get which exchange a symbol belongs to"""
        index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]
        commodity_symbols = ["GOLD", "SILVER", "CRUDE", "COPPER", "NATURALGAS",
                            "ZINC", "LEAD", "ALUMINIUM", "NICKEL", "COTTON"]
        
        if symbol in index_symbols:
            return "NSE"
        elif symbol in commodity_symbols:
            return "MCX"
        else:
            return "UNKNOWN"
    
    def can_trade_symbol(self, symbol: str) -> Tuple[bool, str]:
        """
        Check if we can trade this symbol now
        Returns: (can_trade, reason)
        """
        # Check if login required
        if self.require_login():
            return False, "Login required for live data"
        
        # Check market open
        if not self.is_market_open(symbol):
            market = self.get_symbol_market(symbol)
            return False, f"{market} market closed"
        
        # Check holiday
        status = self.get_market_status()
        if status['is_holiday']:
            return False, "Market holiday"
        
        return True, "OK"
    
    # =================================================================
    # 📊 DISTORTION DETECTION (Holiday/Event)
    # =================================================================
    
    def get_distortion_level(self) -> Dict[str, Any]:
        """
        Get current market distortion level
        Returns: {
            'level': str,  # NONE/LOW/MEDIUM/HIGH
            'type': str,   # HOLIDAY/EVENT/GLOBAL/MIXED/NONE
            'can_trade': bool,
            'reason': str
        }
        """
        status = self.get_market_status()
        
        if status['is_holiday']:
            return {
                'level': 'HIGH',
                'type': 'HOLIDAY',
                'can_trade': False,
                'reason': 'Market closed for holiday'
            }
        
        if status['event_today']:
            event = status['event_today']
            if event['type'] == 'DOMESTIC':
                return {
                    'level': 'HIGH',
                    'type': 'EVENT',
                    'can_trade': False,
                    'reason': f"Major event: {event['name']}"
                }
            else:
                return {
                    'level': 'MEDIUM',
                    'type': 'GLOBAL',
                    'can_trade': True,
                    'reason': f"Global event: {event['name']} - trade with caution"
                }
        
        if status['is_half_day']:
            return {
                'level': 'MEDIUM',
                'type': 'HOLIDAY',
                'can_trade': True,
                'reason': 'Half day - reduced liquidity'
            }
        
        return {
            'level': 'NONE',
            'type': 'NONE',
            'can_trade': True,
            'reason': 'Normal market conditions'
        }
    
    def get_status_report(self) -> str:
        """Get human-readable status report"""
        status = self.get_market_status()
        distortion = self.get_distortion_level()
        
        lines = []
        lines.append("="*50)
        lines.append("📊 MARKET STATUS REPORT")
        lines.append("="*50)
        lines.append(f"Mode: {self.mode.upper()}")
        lines.append(f"Live Data: {'ENABLED' if self.enable_live_data else 'DISABLED'}")
        lines.append(f"Login Status: {'✅ LOGGED IN' if self.logged_in else '❌ NOT LOGGED IN'}")
        lines.append(f"Active Market: {status['active_market']}")
        lines.append(f"Time Until Close: {status['time_until_close']}")
        lines.append(f"Distortion Level: {distortion['level']}")
        lines.append(f"Distortion Type: {distortion['type']}")
        lines.append(f"Can Trade: {'✅ YES' if distortion['can_trade'] else '❌ NO'}")
        lines.append(f"Reason: {distortion['reason']}")
        lines.append("="*50)
        
        return "\n".join(lines)


# =====================================================================
# GLOBAL SINGLETON INSTANCE
# =====================================================================
market_session = MarketSessionManager()