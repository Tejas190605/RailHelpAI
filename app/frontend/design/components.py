import html as html_lib
import textwrap
import streamlit as st
from design.theme import PRIORITY_COLORS, STATUS_COLORS, SLA_COLORS


def _render_html(snippet: str):
    """Render HTML cleanly without CommonMark 4-space code-block escaping."""
    cleaned = textwrap.dedent(snippet).strip()
    lines = "\n".join(line.lstrip() for line in cleaned.splitlines() if line.strip())
    st.markdown(lines, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, badge_status: str = "SIMULATION ONLINE"):
    """Render consistent executive operational header banner."""
    safe_title = html_lib.escape(str(title))
    safe_sub = html_lib.escape(str(subtitle))
    safe_badge = html_lib.escape(str(badge_status))
    _render_html(f"""
<div class="operational-header">
<div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;">
<div>
<h1>{safe_title}</h1>
<p>{safe_sub}</p>
</div>
<div style="text-align:right;">
<span class="rail-badge" style="background:#0F172A;color:#2DD4BF;border:1px solid #0D9488;">● {safe_badge}</span>
<div style="font-size:0.72rem;color:#94A3B8;margin-top:0.25rem;">Synthetic Railway Ops Demo • Not Indian Railways</div>
</div>
</div>
</div>
""")


def render_metric_card(label: str, value: str, delta: str = None, sublabel: str = None, accent: str = "#0D9488"):
    """Render uniform-height operational KPI card with zero raw HTML leakage."""
    safe_label = html_lib.escape(str(label))
    safe_value = html_lib.escape(str(value))
    delta_html = (
        f'<div style="font-size:0.74rem;font-weight:600;color:{accent};">{html_lib.escape(str(delta))}</div>'
        if delta
        else ""
    )
    sub_html = f'<div class="rail-card-sublabel">{html_lib.escape(str(sublabel))}</div>' if sublabel else ""
    _render_html(f"""
<div class="rail-card" style="border-top:3px solid {accent};">
<div class="rail-card-title">{safe_label}</div>
<div class="rail-card-value">{safe_value}</div>
<div>{delta_html}{sub_html}</div>
</div>
""")


def get_priority_badge_html(priority: str) -> str:
    """Return priority badge HTML snippet."""
    cfg = PRIORITY_COLORS.get(priority, PRIORITY_COLORS["P3"])
    return (
        f'<span class="rail-badge" style="background-color:{cfg["bg"]};color:{cfg["text"]};'
        f'border-color:{cfg["border"]};">{cfg["label"]}</span>'
    )


def get_status_badge_html(status_text: str) -> str:
    """Return status badge HTML snippet."""
    st_upper = (status_text or "NEW").upper().replace(" ", "_")
    cfg = STATUS_COLORS.get(st_upper, {"bg": "#F1F5F9", "text": "#334155", "border": "#CBD5E1"})
    return (
        f'<span class="rail-badge" style="background-color:{cfg["bg"]};color:{cfg["text"]};'
        f'border-color:{cfg["border"]};">{html_lib.escape(str(status_text))}</span>'
    )


def get_sla_badge_html(sla_status: str) -> str:
    """Return SLA status badge HTML snippet."""
    cfg = SLA_COLORS.get(sla_status, SLA_COLORS["WITHIN_SLA"])
    return (
        f'<span class="rail-badge" style="background-color:{cfg["bg"]};color:{cfg["text"]};'
        f'border-color:{cfg["border"]};">{cfg["label"]}</span>'
    )


def render_risk_index_card(score: float, level: str, drivers: list = None):
    """Render Operational Risk Index summary widget."""
    level_color = "#DC2626" if level in ["CRITICAL", "HIGH"] else "#D97706" if level == "MEDIUM" else "#0D9488"
    items = "".join(f"<li>• {html_lib.escape(str(d))}</li>" for d in (drivers or ["Complaint Volume", "SLA Breach Rate"]))
    _render_html(f"""
<div class="rail-card" style="border-left:4px solid {level_color};min-height:auto;">
<div class="rail-card-title">OPERATIONAL RISK INDEX</div>
<div style="display:flex;align-items:baseline;gap:0.75rem;margin:0.35rem 0;">
<div class="rail-card-value" style="color:{level_color};">{score} <span style="font-size:0.95rem;color:#64748B;">/ 100</span></div>
<span class="rail-badge" style="background:{level_color}18;color:{level_color};border-color:{level_color};">{html_lib.escape(str(level))}</span>
</div>
<div style="font-size:0.76rem;color:#334155;font-weight:600;margin-top:0.35rem;">Key Drivers:</div>
<ul style="font-size:0.75rem;color:#64748B;padding-left:0.25rem;margin:0.25rem 0 0 0;list-style:none;">{items}</ul>
<div style="font-size:0.68rem;color:#94A3B8;margin-top:0.5rem;">* Synthetic composite score computed from active queue &amp; SLA state.</div>
</div>
""")


def render_empty_state(title: str, message: str):
    """Render clean operational empty state."""
    _render_html(f"""
<div class="rail-card" style="text-align:center;padding:1.75rem 1rem;color:#64748B;">
<div style="font-size:1.05rem;font-weight:600;color:#1E293B;margin-bottom:0.4rem;">{html_lib.escape(str(title))}</div>
<div style="font-size:0.85rem;">{html_lib.escape(str(message))}</div>
</div>
""")
