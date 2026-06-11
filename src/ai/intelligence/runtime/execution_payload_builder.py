def build_live_order(ai_decision):
    return {
        "exchange": "NFO",                 # MCX / NSE / NFO
        "side": ai_decision["side"],       # BUY / SELL
        "quantity": ai_decision["qty"],
        "price": ai_decision["entry"],
        "order_type": "LIMIT",
        "product": "MIS",
        "token": ai_decision["instrument_token"]
    }
