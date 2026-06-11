from datetime import datetime

from src.ai.app.core.app_state import (
    app_state
)


class SystemLogger:

    """
    CENTRAL AI SYSTEM LOGGER
    """

    def __init__(self):

        self.max_logs = 500

    # =================================================
    # LOG
    # =================================================

    def log(self, category, message):

        timestamp = datetime.now().strftime(
            "%H:%M:%S"
        )

        entry = {
            "timestamp": timestamp,
            "category": category,
            "message": message
        }

        # -------------------------------------------------
        # STORE
        # -------------------------------------------------

        app_state.system_logs.append(entry)

        # -------------------------------------------------
        # LIMIT
        # -------------------------------------------------

        if len(app_state.system_logs) > self.max_logs:

            app_state.system_logs.pop(0)

        # -------------------------------------------------
        # CONSOLE OUTPUT
        # -------------------------------------------------

        print(
            f"[{timestamp}] "
            f"[{category}] "
            f"{message}"
        )


# -------------------------------------------------
# GLOBAL LOGGER
# -------------------------------------------------

system_logger = SystemLogger()