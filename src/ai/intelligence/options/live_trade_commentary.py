class LiveTradeCommentary:
    """
    Human-style trader language.
    Short. Sharp. No noise.
    """

    def speak(self, context: dict) -> str:
        if context["suggested_strategy"] == "NO_TRADE":
            return "Setup saaf nahi hai. Wait better."

        return (
            f"{context['structure_view']} view me "
            f"{context['suggested_strategy']} workable lag raha hai. "
            f"{context['logic']}"
        )
