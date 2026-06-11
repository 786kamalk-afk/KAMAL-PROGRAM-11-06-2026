def extract_pnl(trade):
    if isinstance(trade, dict):
        return float(trade.get("pnl", 0))
    try:
        return float(trade)
    except:
        return 0.0