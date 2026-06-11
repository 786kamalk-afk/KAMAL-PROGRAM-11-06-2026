from typing import Dict, Any
from datetime import datetime
import threading
import traceback
import time
import os
import psutil

# =========================================================
# MASTER AI
# =========================================================

from src.ai.master.master_ai_governor import (
    master_ai_governor
)

# =========================================================
# OLD / EXISTING AI BRAINS
# =========================================================

try:

    from src.ai.central_brain.central_brain import (
        central_brain
    )

except:

    central_brain = None

# ---------------------------------------------------------

try:

    from src.ai.options.options_money_brain import (
        options_money_brain
    )

except:

    options_money_brain = None

# ---------------------------------------------------------

try:

    from src.ai.scan.scan_engine import (
        scan_engine
    )

except:

    scan_engine = None

# ---------------------------------------------------------

try:

    from src.ai.scan.scan_loop import (
        scan_loop
    )

except:

    scan_loop = None

# =========================================================
# GOVERNANCE
# =========================================================

from src.ai.governance.execution_governance_hub import (
    execution_governance_hub
)

# =========================================================
# MEMORY
# =========================================================

from src.ai.memory.structured_memory_engine import (
    structured_memory_engine
)

# =========================================================
# COGNITION
# =========================================================

from src.ai.cognition.groq_cognitive_layer import (
    groq_cognitive_layer
)

from src.ai.cognition.multi_ai_council import (
    multi_ai_council
)

# =========================================================
# RESEARCH
# =========================================================

from src.ai.research.strategy_research_lab import (
    strategy_research_lab
)

from src.ai.research.strategy_promotion_engine import (
    strategy_promotion_engine
)

from src.ai.research.live_execution_promotion_bridge import (
    live_execution_promotion_bridge
)

# =========================================================
# PAPER
# =========================================================

from src.ai.paper.paper_trading_arena import (
    paper_trading_arena
)

# =========================================================
# EVOLUTION
# =========================================================

from src.ai.evolution.autonomous_evolution_cycle import (
    autonomous_evolution_cycle
)

# =========================================================
# TRADER DESK
# =========================================================

from src.ai.trader.trader_ai_desk import (
    trader_ai_desk
)

# =========================================================
# POSITION GOVERNANCE
# =========================================================

from src.ai.position.position_lifecycle_governor import (
    position_lifecycle_governor
)

# =========================================================
# OBSERVABILITY
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================


