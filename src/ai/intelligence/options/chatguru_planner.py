class ChatGuruPlanner:
    """
    Deep reasoning & planning brain (ChatGPT layer).
    """

    def explain(self, structure_output: dict) -> str:
        return (
            f"Chart context ke hisaab se "
            f"{structure_output['suggested_strategy']} best lag raha hai. "
            f"Reason: {structure_output['logic']}. "
            f"Final decision trader ka rahega."
        )
