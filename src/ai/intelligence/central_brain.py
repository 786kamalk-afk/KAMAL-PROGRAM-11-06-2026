"""
CENTRAL MANAGER - SYSTEM COORDINATION ONLY
===========================================
V1.0 PURE COORDINATOR

🔥 ROLE:
- Startup coordination
- Runtime coordination
- Service registry
- System monitoring

🔥 NOT:
- NO execution authority
- NO broker calls
- NO position management
- NO PnL tracking
- NO duplicate scan loops
"""

import asyncio
import threading
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class ServiceRegistry:
    """Simple service registry for runtime coordination"""
    
    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._status: Dict[str, str] = {}
        self._start_times: Dict[str, datetime] = {}
    
    def register(self, name: str, service: Any) -> None:
        self._services[name] = service
        self._status[name] = "REGISTERED"
        self._start_times[name] = datetime.now()
        print(f"   ✅ Service registered: {name}")
    
    def get(self, name: str) -> Optional[Any]:
        return self._services.get(name)
    
    def set_status(self, name: str, status: str) -> None:
        self._status[name] = status
    
    def get_status(self, name: str) -> str:
        return self._status.get(name, "UNKNOWN")
    
    def get_all_services(self) -> Dict[str, Any]:
        return self._services.copy()
    
    def get_all_status(self) -> Dict[str, str]:
        return self._status.copy()


class SystemMonitor:
    """System monitoring – NO execution, NO positions"""
    
    def __init__(self):
        self._running = False
        self._monitor_thread = None
        self._stats = {
            "start_time": datetime.now().isoformat(),
            "heartbeat_count": 0,
            "last_heartbeat": None,
            "active_threads": 0
        }
        print("   ✅ SystemMonitor initialized")
    
    def start_monitoring(self):
        """Start monitoring thread (does NOT run scan loops)"""
        if self._running:
            return
        self._running = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        print("   ✅ SystemMonitor thread started")
    
    def stop_monitoring(self):
        self._running = False
        print("   ✅ SystemMonitor stopped")
    
    def _monitor_loop(self):
        while self._running:
            time.sleep(5)  # Monitor every 5 seconds
            self._stats["heartbeat_count"] += 1
            self._stats["last_heartbeat"] = datetime.now().isoformat()
            self._stats["active_threads"] = threading.active_count()
    
    def get_stats(self) -> Dict:
        return self._stats.copy()