class AIOperatingSystem:

    """
    =====================================================
    AI OPERATING SYSTEM
    =====================================================

    FUTURISTIC CENTRAL ORCHESTRATOR

    Responsibilities:
    - system boot
    - runtime orchestration
    - old AI integration
    - AI synchronization
    - heartbeat monitoring
    - health governance
    - emergency recovery
    - runtime cognition
    - observability
    - institutional stability
    """

    def __init__(self):

        # =================================================
        # SYSTEM STATE
        # =================================================

        self.booted = False

        self.running = False

        self.system_mode = "INIT"

        self.last_heartbeat = None

        self.start_time = None

        self.emergency_mode = False

        self.recovery_mode = False

        # =================================================
        # RUNTIME THREADS
        # =================================================

        self.heartbeat_thread = None

        self.health_thread = None

        self.sync_thread = None

        self.recovery_thread = None

        # =================================================
        # REGISTRY
        # =================================================

        self.ai_registry = {}

        self.runtime_state = {}

        self.health_registry = {}

        self.system_alerts = []

        self.recovery_history = []

        # =================================================
        # HEARTBEAT CONFIG
        # =================================================

        self.heartbeat_interval = 10

        self.health_interval = 20

        self.sync_interval = 15

        print(
            "🧠 AI OPERATING SYSTEM initialized"
        )

    # =====================================================
    # BOOT SYSTEM
    # =====================================================

    def boot_system(self):

        try:

            self.system_mode = "BOOTING"

            self.start_time = self._timestamp()

            print("\n" + "=" * 90)
            print("🚀 BOOTING AI OPERATING SYSTEM")
            print("=" * 90)

            # =================================================
            # REGISTER ALL SYSTEMS
            # =================================================

            self._register_systems()

            # =================================================
            # START OLD AI SYSTEMS
            # =================================================

            self._start_legacy_ai()

            # =================================================
            # START CORE SYSTEMS
            # =================================================

            self._start_core_systems()

            # =================================================
            # START HEARTBEATS
            # =================================================

            self._start_heartbeat_system()

            # =================================================
            # START HEALTH MONITOR
            # =================================================

            self._start_health_monitor()

            # =================================================
            # START SYNCHRONIZATION
            # =================================================

            self._start_runtime_sync()

            # =================================================
            # START EVOLUTION
            # =================================================

            autonomous_evolution_cycle.start_evolution_cycle()

            # =================================================
            # FINALIZE
            # =================================================

            self.booted = True

            self.running = True

            self.system_mode = "LIVE"

            runtime_bridge.emit_ai_analysis(

                source="AI-OS",

                category="BOOT",

                message=(
                    "AI Operating System LIVE"
                )
            )

            print("=" * 90)
            print("✅ AI OPERATING SYSTEM LIVE")
            print("=" * 90 + "\n")

            return {

                "success": True,

                "mode":
                    self.system_mode
            }

        except Exception as e:

            traceback.print_exc()

            return {

                "success": False,

                "reason": str(e)
            }

    # =====================================================
    # REGISTER SYSTEMS
    # =====================================================

    def _register_systems(self):

        self.ai_registry = {

            # -------------------------------------------------
            # OLD AI
            # -------------------------------------------------

            "CentralBrain":
                central_brain,

            "OptionsMoneyBrain":
                options_money_brain,

            "ScanEngine":
                scan_engine,

            "ScanLoop":
                scan_loop,

            # -------------------------------------------------
            # NEW AI
            # -------------------------------------------------

            "MasterAI":
                master_ai_governor,

            "GovernanceHub":
                execution_governance_hub,

            "StructuredMemory":
                structured_memory_engine,

            "GroqLayer":
                groq_cognitive_layer,

            "MultiCouncil":
                multi_ai_council,

            "StrategyLab":
                strategy_research_lab,

            "PromotionEngine":
                strategy_promotion_engine,

            "LiveBridge":
                live_execution_promotion_bridge,

            "PaperArena":
                paper_trading_arena,

            "EvolutionCycle":
                autonomous_evolution_cycle,

            "TraderDesk":
                trader_ai_desk,

            "PositionGovernor":
                position_lifecycle_governor
        }

        print("\n🧠 REGISTERED AI SYSTEMS:\n")

        for name in self.ai_registry:

            print(f"   ✅ {name}")

    # =====================================================
    # START LEGACY AI
    # =====================================================

    def _start_legacy_ai(self):

        print("\n⚡ STARTING LEGACY AI SYSTEMS\n")

        try:

            if central_brain:

                print(
                    "   🧠 CentralBrain ACTIVE"
                )

        except:

            pass

        try:

            if options_money_brain:

                print(
                    "   💰 OptionsMoneyBrain ACTIVE"
                )

        except:

            pass

        try:

            if scan_engine:

                print(
                    "   🔍 ScanEngine ACTIVE"
                )

        except:

            pass

        try:

            if scan_loop:

                print(
                    "   🔄 ScanLoop ACTIVE"
                )

        except:

            pass

    # =====================================================
    # START CORE SYSTEMS
    # =====================================================

    def _start_core_systems(self):

        print("\n🚀 STARTING CORE AI SYSTEMS\n")

        for name, system in self.ai_registry.items():

            if system:

                self.health_registry[name] = {

                    "status": "ONLINE",

                    "last_seen":
                        self._timestamp(),

                    "heartbeat": True
                }

                print(f"   ✅ {name} ONLINE")

            else:

                self.health_registry[name] = {

                    "status": "OFFLINE",

                    "heartbeat": False
                }

                print(f"   ❌ {name} OFFLINE")

    # =====================================================
    # HEARTBEAT SYSTEM
    # =====================================================

    def _start_heartbeat_system(self):

        def heartbeat_loop():

            while self.running:

                try:

                    self.last_heartbeat = (
                        self._timestamp()
                    )

                    for name in self.health_registry:

                        self.health_registry[
                            name
                        ]["last_seen"] = (
                            self._timestamp()
                        )

                    runtime_bridge.emit_ai_analysis(

                        source="AI-OS",

                        category="HEARTBEAT",

                        message="Heartbeat OK"
                    )

                    time.sleep(
                        self.heartbeat_interval
                    )

                except Exception as e:

                    traceback.print_exc()

        self.heartbeat_thread = threading.Thread(

            target=heartbeat_loop,

            daemon=True
        )

        self.heartbeat_thread.start()

    # =====================================================
    # HEALTH MONITOR
    # =====================================================

    def _start_health_monitor(self):

        def health_loop():

            while self.running:

                try:

                    cpu = psutil.cpu_percent()

                    memory = psutil.virtual_memory().percent

                    # -------------------------------------------------

                    self.runtime_state.update({

                        "cpu":
                            cpu,

                        "memory":
                            memory,

                        "last_health_check":
                            self._timestamp()
                    })

                    # -------------------------------------------------

                    if cpu >= 90:

                        self._raise_alert(
                            "HIGH_CPU_USAGE"
                        )

                    if memory >= 90:

                        self._raise_alert(
                            "HIGH_MEMORY_USAGE"
                        )

                    # -------------------------------------------------

                    runtime_bridge.emit_ai_analysis(

                        source="AI-OS",

                        category="HEALTH",

                        message=(
                            f"CPU={cpu}% | "
                            f"RAM={memory}%"
                        )
                    )

                    time.sleep(
                        self.health_interval
                    )

                except Exception as e:

                    traceback.print_exc()

        self.health_thread = threading.Thread(

            target=health_loop,

            daemon=True
        )

        self.health_thread.start()

    # =====================================================
    # SYNCHRONIZATION
    # =====================================================

    def _start_runtime_sync(self):

        def sync_loop():

            while self.running:

                try:

                    snapshot = {

                        "master_ai":
                            master_ai_governor
                            .get_master_snapshot(),

                        "memory":
                            structured_memory_engine
                            .get_memory_snapshot(),

                        "council":
                            multi_ai_council
                            .get_council_snapshot(),

                        "evolution":
                            autonomous_evolution_cycle
                            .get_evolution_snapshot(),

                        "paper":
                            paper_trading_arena
                            .get_arena_snapshot(),

                        "live":
                            live_execution_promotion_bridge
                            .get_live_runtime_snapshot()
                    }

                    self.runtime_state[
                        "system_snapshot"
                    ] = snapshot

                    runtime_bridge.emit_ai_analysis(

                        source="AI-OS",

                        category="SYNC",

                        message=(
                            "AI synchronization complete"
                        )
                    )

                    time.sleep(
                        self.sync_interval
                    )

                except Exception as e:

                    traceback.print_exc()

        self.sync_thread = threading.Thread(

            target=sync_loop,

            daemon=True
        )

        self.sync_thread.start()

    # =====================================================
    # ALERTS
    # =====================================================

    def _raise_alert(
        self,
        alert
    ):

        self.system_alerts.append({

            "alert":
                alert,

            "timestamp":
                self._timestamp()
        })

        runtime_bridge.emit_ai_analysis(

            source="AI-OS",

            category="ALERT",

            message=alert
        )

    # =====================================================
    # RECOVERY
    # =====================================================

    def trigger_recovery(
        self,
        reason: str
    ):

        self.recovery_mode = True

        runtime_bridge.emit_ai_analysis(

            source="AI-OS",

            category="RECOVERY",

            message=(
                f"Recovery triggered | "
                f"{reason}"
            )
        )

        self.recovery_history.append({

            "reason":
                reason,

            "timestamp":
                self._timestamp()
        })

        return {

            "success": True
        }

    # =====================================================
    # EMERGENCY MODE
    # =====================================================

    def activate_emergency_mode(
        self,
        reason: str
    ):

        self.emergency_mode = True

        self.system_mode = "EMERGENCY"

        autonomous_evolution_cycle.emergency_lockdown_system(
            reason
        )

        runtime_bridge.emit_ai_analysis(

            source="AI-OS",

            category="EMERGENCY",

            message=(
                f"Emergency mode | "
                f"{reason}"
            )
        )

        return {

            "success": True
        }

    # =====================================================
    # SHUTDOWN
    # =====================================================

    def shutdown_system(self):

        self.running = False

        self.system_mode = "SHUTDOWN"

        autonomous_evolution_cycle.stop_evolution_cycle()

        runtime_bridge.emit_ai_analysis(

            source="AI-OS",

            category="SHUTDOWN",

            message="AI-OS shutdown"
        )

        return {

            "success": True
        }

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_system_snapshot(self):

        uptime = "UNKNOWN"

        return {

            "booted":
                self.booted,

            "running":
                self.running,

            "mode":
                self.system_mode,

            "heartbeat":
                self.last_heartbeat,

            "systems":
                len(self.ai_registry),

            "alerts":
                len(self.system_alerts),

            "recovery_events":
                len(self.recovery_history),

            "runtime_state":
                self.runtime_state
        }

    # =====================================================
    # TIMESTAMP
    # =====================================================

    def _timestamp(self):

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


# =========================================================
# GLOBAL SINGLETON
# =========================================================

ai_operating_system = (
    AIOperatingSystem()
)