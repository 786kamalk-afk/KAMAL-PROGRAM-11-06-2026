from dataclasses import dataclass
from typing import Dict, Any


# =========================================================
# BROKER CONFIG
# =========================================================

@dataclass
class BrokerageConfig:

    broker_name: str = "Kotak"

    # -----------------------------------------------------

    options_buy_brokerage: float = 0

    options_sell_brokerage: float = 0

    futures_brokerage: float = 20

    equity_intraday_brokerage: float = 20

    # -----------------------------------------------------

    slippage_per_order: float = 8

    # -----------------------------------------------------

    stt_enabled: bool = True

    gst_enabled: bool = True

    exchange_charges_enabled: bool = True

    sebi_charges_enabled: bool = True

    stamp_duty_enabled: bool = True


# =========================================================
# COST MODEL ENGINE
# =========================================================

class CostModelEngine:

    """
    =====================================================
    ADVANCED COST GOVERNANCE ENGINE
    =====================================================

    Responsibilities:
    - brokerage
    - slippage
    - taxes
    - exchange charges
    - net pnl
    - cost efficiency
    - capital friction awareness
    """

    def __init__(self):

        self.config = BrokerageConfig()

        print(
            "💰 CostModelEngine initialized"
        )

    # =====================================================
    # CONFIG UPDATE
    # =====================================================

    def update_config(
        self,
        **kwargs
    ):

        for key, value in kwargs.items():

            if hasattr(self.config, key):

                setattr(
                    self.config,
                    key,
                    value
                )

        print(
            "⚙️ Brokerage config updated"
        )

    # =====================================================
    # ESTIMATE COST
    # =====================================================

    def estimate_trade_cost(
        self,
        trade_type: str,
        quantity: int,
        entry_price: float,
        exit_price: float
    ) -> Dict[str, Any]:

        turnover = (
            (entry_price + exit_price)
            * quantity
        )

        # -------------------------------------------------
        # BROKERAGE
        # -------------------------------------------------

        brokerage = self._calculate_brokerage(
            trade_type
        )

        # -------------------------------------------------
        # SLIPPAGE
        # -------------------------------------------------

        slippage = (
            self.config.slippage_per_order
            * 2
        )

        # -------------------------------------------------
        # STT
        # -------------------------------------------------

        stt = 0

        if self.config.stt_enabled:

            stt = turnover * 0.0005

        # -------------------------------------------------
        # GST
        # -------------------------------------------------

        gst = 0

        if self.config.gst_enabled:

            gst = (
                brokerage
                + slippage
            ) * 0.18

        # -------------------------------------------------
        # EXCHANGE CHARGES
        # -------------------------------------------------

        exchange_charges = 0

        if self.config.exchange_charges_enabled:

            exchange_charges = (
                turnover * 0.000035
            )

        # -------------------------------------------------
        # SEBI
        # -------------------------------------------------

        sebi = 0

        if self.config.sebi_charges_enabled:

            sebi = turnover * 0.000001

        # -------------------------------------------------
        # STAMP DUTY
        # -------------------------------------------------

        stamp = 0

        if self.config.stamp_duty_enabled:

            stamp = turnover * 0.00003

        # -------------------------------------------------
        # TOTAL
        # -------------------------------------------------

        total_cost = (
            brokerage
            + slippage
            + stt
            + gst
            + exchange_charges
            + sebi
            + stamp
        )

        return {

            "turnover": round(turnover, 2),

            "brokerage": round(
                brokerage,
                2
            ),

            "slippage": round(
                slippage,
                2
            ),

            "stt": round(
                stt,
                2
            ),

            "gst": round(
                gst,
                2
            ),

            "exchange_charges": round(
                exchange_charges,
                2
            ),

            "sebi_charges": round(
                sebi,
                2
            ),

            "stamp_duty": round(
                stamp,
                2
            ),

            "total_cost": round(
                total_cost,
                2
            )
        }

    # =====================================================
    # NET PNL
    # =====================================================

    def calculate_net_pnl(
        self,
        gross_pnl: float,
        cost_breakdown: Dict[str, Any]
    ) -> Dict[str, Any]:

        total_cost = cost_breakdown.get(
            "total_cost",
            0
        )

        net_pnl = gross_pnl - total_cost

        return {

            "gross_pnl": round(
                gross_pnl,
                2
            ),

            "total_cost": round(
                total_cost,
                2
            ),

            "net_pnl": round(
                net_pnl,
                2
            )
        }

    # =====================================================
    # COST EFFICIENCY
    # =====================================================

    def is_trade_cost_efficient(
        self,
        expected_edge: float,
        estimated_cost: float
    ) -> bool:

        if estimated_cost <= 0:

            return True

        efficiency_ratio = (
            expected_edge
            / estimated_cost
        )

        return efficiency_ratio >= 2.5

    # =====================================================
    # BROKERAGE
    # =====================================================

    def _calculate_brokerage(
        self,
        trade_type: str
    ) -> float:

        trade_type = trade_type.lower()

        if trade_type == "options":

            return (
                self.config.options_buy_brokerage
                +
                self.config.options_sell_brokerage
            )

        if trade_type == "futures":

            return (
                self.config.futures_brokerage
                * 2
            )

        if trade_type == "equity_intraday":

            return (
                self.config.equity_intraday_brokerage
                * 2
            )

        return 0

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_cost_model_snapshot(self):

        return {

            "broker": self.config.broker_name,

            "options_buy_brokerage":
                self.config.options_buy_brokerage,

            "options_sell_brokerage":
                self.config.options_sell_brokerage,

            "slippage_per_order":
                self.config.slippage_per_order,

            "stt_enabled":
                self.config.stt_enabled,

            "gst_enabled":
                self.config.gst_enabled
        }


# =========================================================
# GLOBAL SINGLETON
# =========================================================

cost_model_engine = CostModelEngine()