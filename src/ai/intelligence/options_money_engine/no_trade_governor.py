class NoTradeGovernor:
    """
    Decides whether environment is tradeable or dangerous
    """

    def analyze(self, iv_truth, theta_edge, crowd_pain):
        flags = []

        if iv_truth in ["FAIR", "UNDERPRICED"] and theta_edge == "WEAK":
            flags.append("NO_EDGE")

        if crowd_pain == "NONE":
            flags.append("NO_CROWD_EDGE")

        environment = "SAFE"
        if len(flags) >= 2:
            environment = "DANGEROUS"

        return {
            "environment": environment,
            "risk_flags": flags,
            "note": "Capital protection governor"
        }
