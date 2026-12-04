import streamlit as st

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: #0F172A;
}

.main .block-container {
    padding-top: 1.25rem;
    padding-bottom: 2rem;
    max-width: 1380px;
}

/* Uniform Equal-Height Metric Cards */
.rail-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 1rem 1.1rem;
    min-height: 118px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}

.rail-card-title {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #475569;
}

.rail-card-value {
    font-size: 1.65rem;
    font-weight: 700;
    color: #0F172A;
    line-height: 1.15;
    margin: 0.2rem 0;
}

.rail-card-sublabel {
    font-size: 0.74rem;
    color: #64748B;
}

/* Operational Header Banner */
.operational-header {
    background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
    color: #F8FAFC;
    padding: 1.25rem 1.5rem;
    border-radius: 12px;
    margin-bottom: 1.25rem;
    border-left: 5px solid #0D9488;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
}

.operational-header h1 {
    font-size: 1.4rem;
    font-weight: 700;
    margin: 0;
    color: #FFFFFF;
    letter-spacing: 0.01em;
}

.operational-header p {
    font-size: 0.85rem;
    color: #CBD5E1;
    margin: 0.3rem 0 0 0;
}

/* Semantic Badges */
.rail-badge {
    display: inline-block;
    padding: 0.22rem 0.55rem;
    font-size: 0.72rem;
    font-weight: 600;
    border-radius: 6px;
    border: 1px solid transparent;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}

.stDataFrame {
    border-radius: 8px;
    border: 1px solid #E2E8F0;
}
</style>
"""


def inject_custom_css():
    """Inject global railway command center CSS safely via st.html."""
    if hasattr(st, "html"):
        st.html(GLOBAL_CSS)
    else:
        st.markdown(GLOBAL_CSS.strip(), unsafe_allow_html=True)
