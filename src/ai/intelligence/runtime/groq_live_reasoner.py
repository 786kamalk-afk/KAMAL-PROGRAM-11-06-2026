"""
Groq Fast Reasoner for ALL F&O Segments
NIFTY, BANKNIFTY, FINNIFTY, EQUITY FNO, COMMODITY FNO, CURRENCY FNO
"""
from typing import List, Dict, Any, Optional

import os
import json
from typing import Dict, Any, Optional
import asyncio

class GroqLiveReasoner:
    """
    Lightning fast trade explanations for all F&O segments
    GROQ sirf explain karega, decide nahi
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.use_mock = self.api_key is None
        
        # Segment-specific knowledge
        self.segment_knowledge = {
            "INDEX": {
                "characteristics": "High liquidity, tight spreads, expiry weekly/monthly, affected by global indices",
                "risk": "Market risk, gap risk, expiry risk",
                "strategy": "Options strategies, straddles, strangles, spreads"
            },
            "EQUITY": {
                "characteristics": "Stock specific news, corporate actions, sector rotation, delivery based",
                "risk": "Company specific risk, margin calls, circuit filters",
                "strategy": "Covered calls, protective puts, bull call spreads"
            },
            "COMMODITY": {
                "characteristics": "Global demand-supply, geopolitical factors, seasonal patterns, physical delivery",
                "risk": "Commodity price risk, storage cost, international events",
                "strategy": "Calendar spreads, arbitrage, futures rollover"
            },
            "CURRENCY": {
                "characteristics": "Interest rate differentials, central bank policies, trade balance, political stability",
                "risk": "Exchange rate risk, sovereign risk, intervention risk",
                "strategy": "Carry trades, option strategies for hedging"
            }
        }
        
        if self.use_mock:
            print("⚠️  Groq API key not provided, using mock explanations")
        else:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
                print("✅ Groq Fast Reasoner initialized for ALL F&O segments")
            except ImportError:
                print("⚠️  Groq package not installed, using mock mode")
                self.use_mock = True
    
    async def explain_trade(self, trade_payload: Dict, market_context: Dict) -> Dict[str, Any]:
        """
        Explain trade in simple Hinglish for any F&O segment
        """
        segment = trade_payload.get("segment", "INDEX")
        instrument = trade_payload.get("instrument", "NIFTY")
        
        if self.use_mock:
            return await self._mock_explanation(trade_payload, market_context, segment)
        
        try:
            explanation = await self._call_groq_api(trade_payload, market_context, segment)
            return explanation
        except Exception as e:
            print(f"❌ Groq API error for {segment}/{instrument}: {e}")
            return await self._mock_explanation(trade_payload, market_context, segment)
    
    async def _call_groq_api(self, trade_payload: Dict, market_context: Dict, segment: str) -> Dict[str, Any]:
        """
        Call actual Groq API for explanation with segment-specific context
        """
        instrument = trade_payload.get("instrument", "NIFTY")
        structure = trade_payload.get("structure", "SIMPLE")
        segment_info = self.segment_knowledge.get(segment, {})
        
        prompt = f"""
You are a professional Indian F&O trader assistant specializing in {segment} segment.

Explain this {segment} trade in simple Hinglish:

Instrument: {instrument} ({segment})
Structure: {structure}
Expiry: {trade_payload.get('expiry', 'MONTHLY')}
Entry: {trade_payload.get('entry', 0):.2f}
SL: {trade_payload.get('stop_loss', 0):.2f}
Target: {trade_payload.get('target', 0):.2f}
Confidence: {trade_payload.get('confidence', 0)}%
Quantity: {trade_payload.get('quantity', 1)} lots
Risk/Reward: {trade_payload.get('risk_reward', 0):.2f}

Market Context:
Spot: {market_context.get('spot', 0)}
Volatility: {market_context.get('volatility', 'MEDIUM')}
Trend: {market_context.get('market_state', 'RANGING')}
Days to Expiry: {market_context.get('days_to_expiry', 7)}
Volume: {market_context.get('volume', 0):,.0f}
OI: {market_context.get('oi', 0):,.0f}

{segment} Segment Characteristics:
{segment_info.get('characteristics', '')}

Explain in 5 points:
1. Why this instrument in {segment} segment?
2. Why this structure & expiry?
3. Key risks specific to {segment}
4. Ideal market conditions for this trade
5. When to exit or avoid

