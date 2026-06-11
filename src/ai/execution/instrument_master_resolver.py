import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("InstrumentResolver")


class InstrumentMasterResolver:
    """
    Production grade resolver for Kotak Neo instrument masters.
    
    Features:
    - auto expiry detection
    - weekly/monthly auto handling
    - ATM strike finder (FAST numpy implementation)
    - instrument token lookup
    - fast in-memory cache
    - SAFE column handling with fallbacks
    - SPECIAL column mapping for Kotak Neo CSV format
    """

    def __init__(self, instrument_path):
        """
        Initialize resolver with path to instrument CSV files
        
        Args:
            instrument_path: Path to directory containing nse_fo.csv and mcx_fo.csv
        """
        self.instrument_path = Path(instrument_path)
        
        self.nse_master = None
        self.mcx_master = None
        
        self.expiry_cache = {}
        
        # 🔥 Track column mappings for flexibility
        self.column_mappings = {
            'nse': {},
            'mcx': {}
        }
        
        # 🔥 SPECIAL COLUMN MAPPINGS for Kotak Neo format
        self.special_columns = {
            "psymbol": "symbol",
            "pexpirydate": "expiry",
            "dstrikeprice;": "strike",
            "psymbolname": "symbol_name",
            "pexpiry": "expiry",
            "dstrikeprice": "strike",
            "pOptionType": "option_type",
            "pInstType": "instrument_type",
            "pSymbol": "token"
        }
        
        # Load masters with error handling
        self.load_masters()

    # ---------------------------------------------------
    # LOAD MASTER FILES WITH SAFE COLUMN HANDLING
    # ---------------------------------------------------
    
    def load_masters(self):
        """Load master CSV files with safe column handling"""
        nse_file = self.instrument_path / "nse_fo.csv"
        mcx_file = self.instrument_path / "mcx_fo.csv"
        
        print("\n📥 Loading instrument masters...")
        
        # Check if files exist
        if not nse_file.exists():
            print(f"⚠️ NSE master file not found: {nse_file}")
            self.nse_master = pd.DataFrame()
        else:
            try:
                self.nse_master = pd.read_csv(nse_file)
                print(f"✅ Loaded NSE master: {len(self.nse_master)} rows")
                self._normalize_columns(self.nse_master, 'nse')
            except Exception as e:
                print(f"❌ Error loading NSE master: {e}")
                self.nse_master = pd.DataFrame()
        
        if not mcx_file.exists():
            print(f"⚠️ MCX master file not found: {mcx_file}")
            self.mcx_master = pd.DataFrame()
        else:
            try:
                self.mcx_master = pd.read_csv(mcx_file)
                print(f"✅ Loaded MCX master: {len(self.mcx_master)} rows")
                self._normalize_columns(self.mcx_master, 'mcx')
            except Exception as e:
                print(f"❌ Error loading MCX master: {e}")
                self.mcx_master = pd.DataFrame()
    
    def _normalize_columns(self, df, market):
        """Normalize column names to expected format"""
        if df.empty:
            return
        
        # Make all column names lowercase for easier matching
        df.columns = [str(col).lower().strip() for col in df.columns]
        
        # 🔥 FIX 1: Apply special column mappings for Kotak Neo format
        for real_col, alias in self.special_columns.items():
            real_col_lower = real_col.lower().strip()
            if real_col_lower in df.columns:
                df[alias] = df[real_col_lower]
                print(f"   ✅ Mapped '{real_col}' → '{alias}' in {market} master")
        
        # 🔥 Find expiry column (multiple possible names)
        expiry_columns = ['expiry', 'expiry_date', 'expirydate', 'expiry_dt', 'exp_dt', 'expdate', 'pexpirydate']
        found_expiry = None
        
        for col in expiry_columns:
            if col in df.columns:
                found_expiry = col
                break
        
        if found_expiry:
            print(f"   ✅ Found expiry column: '{found_expiry}' in {market} master")
            # Convert to datetime with error handling
            try:
                df['expiry_date'] = pd.to_datetime(df[found_expiry], errors='coerce')
                df['expiry'] = df['expiry_date'].dt.date
                self.column_mappings[market]['expiry'] = found_expiry
            except Exception as e:
                print(f"   ⚠️ Error converting expiry: {e}")
                # Try alternate format
                try:
                    df['expiry_date'] = pd.to_datetime(df[found_expiry], format='%d-%b-%Y', errors='coerce')
                    df['expiry'] = df['expiry_date'].dt.date
                except:
                    df['expiry'] = None
        else:
            print(f"   ⚠️ No expiry column found in {market} master. Available columns: {list(df.columns)[:10]}...")
            df['expiry'] = None
        
        # 🔥 Find symbol column
        symbol_columns = ['symbol', 'tradingsymbol', 'trading_symbol', 'symbolname', 'name', 'psymbol', 'psymbolname']
        found_symbol = None
        
        for col in symbol_columns:
            if col in df.columns:
                found_symbol = col
                break
        
        if found_symbol:
            print(f"   ✅ Found symbol column: '{found_symbol}'")
            df['symbol'] = df[found_symbol]
            self.column_mappings[market]['symbol'] = found_symbol
        else:
            print(f"   ⚠️ No symbol column found in {market} master")
            df['symbol'] = None
        
        # 🔥 Find strike column
        strike_columns = ['strike', 'strikeprice', 'strike_price', 'strikepx', 'strike_px', 'dstrikeprice', 'dstrikeprice;']
        found_strike = None
        
        for col in strike_columns:
            if col in df.columns:
                found_strike = col
                break
        
        if found_strike:
            print(f"   ✅ Found strike column: '{found_strike}'")
            df['strike'] = pd.to_numeric(df[found_strike], errors='coerce')
            self.column_mappings[market]['strike'] = found_strike
        else:
            print(f"   ⚠️ No strike column found in {market} master")
            df['strike'] = None
        
        # 🔥 Find instrument token column
        token_columns = ['instrument_token', 'token', 'pSymbol', 'symboltoken', 'scripcode', 'psymbol']
        found_token = None
        
        for col in token_columns:
            if col in df.columns:
                found_token = col
                break
        
        if found_token:
            print(f"   ✅ Found token column: '{found_token}'")
            df['instrument_token'] = df[found_token]
            self.column_mappings[market]['token'] = found_token
        else:
            print(f"   ⚠️ No token column found in {market} master")
            df['instrument_token'] = None
        
        # 🔥 Find instrument type column
        type_columns = ['instrument_type', 'insttype', 'option_type', 'pOptionType', 'opttype', 'pInstType']
        found_type = None
        
        for col in type_columns:
            if col in df.columns:
                found_type = col
                break
        
        if found_type:
            df['instrument_type'] = df[found_type]
            self.column_mappings[market]['type'] = found_type
        else:
            df['instrument_type'] = None
        
        # 🔥 Clean up data types
        if 'strike' in df.columns:
            df['strike'] = pd.to_numeric(df['strike'], errors='coerce')
        
        # Print summary of found columns
        found_cols = []
        if 'symbol' in df.columns:
            found_cols.append('symbol')
        if 'expiry' in df.columns:
            found_cols.append('expiry')
        if 'strike' in df.columns:
            found_cols.append('strike')
        if 'instrument_token' in df.columns:
            found_cols.append('token')
        if 'instrument_type' in df.columns:
            found_cols.append('type')
        
        print(f"   📊 Normalized columns: {', '.join(found_cols)}")

    # ---------------------------------------------------
    # GET MASTER
    # ---------------------------------------------------
    
    def get_master(self, symbol):
        """Get appropriate master dataframe for symbol"""
        if symbol in ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX"]:
            return self.nse_master
        elif symbol in ["GOLD", "SILVER", "CRUDEOIL", "NATURALGAS", "COPPER"]:
            return self.mcx_master
        else:
            return None

    # ---------------------------------------------------
    # FIND NEAREST EXPIRY
    # ---------------------------------------------------
    
    def get_nearest_expiry(self, symbol):
        """Get nearest expiry date for symbol"""
        if symbol in self.expiry_cache:
            return self.expiry_cache[symbol]
        
        master = self.get_master(symbol)
        if master is None or master.empty or 'expiry' not in master.columns:
            print(f"   ⚠️ Cannot get expiry for {symbol}: master empty or no expiry column")
            return None
        
        today = datetime.now().date()
        
        # Filter for symbol
        symbol_df = master[master['symbol'] == symbol] if 'symbol' in master.columns else pd.DataFrame()
        
        if symbol_df.empty:
            print(f"   ⚠️ No data found for symbol {symbol}")
            return None
        
        # Get future expiries
        future_expiries = symbol_df[symbol_df['expiry'] >= today] if 'expiry' in symbol_df.columns else pd.DataFrame()
        
        if future_expiries.empty:
            print(f"   ⚠️ No future expiries found for {symbol}")
            return None
        
        expiry = future_expiries['expiry'].min()
        
        self.expiry_cache[symbol] = expiry
        print(f"   📅 Nearest expiry for {symbol}: {expiry}")
        
        return expiry

    # ---------------------------------------------------
    # GET OPTION CHAIN
    # ---------------------------------------------------
    
    def get_option_chain(self, symbol):
        """Get option chain for nearest expiry"""
        expiry = self.get_nearest_expiry(symbol)
        if expiry is None:
            return pd.DataFrame()
        
        master = self.get_master(symbol)
        if master is None or master.empty:
            return pd.DataFrame()
        
        # Filter for symbol and expiry
        chain = master[
            (master['symbol'] == symbol) &
            (master['expiry'] == expiry)
        ]
        
        # Filter for options only (if instrument_type column exists)
        if 'instrument_type' in chain.columns:
            chain = chain[chain['instrument_type'].str.contains('OPT|CE|PE', na=False, case=False)]
        
        return chain

    # ---------------------------------------------------
    # FIND ATM STRIKE - FAST NUMPY VERSION
    # ---------------------------------------------------
    
    def get_atm_strike(self, symbol, spot):
        """
        Find ATM strike closest to spot price
        🔥 FIX 2: FAST numpy implementation
        """
        chain = self.get_option_chain(symbol)
        
        if chain.empty or 'strike' not in chain.columns:
            print(f"   ⚠️ Cannot find ATM strike for {symbol}: chain empty or no strike column")
            return None
        
        strikes = chain['strike'].dropna().unique()
        
        if len(strikes) == 0:
            print(f"   ⚠️ No valid strikes found for {symbol}")
            return None
        
        # 🔥 FIX: FAST numpy implementation
        strikes_array = np.array(strikes)
        spot_float = float(spot)
        atm_index = np.abs(strikes_array - spot_float).argmin()
        atm = strikes_array[atm_index]
        
        print(f"   🎯 ATM Strike: {atm} (closest to spot: {spot})")
        return atm

    # ---------------------------------------------------
    # GET STRIKE WINDOW
    # ---------------------------------------------------
    
    def get_strike_window(self, symbol, spot, window=5):
        """
        Get list of strikes around ATM
        window: number of strikes above and below ATM
        """
        chain = self.get_option_chain(symbol)
        
        if chain.empty or 'strike' not in chain.columns:
            return []
        
        strikes = sorted(chain['strike'].dropna().unique())
        
        atm = self.get_atm_strike(symbol, spot)
        if atm is None:
            return []
        
        try:
            atm_index = list(strikes).index(atm)
            
            start = max(0, atm_index - window)
            end = min(len(strikes), atm_index + window + 1)
            
            return strikes[start:end]
        except ValueError:
            print(f"   ⚠️ ATM strike {atm} not found in strikes list")
            return []

    # ---------------------------------------------------
    # GET TOKENS FOR STRIKE WINDOW
    # ---------------------------------------------------
    
    def get_tokens(self, symbol, spot, window=5):
        """
        Get instrument tokens for strikes around ATM
        """
        chain = self.get_option_chain(symbol)
        
        if chain.empty or 'instrument_token' not in chain.columns:
            return []
        
        strikes = self.get_strike_window(symbol, spot, window)
        
        if not strikes:
            return []
        
        filtered = chain[chain['strike'].isin(strikes)]
        
        tokens = filtered['instrument_token'].dropna().unique().tolist()
        
        return tokens

    # ---------------------------------------------------
    # GET SPECIFIC OPTION TOKEN
    # ---------------------------------------------------
    
    def get_option_token(self, symbol, strike, option_type='CE', expiry=None):
        """
        Get token for specific option
        option_type: 'CE' or 'PE'
        """
        if expiry is None:
            expiry = self.get_nearest_expiry(symbol)
        
        if expiry is None:
            return None
        
        master = self.get_master(symbol)
        if master is None or master.empty:
            return None
        
        # Filter for symbol, expiry, strike and option type
        filtered = master[
            (master['symbol'] == symbol) &
            (master['expiry'] == expiry) &
            (abs(master['strike'] - float(strike)) < 0.1)  # Allow small float difference
        ]
        
        # Filter by option type if column exists
        if 'instrument_type' in filtered.columns:
            type_filter = option_type.upper()
            filtered = filtered[filtered['instrument_type'].str.contains(type_filter, na=False)]
        
        if filtered.empty:
            return None
        
        # Get first token
        token = filtered.iloc[0]['instrument_token']
        return token

    # ---------------------------------------------------
    # GET FUTURE TOKEN
    # ---------------------------------------------------
    
    def get_future_token(self, symbol, expiry=None):
        """Get token for future contract"""
        if expiry is None:
            expiry = self.get_nearest_expiry(symbol)
        
        if expiry is None:
            return None
        
        master = self.get_master(symbol)
        if master is None or master.empty:
            return None
        
        # Filter for symbol and expiry
        filtered = master[
            (master['symbol'] == symbol) &
            (master['expiry'] == expiry)
        ]
        
        # Filter for futures only (if instrument_type column exists)
        if 'instrument_type' in filtered.columns:
            filtered = filtered[filtered['instrument_type'].str.contains('FUT', na=False)]
        
        if filtered.empty:
            return None
        
        token = filtered.iloc[0]['instrument_token']
        return token

    # ---------------------------------------------------
    # GET ALL STRIKES FOR SYMBOL
    # ---------------------------------------------------
    
    def get_all_strikes(self, symbol):
        """Get all available strikes for symbol"""
        chain = self.get_option_chain(symbol)
        
        if chain.empty or 'strike' not in chain.columns:
            return []
        
        strikes = sorted(chain['strike'].dropna().unique())
        return strikes

    # ---------------------------------------------------
    # GET COLUMN MAPPINGS (for debugging)
    # ---------------------------------------------------
    
    def get_column_mappings(self):
        """Return detected column mappings"""
        return self.column_mappings

    # ---------------------------------------------------
    # GET MASTER INFO (for debugging)
    # ---------------------------------------------------
    
    def get_master_info(self):
        """Return summary info about loaded masters"""
        info = {
            'nse_loaded': self.nse_master is not None and not self.nse_master.empty,
            'mcx_loaded': self.mcx_master is not None and not self.mcx_master.empty,
            'nse_rows': len(self.nse_master) if self.nse_master is not None else 0,
            'mcx_rows': len(self.mcx_master) if self.mcx_master is not None else 0,
            'nse_columns': list(self.nse_master.columns) if self.nse_master is not None else [],
            'mcx_columns': list(self.mcx_master.columns) if self.mcx_master is not None else [],
            'expiry_cache': self.expiry_cache,
            'column_mappings': self.column_mappings
        }
        return info

    # ---------------------------------------------------
    # FORCE REFRESH CACHE
    # ---------------------------------------------------
    
    def refresh_cache(self):
        """Force refresh of expiry cache"""
        self.expiry_cache = {}
        print("🧹 Expiry cache cleared")