class CentralManager:
    """
    CENTRAL MANAGER – PURE COORDINATION
    🔥 NO execution, NO broker, NO positions, NO PnL
    """
    
    def __init__(self):
        self.version = "CENTRAL_MANAGER_V1.0_PURE_COORDINATOR"
        self.registry = ServiceRegistry()
        self.monitor = SystemMonitor()
        
        # Runtime flags
        self._running = False
        self._coordinator_thread = None
        
        print("\n" + "="*80)
        print("🔥 CENTRAL MANAGER V1.0 – PURE COORDINATION")
        print("="*80)
        print(f"   Version: {self.version}")
        print(f"   Role: startup, runtime coordination, service registry, monitoring")
        print(f"   🔥 NO execution, NO broker, NO positions, NO PnL")
        print("="*80 + "\n")
    
    # ======================================================================
    # SERVICE REGISTRATION & COORDINATION
    # ======================================================================
    
    def register_service(self, name: str, service: Any) -> None:
        """Register a service for coordination"""
        self.registry.register(name, service)
        self._initialize_service(name, service)
    
    def _initialize_service(self, name: str, service: Any) -> None:
        """Initialize service if it has standard methods"""
        try:
            if hasattr(service, 'start'):
                service.start()
                self.registry.set_status(name, "STARTED")
                print(f"   ✅ Service '{name}' started")
            else:
                self.registry.set_status(name, "READY")
        except Exception as e:
            logger.error(f"Failed to initialize service '{name}': {e}")
            self.registry.set_status(name, "ERROR")
    
    def get_service(self, name: str) -> Optional[Any]:
        return self.registry.get(name)
    
    def get_service_status(self, name: str) -> str:
        return self.registry.get_status(name)
    
    def get_all_services_status(self) -> Dict[str, str]:
        return self.registry.get_all_status()
    
    # ======================================================================
    # RUNTIME COORDINATION
    # ======================================================================
    
    def start(self):
        """Start the central manager coordination"""
        if self._running:
            print("⚠️ CentralManager already running")
            return
        
        self._running = True
        self.monitor.start_monitoring()
        
        # Start coordination thread (monitoring only, no execution)
        self._coordinator_thread = threading.Thread(target=self._coordination_loop, daemon=True)
        self._coordinator_thread.start()
        
        print(f"✅ CentralManager started – pure coordination (ID: {id(self)})")
    
    def stop(self):
        """Stop coordination"""
        self._running = False
        self.monitor.stop_monitoring()
        print("✅ CentralManager stopped")
    
    def _coordination_loop(self):
        """Coordination loop – heartbeat & service health checks (NO execution)"""
        heartbeat_interval = 10
        while self._running:
            time.sleep(heartbeat_interval)
            self._heartbeat()
    
    def _heartbeat(self):
        """Emit heartbeat – no execution, just logging"""
        status_summary = {
            "timestamp": datetime.now().isoformat(),
            "services": self.registry.get_all_status(),
            "monitor_stats": self.monitor.get_stats(),
            "coordinator_running": self._running
        }
        logger.debug(f"CentralManager heartbeat: {status_summary['timestamp']}")
        # Optional: emit to runtime_bridge if needed
        try:
            from src.ai.app.core.runtime_bridge import runtime_bridge
            if runtime_bridge:
                runtime_bridge.emit_system_status(status_summary)
        except Exception:
            pass
    
    def get_system_status(self) -> Dict:
        """Get complete system status (read-only)"""
        return {
            "version": self.version,
            "running": self._running,
            "services": self.registry.get_all_status(),
            "monitor": self.monitor.get_stats(),
            "timestamp": datetime.now().isoformat()
        }
    
    # ======================================================================
    # NO EXECUTION METHODS – BLOCKED
    # ======================================================================
    
    def execute_trade(self, *args, **kwargs):
        """🔥 BLOCKED – CentralManager has NO execution authority"""
        logger.error("CentralManager.execute_trade() called – BLOCKED (no execution authority)")
        return {"status": "BLOCKED", "reason": "CentralManager has no execution authority"}
    
    def place_order(self, *args, **kwargs):
        """🔥 BLOCKED – CentralManager has NO broker access"""
        logger.error("CentralManager.place_order() called – BLOCKED")
        return {"status": "BLOCKED", "reason": "CentralManager has no broker access"}
    
    def update_position(self, *args, **kwargs):
        """🔥 BLOCKED – CentralManager has NO position management"""
        logger.error("CentralManager.update_position() called – BLOCKED")
        return {"status": "BLOCKED", "reason": "CentralManager has no position authority"}
    
    def get_pnl(self, *args, **kwargs):
        """🔥 BLOCKED – CentralManager does NOT track PnL"""
        logger.error("CentralManager.get_pnl() called – BLOCKED")
        return {"status": "BLOCKED", "reason": "PnL tracking not in CentralManager"}


# ======================================================================
# GLOBAL SINGLETON INSTANCE
# ======================================================================

_central_manager_instance = None

def get_central_manager() -> CentralManager:
    global _central_manager_instance
    if _central_manager_instance is None:
        _central_manager_instance = CentralManager()
    return _central_manager_instance


# ======================================================================
# CONVENIENCE FUNCTION
# ======================================================================

def start_coordination():
    """Start central coordination (used at system startup)"""
    manager = get_central_manager()
    manager.start()
    return manager