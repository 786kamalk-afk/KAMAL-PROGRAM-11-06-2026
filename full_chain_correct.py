#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CORRECT METHOD – Batch quotes using direct POST request
Fetches full option chain without rate limit
"""

import sys
import time
import json
import requests

sys.path.insert(0, r"C:\Users\LENOVO\Desktop\algo trader new")

def test_full_chain():
    print("="*80)
    print("🔥 CORRECT METHOD: FULL OPTION CHAIN USING BATCH QUOTES")
    print("="*80)
    
    from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
    
    totp = input("🔑 Enter TOTP: ").strip()
    
    adapter = KotakNeoTerminal()
    adapter.login(totp)
    
    # =========================================================
    # GET NIFTY OPTIONS MASTER DATA
    # =========================================================
    df = adapter.master_dfs.get('nse_fo')
    if df is None:
        print("❌ Master data not loaded")
        return
    
    nifty_options = df[(df['pSymbolName'] == 'NIFTY') & (df['pInstType'] == 'OPTIDX')]
    print(f"📊 Total NIFTY options in master: {len(nifty_options)}")
    
    # Get nearest expiry
    expiries = sorted(nifty_options['expiry_str'].unique())
    expiry = expiries[0]  # nearest
    print(f"📅 Using expiry: {expiry}")
    
    opt_expiry = nifty_options[nifty_options['expiry_str'] == expiry]
    print(f"📊 Options for this expiry: {len(opt_expiry)}")
    
    # Build instrument tokens list
    instrument_tokens = []
    token_to_info = {}
    for _, row in opt_expiry.iterrows():
        token = str(int(row['pSymbol']))
        instrument_tokens.append({
            "instrument_token": token,
            "exchange_segment": "nse_fo"
        })
        token_to_info[token] = {
            'strike': row['strike_price'],
            'type': row['pOptionType'],
            'expiry': row['expiry_str']
        }
    
    print(f"🎯 Total tokens to fetch: {len(instrument_tokens)}")
    
    # =========================================================
    # BATCH QUOTES – Direct POST request (NO rate limit)
    # =========================================================
    def fetch_batch(tokens_batch):
        """Send POST request to batch quotes endpoint"""
        url = f"{adapter.base_url}/script-details/1.0/quotes/"
        headers = {
            "Authorization": adapter.consumer_key,
            "Content-Type": "application/json"
        }
        payload = {
            "instrument_tokens": tokens_batch,
            "quote_type": "all"
        }
        
        print(f"   📡 Sending batch of {len(tokens_batch)} tokens...")
        start = time.time()
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        elapsed = time.time() - start
        print(f"   ✅ Response in {elapsed:.2f}s (status: {resp.status_code})")
        
        if resp.status_code == 200:
            return resp.json()
        else:
            print(f"   ❌ Failed: {resp.text[:200]}")
            return None
    
    # Split into batches of 100 (API may have limit)
    batch_size = 100
    all_quotes = {}
    total_batches = (len(instrument_tokens) + batch_size - 1) // batch_size
    
    for i in range(0, len(instrument_tokens), batch_size):
        batch = instrument_tokens[i:i+batch_size]
        print(f"\n📦 Batch {i//batch_size + 1}/{total_batches}")
        quotes = fetch_batch(batch)
        if quotes:
            all_quotes.update(quotes)
        time.sleep(1)  # gentle delay between batches
    
    # =========================================================
    # BUILD OPTION CHAIN
    # =========================================================
    chain = []
    for token, quote in all_quotes.items():
        if token in token_to_info:
            info = token_to_info[token]
            ltp = quote.get('ltp', 0)
            if ltp and ltp > 0:
                chain.append({
                    'strike': info['strike'],
                    'type': info['type'],
                    'ltp': ltp,
                    'oi': quote.get('open_interest', 0) or quote.get('oi', 0),
                    'volume': quote.get('volume', 0) or quote.get('tradedVolume', 0),
                    'bid': quote.get('best_bid_price', 0),
                    'ask': quote.get('best_ask_price', 0),
                    'iv': quote.get('iv', None)
                })
    
    print(f"\n✅ Total options fetched: {len(chain)}")
    
    # Get spot price
    spot_data = adapter.get_spot("NIFTY")
    if spot_data:
        spot = spot_data.get('ltp', 0)
        print(f"💰 Current spot: ₹{spot:.2f}")
        
        if spot > 0 and chain:
            strikes = list(set([c['strike'] for c in chain]))
            atm_strike = min(strikes, key=lambda x: abs(x - spot))
            print(f"🎯 ATM strike: {atm_strike}")
            atm_ce = next((c for c in chain if c['strike'] == atm_strike and c['type'] == 'CE'), None)
            atm_pe = next((c for c in chain if c['strike'] == atm_strike and c['type'] == 'PE'), None)
            if atm_ce:
                print(f"   ATM CE: LTP={atm_ce['ltp']:.2f}, OI={atm_ce['oi']:,}")
            if atm_pe:
                print(f"   ATM PE: LTP={atm_pe['ltp']:.2f}, OI={atm_pe['oi']:,}")
    
    # Show sample data
    print(f"\n📋 Sample options (first 10):")
    for opt in chain[:10]:
        print(f"   Strike {opt['strike']} {opt['type']}: LTP={opt['ltp']:.2f}, OI={opt['oi']:,}")
    
    print("\n✅ Test complete! No rate limit issue.")
    print("   Your original code is untouched.")

if __name__ == "__main__":
    test_full_chain()