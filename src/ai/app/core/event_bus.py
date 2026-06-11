from collections import defaultdict


class EventBus:

    """
    CENTRAL EVENT BUS
    """

    def __init__(self):

        self.listeners = defaultdict(list)

    # =================================================

    def subscribe(self, event_name, callback):

        self.listeners[event_name].append(
            callback
        )

    # =================================================

    def emit(self, event_name, data=None):

        callbacks = self.listeners.get(
            event_name,
            []
        )

        for callback in callbacks:

            try:

                callback(data or {})

            except Exception as e:

                print(
                    f"❌ EventBus error "
                    f"{event_name}: {e}"
                )


# =================================================
# GLOBAL SINGLETON
# =================================================

event_bus = EventBus()