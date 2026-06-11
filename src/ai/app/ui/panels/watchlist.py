import streamlit as st

DEFAULT_WATCHLIST = {
    "INDEX": ["NIFTY", "BANKNIFTY"],
    "COMMODITY": ["GOLD", "SILVER", "CRUDE"],
    "EQUITY": ["RELIANCE", "TCS"]
}

def watchlist(orchestrator):
    st.subheader("📌 Watchlist")

    for segment, symbols in DEFAULT_WATCHLIST.items():
        with st.expander(segment, expanded=True):
            for sym in symbols:
                st.write(f"• {sym}")
