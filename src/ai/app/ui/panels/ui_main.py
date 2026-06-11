import streamlit as st
from ai.app.ui.layout import render_layout
from ai.app.ui_orchestrator import UIOrchestrator

def main():
    st.set_page_config(layout="wide", page_title="SHARPE AI Terminal")

    orchestrator = UIOrchestrator()
    render_layout(orchestrator)

if __name__ == "__main__":
    main()