Keep explanation practical and trader-focused.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=400
            )
            
            explanation_text = response.choices[0].message.content
            
            return {
                "explanation": explanation_text,
                "source": "GROQ",
                "model": "llama-3.1-70b-versatile",
                "segment": segment,
                "instrument": instrument,
                "has_explanation": True,
                "explanation_type": "SEGMENT_SPECIFIC"
            }
            
        except Exception as e:
            raise Exception(f"Groq API call failed: {e}")
    
    async def _mock_explanation(self, trade_payload: Dict, market_context: Dict, segment: str) -> Dict[str, Any]:
        """
        Mock explanation when Groq is not available - segment specific
        """
        instrument = trade_payload.get("instrument", "NIFTY")
        structure = trade_payload.get("structure", "FUTURES")
        
        # Segment-specific mock explanations
        segment_explanations = {
            "INDEX": [
                f"{instrument} {structure} trade. Index has high liquidity, tight spreads. Weekly expiry provides theta decay. Monitor global cues and FII flows. Risk: Gap openings.",
                f"{instrument} options strategy. IV percentile matters. Strangle for range-bound, straddle for volatility. Expiry weekly best for premium decay.",
                f"{instrument} futures trade. Follow trend with proper stop loss. Index moves with global markets. Avoid trading first 30 mins."
            ],
            "EQUITY": [
                f"{instrument} {structure} position. Equity F&O requires stock-specific analysis. Check quarterly results, promoter activity. Delivery based trading influences futures.",
                f"{instrument} options trade. Stock volatility higher than index. Check sector performance. Corporate actions affect pricing. Use wider stops.",
                f"{instrument} futures. Monitor block deals, FII/DII activity. Stock circuit filters apply. News flow driven. Sector rotation important."
            ],
            "COMMODITY": [
                f"{instrument} {structure} trade. Commodity prices driven by global factors. Check USD strength, geopolitical events. Physical delivery considerations.",
                f"{instrument} futures. Seasonal patterns matter (e.g., Gold in festivals). International markets (COMEX, LME) influence prices. Storage costs apply.",
                f"{instrument} trading. High margin requirements. Monitor inventory levels, production data. Weather affects agricultural commodities."
            ],
            "CURRENCY": [
                f"{instrument} {structure} position. Currency pairs affected by interest rate differentials. RBI intervention possible. Trade balance data important.",
                f"{instrument} futures. Monitor USD global strength. Carry trade opportunities. Central bank policies drive moves. Political stability factor.",
                f"{instrument} options. Lower liquidity than other segments. Useful for hedging forex exposure. Time decay slower due to longer expiries."
            ]
        }
        
        import random
        explanations = segment_explanations.get(segment, segment_explanations["INDEX"])
        explanation = random.choice(explanations)
        
        await asyncio.sleep(0.1)  # Simulate API delay
        
        return {
            "explanation": explanation,
            "source": "MOCK",
            "model": "MOCK-LLM",
            "segment": segment,
            "instrument": instrument,
            "has_explanation": True,
            "explanation_type": "SEGMENT_SPECIFIC",
            "note": f"Mock explanation for {segment} segment"
        }
    
    async def analyze_segment_outlook(self, segment: str, market_conditions: Dict) -> Dict[str, Any]:
        """
        Provide outlook for a specific segment
        """
        outlook_prompt = f"""
Provide outlook for {segment} segment F&O trading:

Current Conditions:
Trend: {market_conditions.get('trend', 'NEUTRAL')}
Volatility: {market_conditions.get('volatility', 'MEDIUM')}
Sentiment: {market_conditions.get('sentiment', 'NEUTRAL')}
Key Factors: {market_conditions.get('factors', 'None')}

Provide:
1. Overall bias (Bullish/Bearish/Neutral)
2. Best strategies for current conditions
3. Key risks to watch
4. Top 2-3 instruments to focus on
5. Position sizing advice
"""
        
        if self.use_mock:
            await asyncio.sleep(0.2)
            return {
                "segment": segment,
                "outlook": f"{segment} segment outlook: {market_conditions.get('trend', 'NEUTRAL')} bias. Focus on momentum strategies with strict stops.",
                "source": "MOCK",
                "timestamp": datetime.now().isoformat()
            }
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-70b-versatile",
                messages=[{"role": "user", "content": outlook_prompt}],
                temperature=0.4,
                max_tokens=300
            )
            
            return {
                "segment": segment,
                "outlook": response.choices[0].message.content,
                "source": "GROQ",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "segment": segment,
                "outlook": f"Outlook analysis failed: {e}",
                "source": "ERROR",
                "timestamp": datetime.now().isoformat()
            }
    
    async def compare_segments(self, segments: List[str], market_data: Dict) -> Dict[str, Any]:
        """
        Compare multiple segments for trading opportunities
        """
        comparison_results = {}
        
        for segment in segments:
            result = await self.analyze_segment_outlook(segment, market_data.get(segment, {}))
            comparison_results[segment] = result
        
        # Generate comparative analysis
        if not self.use_mock and len(segments) > 1:
            comparison_prompt = f"""
Compare these F&O segments for trading opportunities:
{', '.join(segments)}

Provide:
1. Which segment has best risk-reward currently?
2. Segment-wise liquidity comparison
3. Suggested capital allocation
4. Timeframe recommendations
"""
            try:
                response = self.client.chat.completions.create(
                    model="llama-3.1-70b-versatile",
                    messages=[{"role": "user", "content": comparison_prompt}],
                    temperature=0.3,
                    max_tokens=400
                )
                
                comparison_results["comparative_analysis"] = response.choices[0].message.content
                comparison_results["comparison_source"] = "GROQ"
            except:
                comparison_results["comparative_analysis"] = "Comparative analysis unavailable"
                comparison_results["comparison_source"] = "ERROR"
        
        return comparison_results


