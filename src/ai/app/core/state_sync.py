from src.ai.app.core.event_bus import (
    event_bus
)

from src.ai.app.core.events import (
    POSITION_OPENED,
    POSITION_UPDATED,
    POSITION_CLOSED,
    AI_ANALYSIS
)

from src.ai.app.core.app_state import (
    app_state
)


class StateSync:

    """
    BACKEND → APPSTATE SYNC
    """

    def __init__(self):

        self.attach()

    # =================================================

    def attach(self):

        event_bus.subscribe(
            POSITION_OPENED,
            self.on_position_opened
        )

        event_bus.subscribe(
            POSITION_UPDATED,
            self.on_position_updated
        )

        event_bus.subscribe(
            POSITION_CLOSED,
            self.on_position_closed
        )

        event_bus.subscribe(
            AI_ANALYSIS,
            self.on_ai_analysis
        )

        print(
            "✅ StateSync attached"
        )

    # =================================================

    def on_position_opened(self, data):

        app_state.active_positions.append(
            data
        )

        app_state.add_trade_event({
            "type": "POSITION_OPENED",
            "data": data
        })

    # =================================================

    def on_position_updated(self, data):

        symbol = data.get("symbol")

        for position in app_state.active_positions:

            if position.get("symbol") == symbol:

                position.update(data)

                break

    # =================================================

    def on_position_closed(self, data):

        symbol = data.get("symbol")

        app_state.active_positions = [

            p for p in app_state.active_positions

            if p.get("symbol") != symbol
        ]

        app_state.add_trade_event({
            "type": "POSITION_CLOSED",
            "data": data
        })

    # =================================================

    def on_ai_analysis(self, data):

        message = data.get(
            "message",
            ""
        )

        app_state.add_ai_event(
            message
        )


# =================================================
# GLOBAL SINGLETON
# =================================================

state_sync = StateSync()