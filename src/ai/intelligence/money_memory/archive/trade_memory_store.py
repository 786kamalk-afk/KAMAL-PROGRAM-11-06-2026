"""
TRADE MEMORY STORE
🧠 AI KA "DIMAG KA HARD DISK"
ROLE: Raw data store, immutable record
FIXED: Handles empty db_path, always uses project root as fallback
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, Any, List
from dataclasses import dataclass, asdict


def _get_project_root() -> str:
    """Navigate up from this file to find the project root (where 'src' lives)."""
    current = os.path.dirname(os.path.abspath(__file__))
    # Path: .../project_root/src/ai/intelligence/money_memory/trade_memory_store.py
    # Go up 4 levels → project_root
    for _ in range(4):
        current = os.path.dirname(current)
    return current


PROJECT_ROOT = _get_project_root()
DEFAULT_DB_PATH = os.path.join(PROJECT_ROOT, "trade_memory.db")


@dataclass
class TradeMemory:
    """Immutable trade record - kabhi overwrite nahi"""
    trade_id: str
    timestamp: str
    segment: str          # INDEX, EQUITY, COMMODITY
    market: str           # NIFTY, CRUDEOIL, GOLD
    strategy: str         # IRON_CONDOR, CALL_BUY, etc
    direction: str        # BULLISH, BEARISH, NEUTRAL
    strike: str
    entry_price: float
    exit_price: float
    stop_loss: float
    target_1: float
    target_2: float
    pnl_amount: float
    pnl_percent: float
    result: str           # WIN, LOSS, SCRATCH
    exit_reason: str
    edge_score: float
    time_regime: str
    market_mood: str
    volatility: float
    context_snapshot: Dict[str, Any]


class TradeMemoryStore:
    """Hard disk for AI's experience - SINGLE DB at project root"""

    def __init__(self, db_path: str = None):
        """
        Args:
            db_path: Optional custom path. If None or empty → project_root/trade_memory.db
        """
        # Normalise db_path: if None or empty string → use default
        if not db_path:
            self.db_path = DEFAULT_DB_PATH
        else:
            self.db_path = db_path

        # Ensure directory exists (skip if db_path has no directory part)
        dir_name = os.path.dirname(self.db_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)

        self._init_database()
        print(f"📁 TradeMemoryStore using database: {self.db_path}")

    def _init_database(self):
        """Create database if not exists"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                trade_id TEXT PRIMARY KEY,
                timestamp TEXT,
                segment TEXT,
                market TEXT,
                strategy TEXT,
                direction TEXT,
                strike TEXT,
                entry_price REAL,
                exit_price REAL,
                stop_loss REAL,
                target_1 REAL,
                target_2 REAL,
                pnl_amount REAL,
                pnl_percent REAL,
                result TEXT,
                exit_reason TEXT,
                edge_score REAL,
                time_regime TEXT,
                market_mood TEXT,
                volatility REAL,
                context_snapshot TEXT
            )
        ''')

        # Indexes for fast queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_segment ON trades(segment)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_strategy ON trades(strategy)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_result ON trades(result)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_time_regime ON trades(time_regime)')

        conn.commit()
        conn.close()

    def store_trade(self, trade: TradeMemory):
        """Store trade - IMMUTABLE, no overwrite"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO trades VALUES (
                :trade_id, :timestamp, :segment, :market, :strategy, :direction,
                :strike, :entry_price, :exit_price, :stop_loss, :target_1,
                :target_2, :pnl_amount, :pnl_percent, :result, :exit_reason,
                :edge_score, :time_regime, :market_mood, :volatility, :context_snapshot
            )
        ''', {
            **asdict(trade),
            'context_snapshot': json.dumps(trade.context_snapshot)
        })

        conn.commit()
        conn.close()
        print(f"📦 MEMORY: Trade {trade.trade_id} stored")

    def get_all_trades(self) -> List[TradeMemory]:
        """Get all trades from memory"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM trades ORDER BY timestamp DESC')
        rows = cursor.fetchall()

        trades = []
        for row in rows:
            trade = TradeMemory(
                trade_id=row['trade_id'],
                timestamp=row['timestamp'],
                segment=row['segment'],
                market=row['market'],
                strategy=row['strategy'],
                direction=row['direction'],
                strike=row['strike'],
                entry_price=row['entry_price'],
                exit_price=row['exit_price'],
                stop_loss=row['stop_loss'],
                target_1=row['target_1'],
                target_2=row['target_2'],
                pnl_amount=row['pnl_amount'],
                pnl_percent=row['pnl_percent'],
                result=row['result'],
                exit_reason=row['exit_reason'],
                edge_score=row['edge_score'],
                time_regime=row['time_regime'],
                market_mood=row['market_mood'],
                volatility=row['volatility'],
                context_snapshot=json.loads(row['context_snapshot'])
            )
            trades.append(trade)

        conn.close()
        return trades

    def get_trades_by_segment(self, segment: str) -> List[TradeMemory]:
        """Get trades by market segment"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM trades WHERE segment = ? ORDER BY timestamp DESC',
            (segment,)
        )
        rows = cursor.fetchall()
        trades = [self._row_to_trade(row) for row in rows]
        conn.close()
        return trades

    def get_trades_by_strategy(self, strategy: str) -> List[TradeMemory]:
        """Get trades by strategy"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM trades WHERE strategy = ? ORDER BY timestamp DESC',
            (strategy,)
        )
        rows = cursor.fetchall()
        trades = [self._row_to_trade(row) for row in rows]
        conn.close()
        return trades

    def _row_to_trade(self, row) -> TradeMemory:
        """Convert SQL row to TradeMemory object"""
        return TradeMemory(
            trade_id=row['trade_id'],
            timestamp=row['timestamp'],
            segment=row['segment'],
            market=row['market'],
            strategy=row['strategy'],
            direction=row['direction'],
            strike=row['strike'],
            entry_price=row['entry_price'],
            exit_price=row['exit_price'],
            stop_loss=row['stop_loss'],
            target_1=row['target_1'],
            target_2=row['target_2'],
            pnl_amount=row['pnl_amount'],
            pnl_percent=row['pnl_percent'],
            result=row['result'],
            exit_reason=row['exit_reason'],
            edge_score=row['edge_score'],
            time_regime=row['time_regime'],
            market_mood=row['market_mood'],
            volatility=row['volatility'],
            context_snapshot=json.loads(row['context_snapshot'])
        )

    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM trades')
        total_trades = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM trades WHERE result = "WIN"')
        wins = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM trades WHERE result = "LOSS"')
        losses = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(DISTINCT strategy) FROM trades')
        strategies = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(DISTINCT segment) FROM trades')
        segments = cursor.fetchone()[0]

        conn.close()

        return {
            "total_trades": total_trades,
            "wins": wins,
            "losses": losses,
            "win_rate": round((wins / total_trades * 100), 2) if total_trades > 0 else 0,
            "unique_strategies": strategies,
            "segments_traded": segments,
            "memory_size": f"{total_trades * 0.5:.1f}KB",
            "database_path": self.db_path
        }