# Factory function
def create_groq_reasoner(api_key: str = None):
    """
    Create Groq Fast Reasoner instance for all segments
    """
    return GroqFastReasoner(api_key)


# Test function
async def test_all_segments():
    """
    Test the Groq Fast Reasoner for all segments
    """
    print("🧪 Testing Groq Fast Reasoner - ALL F&O SEGMENTS")
    print("="*80)
    
    reasoner = GroqFastReasoner()
    
    # Test each segment
    segments = ["INDEX", "EQUITY", "COMMODITY", "CURRENCY"]
    
    for segment in segments:
        print(f"\n📊 Testing {segment} Segment")
        print("-" * 40)
        
        # Create segment-specific trade
        mock_trades = {
            "INDEX": {
                "instrument": "NIFTY",
                "structure": "CALL CREDIT SPREAD",
                "expiry": "WEEKLY",
                "entry": 105.50,
                "stop_loss": 102.30,
                "target": 110.70,
                "confidence": 72,
                "segment": "INDEX"
            },
            "EQUITY": {
                "instrument": "RELIANCE",
                "structure": "BULL CALL SPREAD",
                "expiry": "MONTHLY",
                "entry": 85.00,
                "stop_loss": 82.00,
                "target": 90.00,
                "confidence": 65,
                "segment": "EQUITY"
            },
            "COMMODITY": {
                "instrument": "GOLD",
                "structure": "FUTURES LONG",
                "expiry": "NEAR MONTH",
                "entry": 62500.00,
                "stop_loss": 62000.00,
                "target": 63500.00,
                "confidence": 68,
                "segment": "COMMODITY"
            },
            "CURRENCY": {
                "instrument": "USDINR",
                "structure": "PUT OPTION",
                "expiry": "WEEKLY",
                "entry": 0.85,
                "stop_loss": 0.80,
                "target": 0.95,
                "confidence": 60,
                "segment": "CURRENCY"
            }
        }
        
        mock_trade = mock_trades.get(segment, mock_trades["INDEX"])
        mock_context = {
            "spot": 18250.75,
            "volatility": "HIGH",
            "market_state": "TRENDING",
            "days_to_expiry": 3,
            "volume": 1000000,
            "oi": 5000000
        }
        
        print(f"Trade: {mock_trade['instrument']} {mock_trade['structure']}")
        print(f"Entry: {mock_trade['entry']} | SL: {mock_trade['stop_loss']} | Target: {mock_trade['target']}")
        
        result = await reasoner.explain_trade(mock_trade, mock_context)
        
        print(f"\n💡 Explanation ({result['source']}):")
        print(result["explanation"][:150] + "...")
        print()
    
    # Test segment comparison
    print("\n🔄 Segment Comparison")
    print("-" * 40)
    
    market_data = {
        "INDEX": {"trend": "BULLISH", "volatility": "HIGH", "factors": "FII inflows strong"},
        "EQUITY": {"trend": "NEUTRAL", "volatility": "MEDIUM", "factors": "Earnings season ongoing"},
        "COMMODITY": {"trend": "BEARISH", "volatility": "HIGH", "factors": "USD strengthening"}
    }
    
    comparison = await reasoner.compare_segments(["INDEX", "EQUITY", "COMMODITY"], market_data)
    
    for segment, outlook in comparison.items():
        if segment != "comparative_analysis" and segment != "comparison_source":
            print(f"{segment}: {outlook.get('outlook', '')[:80]}...")
    
    if "comparative_analysis" in comparison:
        print(f"\n📈 Comparative Analysis:")
        print(comparison["comparative_analysis"][:200] + "...")
    
    return comparison


if __name__ == "__main__":
    print("\n" + "="*80)
    print("🚀 GROQ FAST REASONER - ALL F&O SEGMENTS")
    print("="*80)
    print("Segments: INDEX, EQUITY, COMMODITY, CURRENCY")
    print("Mode: Explanation Only (No Decisions)")
    print("="*80)
    
    asyncio.run(test_all_segments())