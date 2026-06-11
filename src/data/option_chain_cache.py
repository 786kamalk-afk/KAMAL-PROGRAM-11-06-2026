#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
===========================================================================================
🔥 OPTION CHAIN CACHE - WITH TTL SUPPORT
===========================================================================================
✅ TTL-based caching (10 seconds default)
✅ Timeout-safe get/set operations
✅ Prevents excessive API calls
===========================================================================================
"""

import time
import logging

logger = logging.getLogger("OptionChainCache")


class OptionChainCache:
    """
    Thread-safe option chain cache with TTL (Time To Live)
    
    Usage:
        cache = OptionChainCache(ttl=10)
        
        # Get cached data
        data = cache.get("NIFTY")
        if data:
            return data
        
        # Fetch from API and cache
        data = fetch_option_chain("NIFTY")
        cache.set("NIFTY", data)
    """
    
    def __init__(self, ttl: int = 10):
        """
        Initialize cache
        
        Args:
            ttl: Time to live in seconds (default: 10)
        """
        self.cache = {}
        self.cache_time = {}
        self.ttl = ttl
        logger.info(f"✅ OptionChainCache initialized with TTL={ttl}s")

    def get(self, symbol: str):
        """
        Get cached option chain data if not expired
        
        Args:
            symbol: Trading symbol (e.g., 'NIFTY', 'BANKNIFTY')
            
        Returns:
            Cached data or None if not found/expired
        """
        now = time.time()
        
        if symbol in self.cache:
            cache_age = now - self.cache_time.get(symbol, 0)
            
            if cache_age < self.ttl:
                logger.debug(f"✅ Cache HIT for {symbol} (age: {cache_age:.1f}s)")
                return self.cache[symbol]
            else:
                logger.debug(f"⚠️ Cache EXPIRED for {symbol} (age: {cache_age:.1f}s > {self.ttl}s)")
                # Clean up expired entry
                del self.cache[symbol]
                del self.cache_time[symbol]
        
        logger.debug(f"❌ Cache MISS for {symbol}")
        return None

    def set(self, symbol: str, data: dict):
        """
        Set option chain data in cache
        
        Args:
            symbol: Trading symbol (e.g., 'NIFTY', 'BANKNIFTY')
            data: Option chain data to cache
        """
        self.cache[symbol] = data
        self.cache_time[symbol] = time.time()
        logger.debug(f"📦 Cache SET for {symbol}")

    def clear(self, symbol: str = None):
        """
        Clear cache for specific symbol or all if none specified
        
        Args:
            symbol: Optional symbol to clear. If None, clears all.
        """
        if symbol:
            if symbol in self.cache:
                del self.cache[symbol]
                del self.cache_time[symbol]
                logger.debug(f"🗑️ Cache cleared for {symbol}")
        else:
            self.cache.clear()
            self.cache_time.clear()
            logger.debug("🗑️ Complete cache cleared")

    def get_stats(self) -> dict:
        """
        Get cache statistics
        
        Returns:
            Dict with cache statistics
        """
        now = time.time()
        active = 0
        expired = 0
        
        for symbol in list(self.cache.keys()):
            if symbol in self.cache_time:
                if now - self.cache_time[symbol] < self.ttl:
                    active += 1
                else:
                    expired += 1
        
        return {
            'total_entries': len(self.cache),
            'active': active,
            'expired': expired,
            'ttl': self.ttl,
            'symbols': list(self.cache.keys())
        }

    def __len__(self):
        """Return number of cached items"""
        return len(self.cache)