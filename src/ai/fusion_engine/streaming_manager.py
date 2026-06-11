import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import math
import random

# -*- coding: utf-8 -*-
"""
Real-time data streaming manager
"""
import asyncio
import aiohttp
import websockets
import json
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime
import logging
from threading import Thread, Event
import time
import pandas as pd

logger = logging.getLogger(__name__)

class StreamingManager:
    """Manage real-time data streams"""
    
    def __init__(self, data_pipeline):
        self.data_pipeline = data_pipeline
        self.streams = {}
        self.subscribers = {}
        self.is_running = False
        self.stop_event = Event()
        self.stream_threads = []
        
        # WebSocket connections
        self.ws_connections = {}
        
        # Rate limiting
        self.last_request = {}
        self.request_queue = asyncio.Queue()
        
    def start_stream(self, symbol: str, source: str = 'auto'):
        """Start streaming data for a symbol"""
        if symbol in self.streams and self.streams[symbol]['active']:
            logger.warning(f"Stream already active for {symbol}")
            return
        
        # Determine best source
        if source == 'auto':
            source = self._select_best_source(symbol)
        
        stream_config = {
            'symbol': symbol,
            'source': source,
            'active': True,
            'start_time': datetime.now(),
            'last_update': None,
            'data_points': 0,
            'errors': 0
        }
        
        self.streams[symbol] = stream_config
        
        # Start streaming thread
        thread = Thread(
            target=self._stream_symbol,
            args=(symbol, source),
            daemon=True
        )
        thread.start()
        self.stream_threads.append(thread)
        
        logger.info(f"Started {source} stream for {symbol}")
    
    def stop_stream(self, symbol: str):
        """Stop streaming for a symbol"""
        if symbol in self.streams:
            self.streams[symbol]['active'] = False
            logger.info(f"Stopped stream for {symbol}")
    
    def stop_all_streams(self):
        """Stop all active streams"""
        for symbol in list(self.streams.keys()):
            self.stop_stream(symbol)
        self.stop_event.set()
        
        for thread in self.stream_threads:
            thread.join(timeout=2)
        
        self.streams.clear()
        logger.info("All streams stopped")
    
    def _select_best_source(self, symbol: str) -> str:
        """Select best streaming source for symbol"""
        # Check if symbol is Indian
        if symbol.endswith('.NS') or symbol.endswith('.BO'):
            # Indian stocks - use WebSocket if available
            return 'websocket'
        else:
            # US stocks - try Alpaca first
            if self.data_pipeline.config.api_keys.get('alpaca_key'):
                return 'alpaca_websocket'
            else:
                return 'yfinance_polling'
    
    def _stream_symbol(self, symbol: str, source: str):
        """Background thread for streaming symbol data"""
        while (symbol in self.streams and 
               self.streams[symbol]['active'] and 
               not self.stop_event.is_set()):
            
            try:
                if source == 'alpaca_websocket':
                    self._stream_alpaca_websocket(symbol)
                elif source == 'websocket':
                    self._stream_generic_websocket(symbol)
                elif source == 'yfinance_polling':
                    self._stream_yfinance_polling(symbol)
                else:
                    # Default polling
                    self._stream_polling(symbol, source)
                
                # Update stats
                if symbol in self.streams:
                    self.streams[symbol]['data_points'] += 1
                    self.streams[symbol]['last_update'] = datetime.now()
                
                # Rate limiting
                time.sleep(self._get_polling_interval(source))
                
            except Exception as e:
                logger.error(f"Stream error for {symbol}: {e}")
                if symbol in self.streams:
                    self.streams[symbol]['errors'] += 1
                
                # Exponential backoff
                time.sleep(min(60, 2 ** min(self.streams.get(symbol, {}).get('errors', 0), 5)))
    
    def _stream_alpaca_websocket(self, symbol: str):
        """Stream using Alpaca WebSocket"""
        # Implementation for Alpaca WebSocket
        pass
    
    def _stream_yfinance_polling(self, symbol: str):
        """Stream using Yahoo Finance polling"""
        try:
            # Get latest data
            data = self.data_pipeline.get_latest_data(symbol)
            
            if data is not None and not data.empty:
                # Notify subscribers
                self._notify_subscribers(symbol, data)
                
        except Exception as e:
            logger.error(f"YFinance polling error for {symbol}: {e}")
    
    def _stream_polling(self, symbol: str, source: str):
        """Generic polling method"""
        try:
            # Get data from pipeline
            end_date = datetime.now()
            start_date = end_date - timedelta(minutes=5)
            
            data = self.data_pipeline.get_historical_data(
                symbol, 
                start_date=start_date,
                end_date=end_date,
                force_refresh=True
            )
            
            if data is not None and not data.empty:
                latest = data.iloc[-1:]
                self._notify_subscribers(symbol, latest)
                
        except Exception as e:
            logger.error(f"Polling error for {symbol} from {source}: {e}")
    
    def _get_polling_interval(self, source: str) -> float:
        """Get polling interval based on source"""
        intervals = {
            'alpaca_websocket': 0.1,
            'websocket': 0.1,
            'yfinance_polling': 30.0,
            'default': 60.0
        }
        return intervals.get(source, intervals['default'])
    
    def subscribe(self, symbol: str, callback: Callable):
        """Subscribe to symbol updates"""
        if symbol not in self.subscribers:
            self.subscribers[symbol] = []
        
        if callback not in self.subscribers[symbol]:
            self.subscribers[symbol].append(callback)
            logger.info(f"New subscriber for {symbol}")
    
    def unsubscribe(self, symbol: str, callback: Callable):
        """Unsubscribe from symbol updates"""
        if symbol in self.subscribers and callback in self.subscribers[symbol]:
            self.subscribers[symbol].remove(callback)
            logger.info(f"Removed subscriber for {symbol}")
    
    def _notify_subscribers(self, symbol: str, data: pd.DataFrame):
        """Notify all subscribers of new data"""
        if symbol not in self.subscribers:
            return
        
        for callback in self.subscribers[symbol]:
            try:
                callback(symbol, data)
            except Exception as e:
                logger.error(f"Error in subscriber callback for {symbol}: {e}")
    
    def get_stream_stats(self) -> Dict[str, Any]:
        """Get streaming statistics"""
        active_streams = [s for s in self.streams.values() if s['active']]
        
        return {
            'active_streams': len(active_streams),
            'total_streams': len(self.streams),
            'total_subscribers': sum(len(subs) for subs in self.subscribers.values()),
            'streams': [
                {
                    'symbol': s['symbol'],
                    'source': s['source'],
                    'active': s['active'],
                    'data_points': s['data_points'],
                    'errors': s['errors'],
                    'uptime': str(datetime.now() - s['start_time']) if s['start_time'] else None
                }
                for s in self.streams.values()
            ]
        }

