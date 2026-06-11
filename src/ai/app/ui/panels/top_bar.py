import streamlit as st

def top_bar(orchestrator):
    ctx = orchestrator.get_context()

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("SYMBOL", ctx.get("symbol", "N/A"))
    col2.metric("REGIME", ctx.get("regime", "UNKNOWN"))
    col3.metric("EDGE", f"{ctx.get('edge_strength', 0):.2f}")
    col4.metric("MODE", ctx.get("mode", "SILENT"))
    col5.metric("STATUS", ctx.get("market_status", "CLOSED"))

    st.divider()
