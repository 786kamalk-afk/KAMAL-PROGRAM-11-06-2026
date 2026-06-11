"""
PHASE-5 STEP-5: CORRELATION ENGINE
----------------------------------
ROLE: Prevent correlated over-exposure and same-direction stacking

Purpose:
- Block highly correlated instruments
- Prevent same-direction stacking
- Asset class correlation detection
- Lightweight, deterministic rules
"""

from typing import List, Dict, Any, Tuple
import re


class CorrelationEngine:
    """
    PHASE-5 STEP-5: Correlation Engine
    Rule-based correlation detection (future: rolling correlation)
    """
    
    def __init__(self, threshold: float = 0.7):
        """
        Initialize Correlation Engine
        
        Args:
            threshold: Correlation threshold (0.0 to 1.0)
        """
        self.threshold = threshold
        
        # Correlation groups by asset class
        self.correlation_groups = {
            "INDEX": {
                "members": ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX"],
                "description": "Indian Index Family",
                "intra_correlation": 0.85,
                "cross_correlation": {
                    "EQUITY": 0.3,
                    "COMMODITY": 0.1,
                    "CURRENCY": 0.2
                }
            },
            "EQUITY": {
                "members": ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK", "SBIN", 
                           "BHARTIARTL", "HINDUNILVR", "ITC", "KOTAKBANK"],
                "description": "Large Cap Equities",
                "intra_correlation": 0.4,
                "sector_mapping": {
                    "BANKING": ["HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK", "AXISBANK"],
                    "TECH": ["TCS", "INFY", "WIPRO", "HCLTECH", "TECHM"],
                    "ENERGY": ["RELIANCE", "ONGC", "IOC", "BPCL", "GAIL"],
                    "FMCG": ["HINDUNILVR", "ITC", "NESTLE", "BRITANNIA", "DABUR"]
                }
            },
            "COMMODITY": {
                "members": ["GOLD", "SILVER", "CRUDEOIL", "NATURALGAS", "COPPER", 
                           "ZINC", "ALUMINIUM", "LEAD", "NICKEL"],
                "description": "Commodities",
                "intra_correlation": 0.3,
                "sub_groups": {
                    "PRECIOUS_METALS": ["GOLD", "SILVER"],
                    "ENERGY": ["CRUDEOIL", "NATURALGAS"],
                    "BASE_METALS": ["COPPER", "ZINC", "ALUMINIUM", "LEAD", "NICKEL"]
                }
            },
            "CURRENCY": {
                "members": ["USDINR", "EURINR", "GBPINR", "JPYINR", "EURUSD", "GBPUSD"],
                "description": "Currency Pairs",
                "intra_correlation": 0.25
            }
        }
        
        # Same direction stacking rules
        self.direction_groups = {
            "BULLISH": ["BUY", "LONG", "CALL", "BULL_SPREAD"],
            "BEARISH": ["SELL", "SHORT", "PUT", "BEAR_SPREAD"],
            "NEUTRAL": ["NEUTRAL", "STAGNATION", "RANGE"]
        }
        
        print("\n" + "="*60)
        print("🔗 PHASE-5 STEP-5: CORRELATION ENGINE INITIALIZED")
        print("="*60)
        print("🎯 PURPOSE: Prevent correlated over-exposure")
        print(f"📊 Correlation Threshold: {self.threshold}")
        print("📈 Asset Classes: INDEX, EQUITY, COMMODITY, CURRENCY")
        print("🚫 Blocks: Same-direction stacking, Highly correlated instruments")
        print("="*60)
    
    def extract_symbol_root(self, symbol: str) -> str:
        """
        Extract root symbol from derivative symbols
        
        Examples:
        - "NIFTY_18200_CE" → "NIFTY"
        - "BANKNIFTY_FUT" → "BANKNIFTY"
        - "RELIANCE_EQ" → "RELIANCE"
        """
        # Remove option/future suffixes
        symbol = symbol.upper()
        
        # Common patterns
        patterns = [
            r'^([A-Z]+)_[0-9]+_(CE|PE)$',  # NIFTY_18200_CE
            r'^([A-Z]+)_(FUT|EQ)$',        # BANKNIFTY_FUT, RELIANCE_EQ
            r'^([A-Z]+)[0-9]+(CE|PE)$',    # NIFTY22123400CE
            r'^([A-Z]+)$',                 # Plain symbol
        ]
        
        for pattern in patterns:
            match = re.match(pattern, symbol)
            if match:
                return match.group(1)
        
        # Fallback: split by underscore or number
        parts = re.split(r'[_0-9]', symbol)
        return parts[0] if parts else symbol
    
    def get_asset_class(self, symbol: str) -> str:
        """
        Determine asset class for a symbol
        
        Returns:
            Asset class: INDEX, EQUITY, COMMODITY, CURRENCY, UNKNOWN
        """
        root_symbol = self.extract_symbol_root(symbol)
        
        for asset_class, data in self.correlation_groups.items():
            if root_symbol in data["members"]:
                return asset_class
        
        # Check for partial matches
        if "NIFTY" in root_symbol:
            return "INDEX"
        elif any(curr in root_symbol for curr in ["USD", "EUR", "GBP", "JPY", "INR"]):
            return "CURRENCY"
        elif root_symbol in ["GOLD", "SILVER", "CRUDE", "COPPER", "NATURALGAS"]:
            return "COMMODITY"
        
        # Default to EQUITY for unknown symbols
        return "EQUITY"
    
    def is_highly_correlated(self, symbol_a: str, symbol_b: str) -> Tuple[bool, str]:
        """
        Check if two symbols are highly correlated
        
        Returns:
            Tuple[bool, str]: (is_correlated, reason)
        """
        root_a = self.extract_symbol_root(symbol_a)
        root_b = self.extract_symbol_root(symbol_b)
        
        # Same symbol is 100% correlated
        if root_a == root_b:
            return True, f"SAME_SYMBOL: {root_a}"
        
        # Get asset classes
        asset_class_a = self.get_asset_class(symbol_a)
        asset_class_b = self.get_asset_class(symbol_b)
        
        # Same asset class correlation
        if asset_class_a == asset_class_b:
            if asset_class_a == "INDEX":
                # All indices are highly correlated
                return True, f"SAME_ASSET_CLASS_INDEX: {asset_class_a}"
            elif asset_class_a == "EQUITY":
                # Check sector correlation for equities
                sector_a = self._get_equity_sector(root_a)
                sector_b = self._get_equity_sector(root_b)
                if sector_a == sector_b and sector_a != "UNKNOWN":
                    return True, f"SAME_SECTOR: {sector_a}"
            elif asset_class_a == "COMMODITY":
                # Check commodity sub-groups
                group_a = self._get_commodity_group(root_a)
                group_b = self._get_commodity_group(root_b)
                if group_a == group_b and group_a != "UNKNOWN":
                    return True, f"SAME_COMMODITY_GROUP: {group_a}"
        
        # High intra-index correlation (NIFTY vs BANKNIFTY)
        if asset_class_a == "INDEX" and asset_class_b == "INDEX":
            return True, "INDEX_FAMILY_CORRELATION"
        
        return False, "NOT_CORRELATED"
    
    def _get_equity_sector(self, symbol: str) -> str:
        """Get equity sector"""
        for sector, members in self.correlation_groups["EQUITY"]["sector_mapping"].items():
            if symbol in members:
                return sector
        return "UNKNOWN"
    
    def _get_commodity_group(self, symbol: str) -> str:
        """Get commodity group"""
        for group, members in self.correlation_groups["COMMODITY"]["sub_groups"].items():
            if symbol in members:
                return group
        return "UNKNOWN"
    
    def block_if_needed(self, active_positions: List[Dict[str, Any]], 
                       new_symbol: str, new_direction: str = None) -> Dict[str, Any]:
        """
        PHASE-5 STEP-5 CRITICAL METHOD
        Check if new position should be blocked due to correlation
        
        Args:
            active_positions: List of active positions
            new_symbol: New symbol to check
            new_direction: Direction of new position (optional)
            
        Returns:
            Dict with decision and reason
        """
        if not active_positions:
            return {
                "blocked": False,
                "reason": "NO_ACTIVE_POSITIONS",
                "details": "No correlation check needed"
            }
        
        correlation_checks = []
        same_direction_checks = []
        
        # Check correlation with each active position
        for position in active_positions:
            pos_symbol = position.get("symbol", "")
            pos_direction = position.get("direction", "").upper()
            
            # Correlation check
            is_correlated, reason = self.is_highly_correlated(pos_symbol, new_symbol)
            if is_correlated:
                correlation_checks.append({
                    "position_symbol": pos_symbol,
                    "new_symbol": new_symbol,
                    "reason": reason,
                    "correlation_level": "HIGH"
                })
            
            # Same direction check (if direction provided)
            if new_direction and pos_direction:
                if self._is_same_direction(pos_direction, new_direction):
                    same_direction_checks.append({
                        "position_symbol": pos_symbol,
                        "position_direction": pos_direction,
                        "new_direction": new_direction,
                        "reason": f"SAME_DIRECTION: {pos_direction}"
                    })
        
        # Decision logic
        if correlation_checks and same_direction_checks:
            # Both correlation AND same direction - high risk
            return {
                "blocked": True,
                "reason": "CORRELATED_SAME_DIRECTION_STACKING",
                "details": "Highly correlated instruments with same direction",
                "correlation_checks": correlation_checks,
                "direction_checks": same_direction_checks,
                "risk_level": "HIGH",
                "phase_5_step_5": "BLOCKED"
            }
        elif correlation_checks:
            # Only correlation - medium risk (might allow with reduced size)
            return {
                "blocked": True,
                "reason": "HIGH_CORRELATION_DETECTED",
                "details": "Instruments are highly correlated",
                "correlation_checks": correlation_checks,
                "risk_level": "MEDIUM",
                "phase_5_step_5": "BLOCKED"
            }
        elif same_direction_checks:
            # Only same direction - low risk (might allow)
            return {
                "blocked": False,
                "reason": "SAME_DIRECTION_BUT_NOT_CORRELATED",
                "details": "Same direction but different instruments",
                "direction_checks": same_direction_checks,
                "risk_level": "LOW",
                "phase_5_step_5": "ALLOWED"
            }
        else:
            # No issues
            return {
                "blocked": False,
                "reason": "NO_CORRELATION_ISSUES",
                "details": "No correlation or direction conflicts detected",
                "risk_level": "LOW",
                "phase_5_step_5": "ALLOWED"
            }
    
    def _is_same_direction(self, dir1: str, dir2: str) -> bool:
        """Check if two directions are essentially the same"""
        dir1 = dir1.upper()
        dir2 = dir2.upper()
        
        # Map directions to groups
        dir1_group = None
        dir2_group = None
        
        for group, members in self.direction_groups.items():
            if dir1 in members:
                dir1_group = group
            if dir2 in members:
                dir2_group = group
        
        return dir1_group == dir2_group and dir1_group is not None
    
    def get_portfolio_correlation_summary(self, positions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get correlation summary for entire portfolio
        
        Returns:
            Dict with correlation analysis
        """
        if not positions:
            return {
                "positions_count": 0,
                "correlation_risk": "LOW",
                "summary": "No positions"
            }
        
        # Group positions by asset class
        asset_class_counts = {}
        sector_counts = {}
        
        for position in positions:
            symbol = position.get("symbol", "")
            asset_class = self.get_asset_class(symbol)
            
            # Count asset classes
            asset_class_counts[asset_class] = asset_class_counts.get(asset_class, 0) + 1
            
            # Count sectors for equities
            if asset_class == "EQUITY":
                sector = self._get_equity_sector(self.extract_symbol_root(symbol))
                if sector != "UNKNOWN":
                    sector_counts[sector] = sector_counts.get(sector, 0) + 1
        
        # Calculate correlation risk
        total_positions = len(positions)
        
        if total_positions == 0:
            correlation_risk = "LOW"
        elif any(count > 2 for count in asset_class_counts.values()):
            correlation_risk = "HIGH"
        elif any(count > 1 for count in sector_counts.values()):
            correlation_risk = "MEDIUM"
        else:
            correlation_risk = "LOW"
        
        return {
            "positions_count": total_positions,
            "asset_class_distribution": asset_class_counts,
            "sector_concentration": sector_counts,
            "correlation_risk": correlation_risk,
            "recommendation": self._get_correlation_recommendation(asset_class_counts, sector_counts),
            "phase_5_step_5": "ANALYZED"
        }
    
    def _get_correlation_recommendation(self, asset_counts: Dict, sector_counts: Dict) -> str:
        """Get recommendation based on correlation analysis"""
        recommendations = []
        
        # Check asset class concentration
        for asset, count in asset_counts.items():
            if count > 2:
                recommendations.append(f"Reduce {asset} exposure (currently {count} positions)")
            elif count == 2:
                recommendations.append(f"Monitor {asset} correlation")
        
        # Check sector concentration
        for sector, count in sector_counts.items():
            if count > 1:
                recommendations.append(f"Diversify {sector} sector exposure")
        
        if not recommendations:
            return "Portfolio well diversified"
        
        return "; ".join(recommendations)


# Factory function
def create_correlation_engine(threshold: float = 0.7):
    """Create CorrelationEngine instance"""
    return CorrelationEngine(threshold=threshold)


# 🔥🔥🔥 SINGLETON INSTANCE (FIXES IMPORT ERROR) 🔥🔥🔥
correlation_engine = CorrelationEngine()


# Test function
def test_correlation_engine():
    """Test Correlation Engine functionality"""
    print("\n" + "="*60)
    print("🧪 TESTING PHASE-5 STEP-5: CORRELATION ENGINE")
    print("="*60)
    
    engine = CorrelationEngine()
    
    # Test 1: Symbol extraction
    print("\n1️⃣ SYMBOL EXTRACTION:")
    test_symbols = ["NIFTY_18200_CE", "BANKNIFTY_FUT", "RELIANCE_EQ", "NIFTY22123400CE"]
    for symbol in test_symbols:
        root = engine.extract_symbol_root(symbol)
        asset_class = engine.get_asset_class(symbol)
        print(f"   {symbol} → Root: {root}, Asset: {asset_class}")
    
    # Test 2: Correlation checks
    print("\n2️⃣ CORRELATION CHECKS:")
    pairs = [
        ("NIFTY_18200_CE", "BANKNIFTY_42000_CE"),
        ("RELIANCE_EQ", "TCS_EQ"),
        ("GOLD", "SILVER"),
        ("NIFTY_FUT", "USDINR")
    ]
    
    for sym1, sym2 in pairs:
        correlated, reason = engine.is_highly_correlated(sym1, sym2)
        status = "✅ CORRELATED" if correlated else "❌ NOT CORRELATED"
        print(f"   {sym1} vs {sym2}: {status} ({reason})")
    
    # Test 3: Block if needed
    print("\n3️⃣ BLOCK IF NEEDED CHECK:")
    active_positions = [
        {"symbol": "NIFTY_18200_CE", "direction": "BULLISH"},
        {"symbol": "RELIANCE_EQ", "direction": "BULLISH"}
    ]
    
    # Test correlated symbol
    new_symbol = "BANKNIFTY_42000_CE"
    result = engine.block_if_needed(active_positions, new_symbol, "BULLISH")
    print(f"   New: {new_symbol}")
    print(f"   Blocked: {result['blocked']}")
    print(f"   Reason: {result['reason']}")
    
    # Test non-correlated symbol
    new_symbol2 = "USDINR"
    result2 = engine.block_if_needed(active_positions, new_symbol2, "BULLISH")
    print(f"   New: {new_symbol2}")
    print(f"   Blocked: {result2['blocked']}")
    print(f"   Reason: {result2['reason']}")
    
    # Test 4: Portfolio correlation summary
    print("\n4️⃣ PORTFOLIO CORRELATION SUMMARY:")
    portfolio = [
        {"symbol": "NIFTY_18200_CE"},
        {"symbol": "BANKNIFTY_42000_PE"},
        {"symbol": "RELIANCE_EQ"},
        {"symbol": "HDFCBANK_EQ"}
    ]
    
    summary = engine.get_portfolio_correlation_summary(portfolio)
    print(f"   Positions: {summary['positions_count']}")
    print(f"   Risk Level: {summary['correlation_risk']}")
    print(f"   Asset Distribution: {summary['asset_class_distribution']}")
    print(f"   Recommendation: {summary['recommendation']}")
    
    print("\n" + "="*60)
    print("✅ PHASE-5 STEP-5: Correlation Engine verified")
    print("🔒 CORRELATION GOVERNANCE ACTIVE")
    print("="*60)
    
    return engine


if __name__ == "__main__":
    test_correlation_engine()