class WebSocketClient:
    """Generic WebSocket client for market data"""
    
    def __init__(self, url: str, api_key: str = None):
        self.url = url
        self.api_key = api_key
        self.connection = None
        self.is_connected = False
        self.message_handlers = []
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        
    async def connect(self):
        """Connect to WebSocket"""
        try:
            headers = {}
            if self.api_key:
                headers['Authorization'] = f'Bearer {self.api_key}'
            
            self.connection = await websockets.connect(
                self.url,
                extra_headers=headers
            )
            self.is_connected = True
            self.reconnect_attempts = 0
            logger.info(f"Connected to WebSocket: {self.url}")
            
            # Start listening
            asyncio.create_task(self._listen())
            
        except Exception as e:
            logger.error(f"WebSocket connection failed: {e}")
            await self._reconnect()
    
    async def _listen(self):
        """Listen for messages"""
        try:
            async for message in self.connection:
                await self._handle_message(message)
        except Exception as e:
            logger.error(f"WebSocket listen error: {e}")
            await self._reconnect()
    
    async def _handle_message(self, message: str):
        """Handle incoming message"""
        try:
            data = json.loads(message)
            
            # Notify all handlers
            for handler in self.message_handlers:
                try:
                    await handler(data)
                except Exception as e:
                    logger.error(f"Error in message handler: {e}")
                    
        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON message: {message[:100]}")
    
    async def send(self, data: dict):
        """Send data to WebSocket"""
        if self.is_connected and self.connection:
            try:
                message = json.dumps(data)
                await self.connection.send(message)
            except Exception as e:
                logger.error(f"WebSocket send error: {e}")
                await self._reconnect()
    
    async def _reconnect(self):
        """Attempt reconnection"""
        if self.reconnect_attempts >= self.max_reconnect_attempts:
            logger.error("Max reconnection attempts reached")
            return
        
        self.is_connected = False
        self.reconnect_attempts += 1
        
        wait_time = min(30, 2 ** self.reconnect_attempts)  # Exponential backoff
        logger.info(f"Reconnecting in {wait_time} seconds (attempt {self.reconnect_attempts})")
        
        await asyncio.sleep(wait_time)
        
        try:
            await self.connect()
        except Exception as e:
            logger.error(f"Reconnection failed: {e}")
    
    def add_handler(self, handler: Callable):
        """Add message handler"""
        if handler not in self.message_handlers:
            self.message_handlers.append(handler)
    
    def remove_handler(self, handler: Callable):
        """Remove message handler"""
        if handler in self.message_handlers:
            self.message_handlers.remove(handler)
    
    async def disconnect(self):
        """Disconnect from WebSocket"""
        if self.connection:
            await self.connection.close()
            self.is_connected = False
            logger.info("WebSocket disconnected")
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
