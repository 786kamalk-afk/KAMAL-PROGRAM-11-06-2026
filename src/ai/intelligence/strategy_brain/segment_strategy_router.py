from .index_strategy_engine import IndexStrategyEngine
from .commodity_strategy_engine import CommodityStrategyEngine
from .equity_strategy_engine import EquityStrategyEngine

class SegmentStrategyRouter:
    """
    3️⃣ Segment Strategy Router (INDEX / COMMODITY / EQUITY)
    Routes trading strategies based on segment and time horizon
    """
    
    def __init__(self):
        # Initialize engines for each segment
        self.engines = {
            "INDEX": IndexStrategyEngine(),
            "COMMODITY": CommodityStrategyEngine(),
            "EQUITY": EquityStrategyEngine(),
        }
        
        # Also maintain direct references for backward compatibility
        self.index = self.engines["INDEX"]
        self.commodity = self.engines["COMMODITY"]
        self.equity = self.engines["EQUITY"]

    def route(self, context, horizon=None):
        """
        Main routing method - supports both old and new interface
        """
        segment = context.get("segment")
        
        if not segment:
            return {"decision": "NO_TRADE", "reason": "NO_SEGMENT_SPECIFIED"}
        
        # Normalize segment names
        segment = self._normalize_segment(segment)
        
        # Get the appropriate engine
        engine = self.engines.get(segment)
        
        if not engine:
            return {"decision": "NO_TRADE", "reason": f"UNKNOWN_SEGMENT: {segment}"}
        
        # Call appropriate method based on available parameters
        if horizon is not None:
            # Use new interface with horizon
            return self._route_with_horizon(engine, context, horizon)
        else:
            # Use old interface (backward compatibility)
            return self._route_legacy(engine, context)
    
    def _route_with_horizon(self, engine, context, horizon):
        """
        Route with horizon parameter (new interface)
        """
        try:
            # Try to call select_strategy if it exists
            if hasattr(engine, 'select_strategy'):
                return engine.select_strategy(context, horizon)
            # Fallback to decide if select_strategy doesn't exist
            elif hasattr(engine, 'decide'):
                return engine.decide(context, horizon)
            else:
                return {"decision": "NO_TRADE", "reason": "ENGINE_METHOD_NOT_FOUND"}
        except Exception as e:
            return {
                "decision": "ERROR", 
                "reason": f"ENGINE_ERROR: {str(e)}",
                "segment": context.get("segment")
            }
    
    def _route_legacy(self, engine, context):
        """
        Legacy routing (backward compatibility)
        """
        try:
            # Support for old-style engines with decide() method
            if hasattr(engine, 'decide'):
                return engine.decide(context)
            else:
                return {"decision": "NO_TRADE", "reason": "LEGACY_ENGINE_INCOMPATIBLE"}
        except Exception as e:
            return {
                "decision": "ERROR", 
                "reason": f"LEGACY_ENGINE_ERROR: {str(e)}",
                "segment": context.get("segment")
            }
    
    def _normalize_segment(self, segment):
        """
        Normalize segment names to standard format
        """
        segment_map = {
            "INDEX_FNO": "INDEX",
            "INDEX": "INDEX",
            "COMMODITY_FNO": "COMMODITY",
            "COMMODITY": "COMMODITY",
            "EQUITY_FNO": "EQUITY",
            "EQUITY": "EQUITY",
            "NIFTY": "INDEX",
            "BANKNIFTY": "INDEX",
            "CRUDE": "COMMODITY",
            "GOLD": "COMMODITY",
            "SILVER": "COMMODITY",
            "STOCK": "EQUITY",
            "EQUITIES": "EQUITY"
        }
        
        return segment_map.get(segment.upper() if isinstance(segment, str) else segment, segment)
    
    def get_engine(self, segment):
        """
        Get engine for a specific segment
        """
        normalized_segment = self._normalize_segment(segment)
        return self.engines.get(normalized_segment)
    
    def list_available_segments(self):
        """
        List all available trading segments
        """
        return list(self.engines.keys())