# ======================================================================
# 🔥 TEST FUNCTION
# ======================================================================
def main():
    """Test the instrument resolver"""
    print("=" * 70)
    print("🔧 TESTING INSTRUMENT MASTER RESOLVER")
    print("=" * 70)
    
    # Get current directory
    current_dir = Path(__file__).parent
    instrument_path = current_dir / "data" / "instruments"
    
    print(f"📁 Instrument path: {instrument_path}")
    
    # Check if directory exists
    if not instrument_path.exists():
        print(f"⚠️ Creating instrument directory: {instrument_path}")
        instrument_path.mkdir(parents=True, exist_ok=True)
    else:
        print(f"✅ Instrument directory exists")
    
    # Initialize resolver
    resolver = InstrumentMasterResolver(instrument_path)
    
    # Show column mappings
    print("\n📊 Column Mappings:")
    mappings = resolver.get_column_mappings()
    for market, cols in mappings.items():
        print(f"   {market.upper()}: {cols}")
    
    # Test NIFTY
    print("\n" + "-" * 50)
    print("📊 TESTING NIFTY")
    print("-" * 50)
    
    expiry = resolver.get_nearest_expiry("NIFTY")
    print(f"Nearest expiry: {expiry}")
    
    # Test all strikes
    all_strikes = resolver.get_all_strikes("NIFTY")
    print(f"Total strikes available: {len(all_strikes)}")
    
    # Test ATM strike with numpy
    spot = 23380  # Example NIFTY spot
    atm = resolver.get_atm_strike("NIFTY", spot)
    print(f"ATM strike @ spot {spot}: {atm}")
    
    # Test strike window
    window = resolver.get_strike_window("NIFTY", spot, window=3)
    print(f"Strike window (±3): {window}")
    
    # Test tokens
    tokens = resolver.get_tokens("NIFTY", spot, window=2)
    print(f"Tokens for ±2 strikes: {len(tokens)} tokens found")
    
    # Test GOLD
    print("\n" + "-" * 50)
    print("🥇 TESTING GOLD")
    print("-" * 50)
    
    expiry = resolver.get_nearest_expiry("GOLD")
    print(f"Nearest expiry: {expiry}")
    
    # Test all strikes
    all_strikes = resolver.get_all_strikes("GOLD")
    print(f"Total strikes available: {len(all_strikes)}")
    
    # Test ATM strike with numpy
    spot = 71500  # Example GOLD spot
    atm = resolver.get_atm_strike("GOLD", spot)
    print(f"ATM strike @ spot {spot}: {atm}")
    
    # Test strike window
    window = resolver.get_strike_window("GOLD", spot, window=2)
    print(f"Strike window (±2): {window}")
    
    # Show master info
    print("\n" + "-" * 50)
    print("📊 MASTER INFO")
    print("-" * 50)
    info = resolver.get_master_info()
    print(f"NSE loaded: {info['nse_loaded']} ({info['nse_rows']} rows)")
    print(f"MCX loaded: {info['mcx_loaded']} ({info['mcx_rows']} rows)")
    print(f"Expiry cache: {info['expiry_cache']}")
    
    print("\n✅ Test complete!")


if __name__ == "__main__":
    main()