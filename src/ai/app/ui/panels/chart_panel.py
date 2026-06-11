import streamlit as st
import plotly.graph_objects as go

def chart_panel(orchestrator):
    st.subheader("📈 Price Chart")

    data = orchestrator.get_chart_data()

    if not data:
        st.info("Chart waiting for market data...")
        return

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=data["time"],
        open=data["open"],
        high=data["high"],
        low=data["low"],
        close=data["close"],
        name="Price"
    ))

    # Optional support / resistance
    if "support" in data:
        fig.add_hline(y=data["support"], line_dash="dot", line_color="green")
    if "resistance" in data:
        fig.add_hline(y=data["resistance"], line_dash="dot", line_color="red")

    fig.update_layout(
        height=420,
        template="plotly_dark",
        margin=dict(l=10, r=10, t=30, b=10)
    )

    st.plotly_chart(fig, use_container_width=True)
