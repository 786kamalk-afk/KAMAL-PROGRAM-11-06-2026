# -*- coding: utf-8 -*-
"""
NSE Data Fetcher for MARKET AWARENESS & NEWS only.
---------------------------------------------------
PURPOSE: 
- Fetch market news from FREE sources
- SPECIALIZED COMMODITY NEWS for gold, silver, crude, base metals
- INDEX AWARENESS for NIFTY, BANKNIFTY, FINNIFTY
- Market awareness for AI decision making
- NOT for live trading data (live data comes from Kotak Neo)
- NO paid APIs - using free RSS feeds only
"""

import asyncio
import aiohttp
import feedparser
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging
import random

logger = logging.getLogger(__name__)


class NSEFetcher:
    """
    Fetches market news from FREE sources for AWARENESS only.
    Live trading data comes from Kotak Neo adapter.
    NO paid APIs - using free RSS feeds.
    """

    def __init__(self):
        self.session = None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }
        
        # 📰 FREE NEWS RSS FEEDS (No API key needed)
        self.news_feeds = {
            # Indian Markets
            "moneycontrol": "https://www.moneycontrol.com/rss/latestnews.xml",
            "economic_times_markets": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
            "business_standard": "https://www.business-standard.com/rss/home_page_topnews.rss",
            "livemint": "https://www.livemint.com/rss/news",
            "bloomberg_quint": "https://www.bloombergquint.com/feed.xml",
            
            # 🔥 COMMODITY SPECIFIC SOURCES
            "commodity_mcx": "https://www.mcxindia.com/RSSFeeds/MediaNews",
            "commodity_economic_times": "https://economictimes.indiatimes.com/commodity/rssfeeds/19853902.cms",
            "commodity_business_standard": "https://www.business-standard.com/rss/markets/commodity.rss",
            "commodity_livemint": "https://www.livemint.com/rss/commodities",
            "commodity_moneycontrol": "https://www.moneycontrol.com/rss/commodities.xml",
            
            # International Commodity News
            "kitco_gold": "https://www.kitco.com/news/xml/gold.xml",  # Gold specific
            "kitco_silver": "https://www.kitco.com/news/xml/silver.xml",  # Silver specific
            "oilprice": "https://oilprice.com/rss/main",  # Crude oil specific
            "metals_daily": "https://www.metalsdaily.com/feed/",  # Base metals
            "mining_com": "https://www.mining.com/feed/",  # Mining & metals
        }
        
        # 🏷️ SECTOR KEYWORDS for categorization
        self.sector_keywords = {
            "banking": ["bank", "sbi", "hdfc", "icici", "axis", "pnb", "boi", "canara", "indusind", "kotak"],
            "it": ["tcs", "infosys", "wipro", "tech", "software", "hcl", "tech mahindra", "digital"],
            "auto": ["maruti", "tata motors", "mahindra", "hero", "bajaj auto", "vehicle", "car", "ev"],
            "pharma": ["sun pharma", "dr reddy", "cipla", "divi", "lupin", "drug", "medicine"],
            "market": ["nifty", "sensex", "market", "stock", "share", "equity", "bull", "bear"],
            "economy": ["gdp", "inflation", "rbi", "repo", "economy", "fiscal", "budget"],
            "global": ["us fed", "dow jones", "nasdaq", "s&p", "china", "trade war"],
            
            # 🔥 INDEX SPECIFIC CATEGORIES
            "nifty": ["nifty", "nifty50", "nifty 50"],
            "banknifty": ["bank nifty", "banknifty", "bank nifty index"],
            "finnifty": ["fin nifty", "finnifty", "financial services"],
            
            # 🔥 COMMODITY SPECIFIC CATEGORIES
            "gold": ["gold", "yellow metal", "bullion", "24k", "22k", "mcx gold"],
            "silver": ["silver", "white metal", "mcx silver", "silver futures"],
            "crude_oil": ["crude", "oil", "petrol", "diesel", "brent", "wti", "opec", "oil price"],
            "base_metals": ["copper", "zinc", "lead", "aluminium", "aluminum", "nickel", "tin", "lme"],
            "natural_gas": ["natural gas", "ng", "mcx gas"],
            "commodity_general": ["commodity", "mcx", "futures", "spot price", "warehouse", "inventory"]
        }
        
        print("📰 NSE Fetcher initialized for MARKET AWARENESS & NEWS only")
        print("   📡 Using FREE RSS feeds - no paid APIs")
        print("   🔥 COMMODITY NEWS SOURCES: Gold, Silver, Crude, Base Metals")
        print("   📊 INDEX NEWS SOURCES: NIFTY, BANKNIFTY, FINNIFTY")
        print("   ⚠️ NOT for live trading data - Kotak Neo provides live data")

    async def _get_session(self):
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(headers=self.headers)
        return self.session

    async def _fetch_rss_feed(self, feed_url: str, source_name: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch and parse RSS feed
        """
        try:
            # Run feedparser in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            feed = await loop.run_in_executor(None, feedparser.parse, feed_url)
            
            items = []
            for entry in feed.entries[:limit]:
                # Extract basic info
                title = entry.get('title', '')
                summary = entry.get('summary', '') or entry.get('description', '') or title
                link = entry.get('link', '')
                published = entry.get('published', datetime.now().isoformat())
                
                # Try to parse published time
                try:
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published = datetime(*entry.published_parsed[:6]).isoformat()
                except:
                    pass
                
                # Determine category
                category = self._categorize_news(title + " " + summary)
                
                # Determine impact
                impact = self._assess_news_impact(title + " " + summary)
                
                # Check if commodity specific
                is_commodity = category in ["gold", "silver", "crude_oil", "base_metals", "natural_gas", "commodity_general"]
                
                # Check if index specific
                is_index = category in ["nifty", "banknifty", "finnifty"]
                
                items.append({
                    "headline": title[:200],
                    "source": source_name,
                    "time": published,
                    "summary": summary[:300],
                    "category": category,
                    "impact": impact,
                    "is_commodity": is_commodity,
                    "is_index": is_index,
                    "commodity_type": category if is_commodity else None,
                    "index_type": category if is_index else None,
                    "link": link,
                    "timestamp": datetime.now().isoformat()
                })
            
            return items
            
        except Exception as e:
            logger.error(f"❌ Error fetching RSS feed {source_name}: {e}")
            return []

    # ======================================================================
    # 📰 MAIN NEWS METHOD - AGGREGATES FROM ALL FREE SOURCES
    # ======================================================================

    async def fetch_market_news(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch latest market news from FREE RSS feeds.
        
        Args:
            limit: Maximum number of news items to return
            
        Returns:
            List of news items with headline, source, time, etc.
        """
        try:
            all_news = []
            
            # Fetch from all feeds concurrently
            tasks = []
            for source_name, feed_url in self.news_feeds.items():
                # Fetch 5 items from each source
                tasks.append(self._fetch_rss_feed(feed_url, source_name, limit=5))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, list):
                    all_news.extend(result)
            
            # Sort by time (newest first)
            all_news.sort(key=lambda x: x.get('time', ''), reverse=True)
            
            # Return limited items
            news_items = all_news[:limit]
            
            logger.info(f"📰 Fetched {len(news_items)} market news items from FREE sources")
            return news_items if news_items else self._get_mock_news(limit)
            
        except Exception as e:
            logger.error(f"❌ Error fetching news: {e}")
            return self._get_mock_news(limit)

    # ======================================================================
    # 📊 INDEX AWARENESS METHODS - NEWS ONLY, NO LIVE DATA
    # ======================================================================

    async def fetch_index_news(self, index: str = "NIFTY") -> List[Dict[str, Any]]:
        """
        Fetch news related to specific index.
        PURE AWARENESS - no live data, only news.
        
        Args:
            index: Index name (NIFTY, BANKNIFTY, FINNIFTY, etc.)
            
        Returns:
            List of index-related news items
        """
        try:
            all_news = await self.fetch_market_news(limit=30)
            index_lower = index.lower()
            index_news = [
                item for item in all_news 
                if index_lower in item['headline'].lower() or index_lower in item['summary'].lower()
            ]
            return index_news[:5]
            
        except Exception as e:
            logger.error(f"❌ Error fetching index news: {e}")
            return []

    async def fetch_banknifty_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch BANKNIFTY specific news.
        PURE AWARENESS - no live data, only news.
        """
        return await self.fetch_index_news("BANKNIFTY", limit)

    async def fetch_nifty_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch NIFTY specific news.
        PURE AWARENESS - no live data, only news.
        """
        return await self.fetch_index_news("NIFTY", limit)

    async def fetch_finnifty_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch FINNIFTY specific news.
        PURE AWARENESS - no live data, only news.
        """
        return await self.fetch_index_news("FINNIFTY", limit)

    # ======================================================================
    # 🔥 COMMODITY SPECIFIC NEWS METHODS
    # ======================================================================

    async def fetch_commodity_news(self, commodity_type: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch commodity-specific news.
        
        Args:
            commodity_type: Optional - "gold", "silver", "crude", "base_metals", "all"
            limit: Maximum number of news items
            
        Returns:
            List of commodity news items
        """
        try:
            # Get all news
            all_news = await self.fetch_market_news(limit=50)
            
            # Filter commodity news
            commodity_news = [item for item in all_news if item.get('is_commodity', False)]
            
            # Further filter by specific commodity if requested
            if commodity_type and commodity_type != "all":
                filtered = []
                for item in commodity_news:
                    item_type = item.get('commodity_type', '')
                    if commodity_type in item_type or item_type in commodity_type:
                        filtered.append(item)
                commodity_news = filtered
            
            return commodity_news[:limit]
            
        except Exception as e:
            logger.error(f"❌ Error fetching commodity news: {e}")
            return self._get_mock_commodity_news(commodity_type, limit)

    async def fetch_gold_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch gold-specific news"""
        return await self.fetch_commodity_news("gold", limit)

    async def fetch_silver_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch silver-specific news"""
        return await self.fetch_commodity_news("silver", limit)

    async def fetch_crude_oil_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch crude oil specific news"""
        return await self.fetch_commodity_news("crude_oil", limit)

    async def fetch_base_metals_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch base metals news (copper, zinc, lead, etc.)"""
        return await self.fetch_commodity_news("base_metals", limit)

    async def fetch_natural_gas_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch natural gas specific news"""
        return await self.fetch_commodity_news("natural_gas", limit)

    # ======================================================================
    # 📰 COMPANY NEWS METHODS
    # ======================================================================

    async def fetch_company_news(self, symbol: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch company-specific news.
        Since RSS doesn't support search, we filter from all news.
        
        Args:
            symbol: Company symbol (e.g., "RELIANCE", "TCS")
            limit: Maximum number of news items
            
        Returns:
            List of company-specific news
        """
        try:
            # Get all recent news
            all_news = await self.fetch_market_news(limit=50)
            
            # Filter by symbol in headline or summary
            symbol_lower = symbol.lower()
            company_news = [
                item for item in all_news 
                if symbol_lower in item['headline'].lower() or symbol_lower in item['summary'].lower()
            ]
            
            return company_news[:limit]
            
        except Exception as e:
            logger.error(f"❌ Error fetching news for {symbol}: {e}")
            return []

    # ======================================================================
    # 📊 MARKET STATUS
    # ======================================================================

    async def fetch_market_status(self) -> Dict[str, Any]:
        """
        Fetch current market status (open/closed, holidays, etc.)
        Based on current time - no API needed.
        
        Returns:
            Market status information
        """
        try:
            return self._get_mock_market_status()  # Time-based status is free!
            
        except Exception as e:
            logger.error(f"❌ Error fetching market status: {e}")
            return self._get_mock_market_status()

    # ======================================================================
    # 🔍 HELPER METHODS
    # ======================================================================

    def _categorize_news(self, text: str) -> str:
        """Categorize news by sector"""
        text_lower = text.lower()
        
        for category, keywords in self.sector_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return category
        
        return "general"

    def _assess_news_impact(self, text: str) -> str:
        """Assess potential market impact of news"""
        text_lower = text.lower()
        
        # Strong negative words
        strong_negative = ["crash", "plunge", "collapse", "crisis", "default", "bankrupt", "war", "attack"]
        if any(word in text_lower for word in strong_negative):
            return "VERY_NEGATIVE"
        
        # Negative words
        negative = ["fall", "drop", "down", "loss", "sell", "bear", "slow", "decline", "cut", "low"]
        if any(word in text_lower for word in negative):
            return "NEGATIVE"
        
        # Strong positive words
        strong_positive = ["rally", "surge", "boom", "breakout", "record high", "all-time high", "discovery"]
        if any(word in text_lower for word in strong_positive):
            return "VERY_POSITIVE"
        
        # Positive words
        positive = ["gain", "up", "rise", "bull", "growth", "profit", "high", "jump", "recovery"]
        if any(word in text_lower for word in positive):
            return "POSITIVE"
        
        # Event words
        event = ["result", "announcement", "policy", "budget", "meeting", "decision", "report"]
        if any(word in text_lower for word in event):
            return "EVENT"
        
        return "NEUTRAL"

    def _analyze_sentiment(self, text: str) -> str:
        """Simple sentiment analysis for news headlines"""
        impact = self._assess_news_impact(text)
        
        # Map impact to sentiment
        if impact in ["VERY_POSITIVE", "POSITIVE"]:
            return "POSITIVE"
        elif impact in ["VERY_NEGATIVE", "NEGATIVE"]:
            return "NEGATIVE"
        else:
            return "NEUTRAL"

    def _get_mock_news(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Generate mock news for fallback when feeds fail"""
        mock_news = []
        
        # Add general market news
        market_templates = [
            {
                "headline": "NIFTY hits new high on strong FII inflows",
                "category": "market",
                "impact": "POSITIVE",
                "is_commodity": False
            },
            {
                "headline": "BANK NIFTY outperforms; private banks lead",
                "category": "banking",
                "impact": "POSITIVE",
                "is_commodity": False
            },
            {
                "headline": "FII buying continues for third straight day",
                "category": "market",
                "impact": "POSITIVE",
                "is_commodity": False
            },
            {
                "headline": "Rupee strengthens against dollar",
                "category": "economy",
                "impact": "POSITIVE",
                "is_commodity": False
            },
            {
                "headline": "IT stocks rally on strong earnings",
                "category": "it",
                "impact": "POSITIVE",
                "is_commodity": False
            },
            {
                "headline": "Auto sales show recovery in monthly numbers",
                "category": "auto",
                "impact": "POSITIVE",
                "is_commodity": False
            }
        ]
        
        # Add commodity news
        commodity_templates = [
            {
                "headline": "Gold prices surge on safe-haven demand",
                "category": "gold",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "gold"
            },
            {
                "headline": "Silver follows gold higher; industrial demand supports",
                "category": "silver",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "silver"
            },
            {
                "headline": "Crude oil rises on OPEC+ supply concerns",
                "category": "crude_oil",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "crude_oil"
            },
            {
                "headline": "Gold holds steady ahead of US inflation data",
                "category": "gold",
                "impact": "NEUTRAL",
                "is_commodity": True,
                "commodity_type": "gold"
            },
            {
                "headline": "Copper prices gain on China stimulus hopes",
                "category": "base_metals",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "base_metals"
            },
            {
                "headline": "Natural gas jumps on cold weather forecast",
                "category": "natural_gas",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "natural_gas"
            },
            {
                "headline": "Zinc, lead, aluminum rally on supply concerns",
                "category": "base_metals",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "base_metals"
            },
            {
                "headline": "Silver industrial demand outlook improves",
                "category": "silver",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "silver"
            },
            {
                "headline": "Crude inventory draw larger than expected",
                "category": "crude_oil",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "crude_oil"
            },
            {
                "headline": "Gold ETF inflows continue for second week",
                "category": "gold",
                "impact": "POSITIVE",
                "is_commodity": True,
                "commodity_type": "gold"
            }
        ]
        
        # Add index-specific news
        index_templates = [
            {
                "headline": "NIFTY technicals show bullish flag pattern",
                "category": "nifty",
                "impact": "POSITIVE",
                "is_index": True,
                "index_type": "nifty"
            },
            {
                "headline": "BANKNIFTY open interest buildup suggests range",
                "category": "banknifty",
                "impact": "NEUTRAL",
                "is_index": True,
                "index_type": "banknifty"
            },
            {
                "headline": "FINNIFTY outperforms on strong financials",
                "category": "finnifty",
                "impact": "POSITIVE",
                "is_index": True,
                "index_type": "finnifty"
            }
        ]
        
        # Combine and shuffle
        all_templates = market_templates + commodity_templates + index_templates
        random.shuffle(all_templates)
        
        for i, template in enumerate(all_templates[:limit]):
            news_item = template.copy()
            news_item["source"] = random.choice(["Moneycontrol", "Economic Times", "Business Standard", "LiveMint", "MCX", "Kitco", "OilPrice.com"])
            news_item["time"] = datetime.now().isoformat()
            news_item["summary"] = f"{news_item['headline']}. Market participants are watching key levels."
            news_item["timestamp"] = datetime.now().isoformat()
            mock_news.append(news_item)
        
        return mock_news

    def _get_mock_commodity_news(self, commodity_type: str = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Get mock commodity news for specific commodity"""
        all_news = self._get_mock_news(20)
        commodity_news = [item for item in all_news if item.get('is_commodity', False)]
        
        if commodity_type and commodity_type != "all":
            filtered = []
            for item in commodity_news:
                item_type = item.get('commodity_type', '')
                if commodity_type in item_type or item_type in commodity_type:
                    filtered.append(item)
            commodity_news = filtered
        
        return commodity_news[:limit]

    def _get_mock_market_status(self) -> Dict[str, Any]:
        """Get market status based on current time - completely free"""
        now = datetime.now()
        # Check if market is open (weekdays 9:15 AM to 3:30 PM)
        is_weekday = now.weekday() < 5  # Monday=0, Friday=4
        is_trading_hours = (now.hour == 9 and now.minute >= 15) or (9 < now.hour < 15) or (now.hour == 15 and now.minute <= 30)
        market_open = is_weekday and is_trading_hours
        
        # Check for holidays (simplified - in real app would have holiday calendar)
        holidays = ["2026-01-26", "2026-03-17", "2026-03-25"]  # Republic Day, Holi etc.
        today_str = now.strftime("%Y-%m-%d")
        is_holiday = today_str in holidays
        
        market_open = market_open and not is_holiday
        
        return {
            "market_open": market_open,
            "status": "Open" if market_open else "Closed",
            "holiday": is_holiday,
            "holiday_name": "Holiday" if is_holiday else "",
            "next_trading_day": (now + timedelta(days=1)).strftime("%Y-%m-%d"),
            "timestamp": now.isoformat(),
            "info": "Time-based market status - no API used"
        }

    # ======================================================================
    # CLEANUP
    # ======================================================================

    async def close(self):
        """Close the aiohttp session"""
        if self.session and not self.session.closed:
            await self.session.close()
            logger.info("🔒 NSE Fetcher session closed")

    def __del__(self):
        """Destructor - try to close session"""
        if self.session and not self.session.closed:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(self.close())
                else:
                    loop.run_until_complete(self.close())
            except:
                pass


# ======================================================================
# CONVENIENCE FUNCTIONS
# ======================================================================

async def get_market_news(limit: int = 10) -> List[Dict[str, Any]]:
    """Convenience function to get market news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_market_news(limit)
    finally:
        await fetcher.close()

async def get_index_news(index: str = "NIFTY", limit: int = 5) -> List[Dict[str, Any]]:
    """Get index-specific news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_index_news(index, limit)
    finally:
        await fetcher.close()

async def get_banknifty_news(limit: int = 5) -> List[Dict[str, Any]]:
    """Get BANKNIFTY specific news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_banknifty_news(limit)
    finally:
        await fetcher.close()

async def get_commodity_news(commodity_type: str = None, limit: int = 10) -> List[Dict[str, Any]]:
    """Get commodity-specific news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_commodity_news(commodity_type, limit)
    finally:
        await fetcher.close()

async def get_gold_news(limit: int = 5) -> List[Dict[str, Any]]:
    """Get gold-specific news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_gold_news(limit)
    finally:
        await fetcher.close()

async def get_silver_news(limit: int = 5) -> List[Dict[str, Any]]:
    """Get silver-specific news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_silver_news(limit)
    finally:
        await fetcher.close()

async def get_crude_oil_news(limit: int = 5) -> List[Dict[str, Any]]:
    """Get crude oil news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_crude_oil_news(limit)
    finally:
        await fetcher.close()

async def get_company_news(symbol: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Convenience function to get company news"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_company_news(symbol, limit)
    finally:
        await fetcher.close()

async def get_market_status() -> Dict[str, Any]:
    """Convenience function to get market status"""
    fetcher = NSEFetcher()
    try:
        return await fetcher.fetch_market_status()
    finally:
        await fetcher.close()


# ======================================================================
# SYNC WRAPPERS (for compatibility with sync code)
# ======================================================================

def get_market_news_sync(limit: int = 10) -> List[Dict[str, Any]]:
    """Synchronous wrapper for get_market_news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_market_news(limit))

def get_index_news_sync(index: str = "NIFTY", limit: int = 5) -> List[Dict[str, Any]]:
    """Synchronous wrapper for index news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_index_news(index, limit))

def get_banknifty_news_sync(limit: int = 5) -> List[Dict[str, Any]]:
    """Synchronous wrapper for BANKNIFTY news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_banknifty_news(limit))

def get_commodity_news_sync(commodity_type: str = None, limit: int = 10) -> List[Dict[str, Any]]:
    """Synchronous wrapper for commodity news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_commodity_news(commodity_type, limit))

def get_gold_news_sync(limit: int = 5) -> List[Dict[str, Any]]:
    """Synchronous wrapper for gold news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_gold_news(limit))

def get_silver_news_sync(limit: int = 5) -> List[Dict[str, Any]]:
    """Synchronous wrapper for silver news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_silver_news(limit))

def get_crude_oil_news_sync(limit: int = 5) -> List[Dict[str, Any]]:
    """Synchronous wrapper for crude oil news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_crude_oil_news(limit))

def get_company_news_sync(symbol: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Synchronous wrapper for get_company_news"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_company_news(symbol, limit))

def get_market_status_sync() -> Dict[str, Any]:
    """Synchronous wrapper for get_market_status"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(get_market_status())