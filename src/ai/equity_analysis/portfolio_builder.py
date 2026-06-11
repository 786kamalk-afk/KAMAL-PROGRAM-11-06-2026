import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Intelligent equity portfolio construction
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

@dataclass
class PortfolioAllocation:
    """Portfolio allocation recommendation"""
    portfolio_name: str
    risk_profile: str  # CONSERVATIVE, MODERATE, AGGRESSIVE
    expected_return: float  # Annual percentage
    expected_volatility: float  # Annual percentage
    sharpe_ratio: float
    max_drawdown: float
    rebalancing_frequency: str  # MONTHLY, QUARTERLY, HALF_YEARLY
    
    allocations: List[Dict[str, Any]]  # List of stock allocations
    sector_allocation: Dict[str, float]
    market_cap_allocation: Dict[str, float]
    
    # Risk metrics
    portfolio_beta: float
    portfolio_alpha: float
    tracking_error: float
    
    # Constraints
    constraints: Dict[str, Any]
    
class PortfolioBuilder:
    """Intelligent portfolio construction engine"""
    
    def __init__(self):
        self.stock_analyzer = None  # Will be initialized
        
    def build_portfolio(self, 
                       risk_profile: str,
                       capital: float,
                       investment_horizon: str,
                       constraints: Optional[Dict] = None) -> PortfolioAllocation:
        """
        Build optimized equity portfolio
        
        Args:
            risk_profile: CONSERVATIVE, MODERATE, AGGRESSIVE
            capital: Total investment amount
            investment_horizon: SHORT_TERM (<1y), MEDIUM_TERM (1-3y), LONG_TERM (>3y)
            constraints: Investment constraints
        """
        logger.info(f"Building {risk_profile} portfolio for ₹{capital:,.0f}")
        
        # Default constraints
        if constraints is None:
            constraints = self._get_default_constraints(risk_profile)
        
        # Get universe of stocks
        universe = self._get_stock_universe(risk_profile, investment_horizon)
        
        # Analyze stocks
        analyzed_stocks = self._analyze_stock_universe(universe)
        
        # Filter based on constraints
        filtered_stocks = self._apply_constraints(analyzed_stocks, constraints)
        
        # Optimize portfolio
        optimal_allocations = self._optimize_portfolio(filtered_stocks, risk_profile, capital)
        
        # Calculate portfolio metrics
        portfolio_metrics = self._calculate_portfolio_metrics(optimal_allocations)
        
        # Generate sector allocation
        sector_allocation = self._calculate_sector_allocation(optimal_allocations)
        
        # Generate market cap allocation
        market_cap_allocation = self._calculate_market_cap_allocation(optimal_allocations)
        
        # Determine rebalancing frequency
        rebalancing_frequency = self._determine_rebalancing_frequency(risk_profile, investment_horizon)
        
        return PortfolioAllocation(
            portfolio_name=f"{risk_profile}_{investment_horizon}_Portfolio",
            risk_profile=risk_profile,
            expected_return=portfolio_metrics['expected_return'],
            expected_volatility=portfolio_metrics['expected_volatility'],
            sharpe_ratio=portfolio_metrics['sharpe_ratio'],
            max_drawdown=portfolio_metrics['max_drawdown'],
            rebalancing_frequency=rebalancing_frequency,
            allocations=optimal_allocations,
            sector_allocation=sector_allocation,
            market_cap_allocation=market_cap_allocation,
            portfolio_beta=portfolio_metrics['portfolio_beta'],
            portfolio_alpha=portfolio_metrics['portfolio_alpha'],
            tracking_error=portfolio_metrics['tracking_error'],
            constraints=constraints
        )
    
    def _get_default_constraints(self, risk_profile: str) -> Dict[str, Any]:
        """Get default constraints based on risk profile"""
        
        constraints = {
            'max_stocks': 15,
            'min_stock_weight': 2.0,  # percentage
            'max_stock_weight': 15.0,  # percentage
            'max_sector_weight': 30.0,  # percentage
            'max_single_stock_risk': 5.0,  # percentage of portfolio risk
        }
        
        if risk_profile == 'CONSERVATIVE':
            constraints.update({
                'max_stocks': 20,
                'min_stock_weight': 1.0,
                'max_stock_weight': 10.0,
                'max_sector_weight': 25.0,
                'min_market_cap': 20000,  # in crores
                'min_dividend_yield': 1.0,
                'max_beta': 0.9,
                'min_credit_rating': 'AA',
            })
        elif risk_profile == 'MODERATE':
            constraints.update({
                'max_stocks': 15,
                'min_stock_weight': 2.0,
                'max_stock_weight': 12.0,
                'max_sector_weight': 30.0,
                'min_market_cap': 10000,
                'min_dividend_yield': 0.5,
                'max_beta': 1.2,
                'min_credit_rating': 'A',
            })
        else:  # AGGRESSIVE
            constraints.update({
                'max_stocks': 12,
                'min_stock_weight': 3.0,
                'max_stock_weight': 15.0,
                'max_sector_weight': 35.0,
                'min_market_cap': 5000,
                'min_dividend_yield': 0.0,
                'max_beta': 1.5,
                'min_credit_rating': 'BBB',
            })
        
        return constraints
    
    def _get_stock_universe(self, risk_profile: str, horizon: str) -> List[str]:
        """Get initial stock universe"""
        
        # Nifty 50 stocks
        nifty_50 = [
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
            "HINDUNILVR.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
            "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "HCLTECH.NS", "MARUTI.NS",
            "SUNPHARMA.NS", "TITAN.NS", "WIPRO.NS", "ULTRACEMCO.NS", "BAJFINANCE.NS"
        ]
        
        # Nifty Next 50
        nifty_next_50 = [
            "ADANIENT.NS", "ADANIPORTS.NS", "ADANIPOWER.NS", "BAJAJFINSV.NS",
            "BAJAJ-AUTO.NS", "BPCL.NS", "BRITANNIA.NS", "CIPLA.NS", "COALINDIA.NS",
            "DIVISLAB.NS", "DRREDDY.NS", "EICHERMOT.NS", "GRASIM.NS", "HDFC.NS",
            "HDFCLIFE.NS", "HEROMOTOCO.NS", "HINDALCO.NS", "IOC.NS", "JSWSTEEL.NS",
            "M&M.NS", "NTPC.NS", "ONGC.NS", "POWERGRID.NS", "SHREECEM.NS",
            "TATAMOTORS.NS", "TATASTEEL.NS", "TECHM.NS", "UPL.NS", "VEDL.NS"
        ]
        
        # Small & Mid Caps (high growth potential)
        small_mid_caps = [
            "ALKEM.NS", "APOLLOHOSP.NS", "AUROPHARMA.NS", "BANDHANBNK.NS",
            "BERGEPAINT.NS", "BIOCON.NS", "BOSCHLTD.NS", "CHOLAFIN.NS",
            "DABUR.NS", "DALBHARAT.NS", "GLAND.NS", "GODREJCP.NS", "HAVELLS.NS",
            "ICICIPRULI.NS", "INDUSINDBK.NS", "IRCTC.NS", "JUBLFOOD.NS",
            "LUPIN.NS", "MARICO.NS", "MINDTREE.NS", "MOTHERSUMI.NS", "PIDILITIND.NS",
            "PIIND.NS", "SIEMENS.NS", "SRF.NS", "TORNTPHARM.NS", "TRENT.NS",
            "VOLTAS.NS", "ZYDUSWELL.NS"
        ]
        
        # Select universe based on risk profile
        if risk_profile == 'CONSERVATIVE':
            universe = nifty_50
        elif risk_profile == 'MODERATE':
            universe = nifty_50 + nifty_next_50[:15]
        else:  # AGGRESSIVE
            universe = nifty_50[:30] + nifty_next_50[:20] + small_mid_caps[:20]
        
        # Filter by investment horizon
        if horizon == 'SHORT_TERM':
            # Focus on liquid large caps
            universe = universe[:30]
        elif horizon == 'MEDIUM_TERM':
            # Mix of large and mid caps
            universe = universe[:40]
        else:  # LONG_TERM
            # Include growth stocks
            universe = universe[:50]
        
        return universe
    
    def _analyze_stock_universe(self, universe: List[str]) -> List[Dict[str, Any]]:
        """Analyze all stocks in universe"""
        analyzed_stocks = []
        
        for symbol in universe[:20]:  # Limit to 20 for performance
            try:
                analysis = self.stock_analyzer.analyze_stock(symbol, "STANDARD")
                
                stock_data = {
                    'symbol': symbol,
                    'current_price': analysis.target_price * 0.95,  # Conservative estimate
                    'analysis': analysis,
                    'sector': self._get_stock_sector(symbol),
                    'market_cap': self._get_market_cap(symbol),
                    'beta': self._estimate_beta(symbol),
                    'dividend_yield': self._get_dividend_yield(symbol),
                    'liquidity_score': self._calculate_liquidity_score(symbol)
                }
                
                analyzed_stocks.append(stock_data)
                
                logger.debug(f"Analyzed {symbol}: Score={analysis.overall_score:.1f}")
                
            except Exception as e:
                logger.warning(f"Failed to analyze {symbol}: {e}")
        
        return analyzed_stocks
    
    def _get_stock_sector(self, symbol: str) -> str:
        """Get stock sector"""
        # Simplified sector mapping
        sector_map = {
            'RELIANCE': 'Oil & Gas',
            'TCS': 'IT',
            'HDFCBANK': 'Banking',
            'INFY': 'IT',
            'ICICIBANK': 'Banking',
            'HINDUNILVR': 'FMCG',
            'ITC': 'FMCG',
            'SBIN': 'Banking',
            'BHARTIARTL': 'Telecom',
            'KOTAKBANK': 'Banking',
            'LT': 'Construction',
            'AXISBANK': 'Banking',
            'ASIANPAINT': 'Paints',
            'HCLTECH': 'IT',
            'MARUTI': 'Automobile',
            'SUNPHARMA': 'Pharmaceuticals',
            'TITAN': 'Consumer Goods',
            'WIPRO': 'IT',
            'ULTRACEMCO': 'Cement',
            'BAJFINANCE': 'Finance',
        }
        
        clean_symbol = symbol.replace('.NS', '')
        return sector_map.get(clean_symbol, 'Diversified')
    
    def _get_market_cap(self, symbol: str) -> float:
        """Get market cap in crores"""
        # Simplified mapping
        market_caps = {
            'RELIANCE.NS': 1500000,
            'TCS.NS': 1200000,
            'HDFCBANK.NS': 800000,
            'INFY.NS': 600000,
            'ICICIBANK.NS': 550000,
            'HINDUNILVR.NS': 500000,
            'ITC.NS': 450000,
            'SBIN.NS': 400000,
            'BHARTIARTL.NS': 380000,
            'KOTAKBANK.NS': 350000,
            'LT.NS': 320000,
            'AXISBANK.NS': 300000,
            'ASIANPAINT.NS': 280000,
            'HCLTECH.NS': 260000,
            'MARUTI.NS': 240000,
            'SUNPHARMA.NS': 220000,
            'TITAN.NS': 200000,
            'WIPRO.NS': 180000,
            'ULTRACEMCO.NS': 160000,
            'BAJFINANCE.NS': 140000,
        }
        
        return market_caps.get(symbol, 50000)  # Default 50,000 crores
    
    def _estimate_beta(self, symbol: str) -> float:
        """Estimate stock beta"""
        # Simplified beta estimates
        betas = {
            'RELIANCE.NS': 1.1,
            'TCS.NS': 0.8,
            'HDFCBANK.NS': 1.2,
            'INFY.NS': 0.9,
            'ICICIBANK.NS': 1.3,
            'HINDUNILVR.NS': 0.6,
            'ITC.NS': 0.7,
            'SBIN.NS': 1.4,
            'BHARTIARTL.NS': 1.0,
            'KOTAKBANK.NS': 1.1,
            'LT.NS': 1.3,
            'AXISBANK.NS': 1.4,
            'ASIANPAINT.NS': 0.8,
            'HCLTECH.NS': 0.9,
            'MARUTI.NS': 1.2,
            'SUNPHARMA.NS': 0.7,
            'TITAN.NS': 1.0,
            'WIPRO.NS': 0.9,
            'ULTRACEMCO.NS': 1.1,
            'BAJFINANCE.NS': 1.5,
        }
        
        return betas.get(symbol, 1.0)
    
    def _get_dividend_yield(self, symbol: str) -> float:
        """Get dividend yield percentage"""
        # Simplified dividend yields
        dividend_yields = {
            'RELIANCE.NS': 0.4,
            'TCS.NS': 1.2,
            'HDFCBANK.NS': 0.8,
            'INFY.NS': 2.5,
            'ICICIBANK.NS': 0.6,
            'HINDUNILVR.NS': 1.5,
            'ITC.NS': 3.0,
            'SBIN.NS': 0.7,
            'BHARTIARTL.NS': 0.3,
            'KOTAKBANK.NS': 0.5,
            'LT.NS': 1.0,
            'AXISBANK.NS': 0.4,
            'ASIANPAINT.NS': 0.6,
            'HCLTECH.NS': 2.0,
            'MARUTI.NS': 0.8,
            'SUNPHARMA.NS': 0.5,
            'TITAN.NS': 0.3,
            'WIPRO.NS': 1.8,
            'ULTRACEMCO.NS': 0.4,
            'BAJFINANCE.NS': 0.2,
        }
        
        return dividend_yields.get(symbol, 0.5)
    
    def _calculate_liquidity_score(self, symbol: str) -> float:
        """Calculate liquidity score (0-1)"""
        # Simplified liquidity scoring
        liquidity_scores = {
            'RELIANCE.NS': 0.95,
            'TCS.NS': 0.90,
            'HDFCBANK.NS': 0.92,
            'INFY.NS': 0.88,
            'ICICIBANK.NS': 0.85,
            'HINDUNILVR.NS': 0.80,
            'ITC.NS': 0.82,
            'SBIN.NS': 0.84,
            'BHARTIARTL.NS': 0.78,
            'KOTAKBANK.NS': 0.76,
            'LT.NS': 0.74,
            'AXISBANK.NS': 0.72,
            'ASIANPAINT.NS': 0.70,
            'HCLTECH.NS': 0.68,
            'MARUTI.NS': 0.66,
            'SUNPHARMA.NS': 0.64,
            'TITAN.NS': 0.62,
            'WIPRO.NS': 0.60,
            'ULTRACEMCO.NS': 0.58,
            'BAJFINANCE.NS': 0.56,
        }
        
        return liquidity_scores.get(symbol, 0.5)
    
    def _apply_constraints(self, stocks: List[Dict], constraints: Dict) -> List[Dict]:
        """Apply investment constraints"""
        filtered_stocks = []
        
        for stock in stocks:
            meets_constraints = True
            
            # Market cap constraint
            if 'min_market_cap' in constraints:
                if stock['market_cap'] < constraints['min_market_cap']:
                    meets_constraints = False
            
            # Dividend yield constraint
            if 'min_dividend_yield' in constraints:
                if stock['dividend_yield'] < constraints['min_dividend_yield']:
                    meets_constraints = False
            
            # Beta constraint
            if 'max_beta' in constraints:
                if stock['beta'] > constraints['max_beta']:
                    meets_constraints = False
            
            # Liquidity constraint
            if stock['liquidity_score'] < 0.4:
                meets_constraints = False
            
            # Minimum analysis score
            if stock['analysis'].overall_score < 50:
                meets_constraints = False
            
            if meets_constraints:
                filtered_stocks.append(stock)
        
        # Sort by analysis score
        filtered_stocks.sort(key=lambda x: x['analysis'].overall_score, reverse=True)
        
        # Limit number of stocks
        max_stocks = constraints.get('max_stocks', 15)
        return filtered_stocks[:max_stocks]
    
    def _optimize_portfolio(self, stocks: List[Dict], risk_profile: str, 
                          capital: float) -> List[Dict[str, Any]]:
        """Optimize portfolio allocation"""
        
        if not stocks:
            return []
        
        # Calculate scores for optimization
        scores = []
        for stock in stocks:
            analysis = stock['analysis']
            
            # Composite score
            composite_score = (
                analysis.overall_score * 0.4 +
                analysis.fundamental_score * 0.3 +
                analysis.quality_score * 0.2 +
                stock['liquidity_score'] * 100 * 0.1
            ) / 100
            
            # Risk adjustment
            risk_adjustment = 1.0
            if risk_profile == 'CONSERVATIVE':
                risk_adjustment = 0.8 if stock['beta'] > 1.0 else 1.2
            elif risk_profile == 'AGGRESSIVE':
                risk_adjustment = 1.2 if stock['beta'] > 1.0 else 0.8
            
            final_score = composite_score * risk_adjustment
            scores.append(final_score)
        
        # Normalize scores to get weights
        scores = np.array(scores)
        
        # Apply softmax to get initial weights
        exp_scores = np.exp(scores - np.max(scores))
        weights = exp_scores / exp_scores.sum()
        
        # Adjust based on risk profile
        if risk_profile == 'CONSERVATIVE':
            # More equal weighting
            weights = np.ones_like(weights) / len(weights)
            weights = weights * 0.7 + (exp_scores / exp_scores.sum()) * 0.3
        elif risk_profile == 'AGGRESSIVE':
            # Concentrated weighting
            weights = weights ** 2
            weights = weights / weights.sum()
        
        # Apply minimum and maximum weight constraints
        min_weight = 0.02  # 2%
        max_weight = 0.15  # 15%
        
        weights = np.clip(weights, min_weight, max_weight)
        weights = weights / weights.sum()  # Renormalize
        
        # Create allocation list
        allocations = []
        for i, stock in enumerate(stocks):
            allocation_amount = capital * weights[i]
            quantity = int(allocation_amount / stock['current_price'])
            actual_amount = quantity * stock['current_price']
            
            allocations.append({
                'symbol': stock['symbol'],
                'sector': stock['sector'],
                'allocation_percent': weights[i] * 100,
                'allocation_amount': actual_amount,
                'quantity': quantity,
                'current_price': stock['current_price'],
                'target_price': stock['analysis'].target_price,
                'upside_potential': ((stock['analysis'].target_price / stock['current_price']) - 1) * 100,
                'analysis_score': stock['analysis'].overall_score,
                'risk_level': stock['analysis'].risk_level,
                'recommendation': stock['analysis'].recommendation
            })
        
        return allocations
    
    def _calculate_portfolio_metrics(self, allocations: List[Dict]) -> Dict[str, float]:
        """Calculate portfolio performance metrics"""
        
        if not allocations:
            return {
                'expected_return': 0.0,
                'expected_volatility': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'portfolio_beta': 0.0,
                'portfolio_alpha': 0.0,
                'tracking_error': 0.0
            }
        
        # Get weights and individual metrics
        weights = np.array([a['allocation_percent'] for a in allocations]) / 100
        
        # Expected returns (simplified)
        expected_returns = np.array([min(a['upside_potential'] / 100 + 0.08, 0.25) 
                                   for a in allocations])  # Cap at 25%
        
        # Expected volatilities
        expected_volatilities = np.array([0.20 + (a['analysis'].risk_level == 'HIGH') * 0.1 
                                        for a in allocations])
        
        # Correlation matrix (simplified)
        n = len(allocations)
        base_correlation = 0.3
        corr_matrix = np.eye(n) * (1 - base_correlation) + base_correlation
        
        # Portfolio expected return
        portfolio_return = np.sum(weights * expected_returns)
        
        # Portfolio volatility
        portfolio_volatility = np.sqrt(
            weights.T @ (corr_matrix * np.outer(expected_volatilities, expected_volatilities)) @ weights
        )
        
        # Sharpe ratio (assuming 5% risk-free rate)
        risk_free_rate = 0.05
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
        
        # Portfolio beta (weighted average)
        portfolio_beta = np.sum(weights * np.array([self._estimate_beta(a['symbol']) for a in allocations]))
        
        # Max drawdown estimate
        max_drawdown = portfolio_volatility * 2.5  # Simplified
        
        # Alpha estimate (simplified)
        market_return = 0.12  # Expected market return
        portfolio_alpha = portfolio_return - (risk_free_rate + portfolio_beta * (market_return - risk_free_rate))
        
        # Tracking error
        tracking_error = portfolio_volatility * 0.8  # Simplified
        
        return {
            'expected_return': portfolio_return * 100,  # as percentage
            'expected_volatility': portfolio_volatility * 100,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown * 100,
            'portfolio_beta': portfolio_beta,
            'portfolio_alpha': portfolio_alpha * 100,
            'tracking_error': tracking_error * 100
        }
    
    def _calculate_sector_allocation(self, allocations: List[Dict]) -> Dict[str, float]:
        """Calculate sector allocation percentages"""
        sector_allocation = {}
        
        for allocation in allocations:
            sector = allocation['sector']
            weight = allocation['allocation_percent']
            
            if sector in sector_allocation:
                sector_allocation[sector] += weight
            else:
                sector_allocation[sector] = weight
        
        return sector_allocation
    
    def _calculate_market_cap_allocation(self, allocations: List[Dict]) -> Dict[str, float]:
        """Calculate market cap allocation"""
        market_cap_allocation = {
            'Large Cap (>50,000 Cr)': 0.0,
            'Mid Cap (10,000-50,000 Cr)': 0.0,
            'Small Cap (<10,000 Cr)': 0.0
        }
        
        for allocation in allocations:
            market_cap = self._get_market_cap(allocation['symbol'])
            weight = allocation['allocation_percent']
            
            if market_cap > 50000:
                market_cap_allocation['Large Cap (>50,000 Cr)'] += weight
            elif market_cap > 10000:
                market_cap_allocation['Mid Cap (10,000-50,000 Cr)'] += weight
            else:
                market_cap_allocation['Small Cap (<10,000 Cr)'] += weight
        
        return market_cap_allocation
    
    def _determine_rebalancing_frequency(self, risk_profile: str, 
                                       horizon: str) -> str:
        """Determine optimal rebalancing frequency"""
        
        if horizon == 'SHORT_TERM':
            return 'MONTHLY'
        elif horizon == 'MEDIUM_TERM':
            if risk_profile == 'AGGRESSIVE':
                return 'QUARTERLY'
            else:
                return 'HALF_YEARLY'
        else:  # LONG_TERM
            if risk_profile == 'CONSERVATIVE':
                return 'YEARLY'
            else:
                return 'HALF_YEARLY'
    
    def get_portfolio_monitoring_dashboard(self, portfolio: PortfolioAllocation) -> Dict[str, Any]:
        """Generate portfolio monitoring dashboard"""
        
        dashboard = {
            'portfolio_overview': {
                'name': portfolio.portfolio_name,
                'risk_profile': portfolio.risk_profile,
                'total_value': sum(a['allocation_amount'] for a in portfolio.allocations),
                'number_of_stocks': len(portfolio.allocations),
                'rebalancing_schedule': portfolio.rebalancing_frequency
            },
            'performance_metrics': {
                'expected_annual_return': f"{portfolio.expected_return:.1f}%",
                'expected_volatility': f"{portfolio.expected_volatility:.1f}%",
                'sharpe_ratio': f"{portfolio.sharpe_ratio:.2f}",
                'max_drawdown': f"{portfolio.max_drawdown:.1f}%",
                'portfolio_beta': f"{portfolio.portfolio_beta:.2f}",
                'portfolio_alpha': f"{portfolio.portfolio_alpha:.1f}%"
            },
            'diversification_metrics': {
                'sector_diversification': self._calculate_diversification_score(portfolio.sector_allocation),
                'market_cap_diversification': self._calculate_diversification_score(portfolio.market_cap_allocation),
                'top_5_holdings_concentration': self._calculate_top_holdings_concentration(portfolio.allocations),
                'herfindahl_index': self._calculate_herfindahl_index(portfolio.allocations)
            },
            'risk_metrics': {
                'value_at_risk_95': portfolio.expected_volatility * 1.645,  # 95% VaR
                'conditional_var_95': portfolio.expected_volatility * 2.063,  # 95% CVaR
                'tracking_error': f"{portfolio.tracking_error:.1f}%",
                'downside_risk': portfolio.expected_volatility * 0.7,
                'sortino_ratio': portfolio.sharpe_ratio * 1.2  # Approximation
            },
            'constraints_check': self._check_constraints_violations(portfolio),
            'recommended_actions': self._generate_recommended_actions(portfolio)
        }
        
        return dashboard
    
    def _calculate_diversification_score(self, allocation: Dict[str, float]) -> float:
        """Calculate diversification score (0-100)"""
        if not allocation:
            return 0.0
        
        weights = np.array(list(allocation.values()))
        weights = weights / weights.sum()
        
        # Herfindahl-Hirschman Index (HHI)
        hhi = np.sum(weights ** 2)
        
        # Convert to diversification score (0-100)
        diversification_score = (1 - hhi) * 100
        
        return min(max(diversification_score, 0), 100)
    
    def _calculate_top_holdings_concentration(self, allocations: List[Dict]) -> float:
        """Calculate top 5 holdings concentration"""
        if len(allocations) < 5:
            return 100.0
        
        sorted_allocations = sorted(allocations, key=lambda x: x['allocation_percent'], reverse=True)
        top_5_concentration = sum(a['allocation_percent'] for a in sorted_allocations[:5])
        
        return top_5_concentration
    
    def _calculate_herfindahl_index(self, allocations: List[Dict]) -> float:
        """Calculate Herfindahl-Hirschman Index"""
        weights = np.array([a['allocation_percent'] for a in allocations]) / 100
        hhi = np.sum(weights ** 2) * 10000  # Scale to 0-10000
        
        return hhi
    
    def _check_constraints_violations(self, portfolio: PortfolioAllocation) -> Dict[str, Any]:
        """Check for constraint violations"""
        violations = []
        warnings = []
        
        constraints = portfolio.constraints
        
        # Check sector concentration
        for sector, weight in portfolio.sector_allocation.items():
            if weight > constraints.get('max_sector_weight', 30):
                violations.append(f"Sector {sector} exceeds {constraints['max_sector_weight']}% limit: {weight:.1f}%")
        
        # Check single stock concentration
        for allocation in portfolio.allocations:
            if allocation['allocation_percent'] > constraints.get('max_stock_weight', 15):
                violations.append(f"{allocation['symbol']} exceeds single stock limit: {allocation['allocation_percent']:.1f}%")
        
        # Check minimum stock weight
        for allocation in portfolio.allocations:
            if allocation['allocation_percent'] < constraints.get('min_stock_weight', 2):
                warnings.append(f"{allocation['symbol']} below minimum weight: {allocation['allocation_percent']:.1f}%")
        
        return {
            'has_violations': len(violations) > 0,
            'violations': violations,
            'has_warnings': len(warnings) > 0,
            'warnings': warnings
        }
    
    def _generate_recommended_actions(self, portfolio: PortfolioAllocation) -> List[str]:
        """Generate recommended actions for portfolio management"""
        actions = []
        
        # Rebalancing recommendation
        actions.append(f"Rebalance portfolio {portfolio.rebalancing_frequency}")
        
        # Risk management actions
        if portfolio.portfolio_beta > 1.3:
            actions.append("Reduce high-beta stocks to lower portfolio risk")
        elif portfolio.portfolio_beta < 0.8:
            actions.append("Consider adding growth stocks to increase beta")
        
        # Diversification actions
        if self._calculate_diversification_score(portfolio.sector_allocation) < 70:
            actions.append("Increase sector diversification")
        
        # Liquidity actions
        if len(portfolio.allocations) > 20:
            actions.append("Consider consolidating to 15-20 core holdings")
        
        return actions
def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        import numpy as np
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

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
