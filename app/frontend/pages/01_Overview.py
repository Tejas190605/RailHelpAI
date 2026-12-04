import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timezone
import pandas as pd
import plotly.express as px
import streamlit as st

from app.database.demo_scenarios import DEMO_SCENARIOS
from design.components import (
    render_empty_state,
    render_metric_card,
    render_page_header,
    render_risk_index_card,
)
from design.layout import setup_app_layout
from utils_api import get_analytics_overview, get_clusters, get_complaints, get_risk_index_data

setup_app_layout("Command Center")

render_page_header(
    title="Operations Command Center",
    subtitle=f"Populated railway grievance simulation • Synced {datetime.now(timezone.utc).strftime('%H:%M UTC')}",
)

kpis = get_analytics_overview()
risk_data = get_risk_index_data()

total_c = int(kpis.get("total_complaints", 0) or 0)
open_c = int(kpis.get("open_complaints", 0) or 0)
resolved_c = int(kpis.get("resolved_complaints", 0) or 0)
crit_c = int(kpis.get("critical_complaints", 0) or 0)
sla_b = int(kpis.get("sla_breaches", 0) or 0)
auto_rate = kpis.get("ai_automation_rate")
sla_rate = kpis.get("sla_compliance_rate")
avg_res = kpis.get("avg_resolution_time_mins")

auto_str = f"{auto_rate}%" if auto_rate is not None and total_c > 0 else "N/A"
sla_str = f"{sla_rate}%" if sla_rate is not None and resolved_c > 0 else "N/A"
res_str = f"{avg_res}m" if avg_res is not None and resolved_c > 0 else "N/A"

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1:
    render_metric_card("Total Records", str(total_c), delta=f"{resolved_c} resolved", sublabel="Synthetic + session logs", accent="#0F172A")
with c2:
    render_metric_card("Open Queue", str(open_c), delta="Active triage", sublabel="Awaiting resolution", accent="#0284C7")
with c3:
    render_metric_card("Critical (P1)", str(crit_c), delta="1h SLA target", sublabel="Safety & medical priority", accent="#DC2626")
with c4:
    render_metric_card("SLA Breaches", str(sla_b), delta=f"{sla_str} compliance", sublabel="Target adherence", accent="#D97706")
with c5:
    render_metric_card("AI Automation", auto_str, delta="HITL gated", sublabel="Auto-routed share", accent="#0D9488")
with c6:
    render_metric_card("Avg Resolution", res_str, delta="Calculated", sublabel="From resolved tickets", accent="#4F46E5")

st.divider()

data = get_complaints(params={"size": 100})
items = data.get("items", [])
df = pd.DataFrame(items)

grid_col1, grid_col2 = st.columns([2.1, 1])

with grid_col1:
    st.subheader("Grievance Category & Priority Analytics")
    if not df.empty:
        ch1, ch2 = st.columns(2)
        with ch1:
            cat_counts = df["complaint_type"].value_counts().reset_index()
            cat_counts.columns = ["Category", "Count"]
            fig_cat = px.bar(
                cat_counts.head(10),
                x="Count",
                y="Category",
                orientation="h",
                title="Top Complaint Categories",
                color_discrete_sequence=["#0D9488"],
            )
            fig_cat.update_layout(margin=dict(l=10, r=10, t=36, b=10), height=290, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig_cat, width="stretch")

        with ch2:
            pri_counts = df["priority"].value_counts().reset_index()
            pri_counts.columns = ["Priority", "Count"]
            fig_pri = px.pie(
                pri_counts,
                names="Priority",
                values="Count",
                hole=0.45,
                title="Priority Distribution (P1–P4)",
                color="Priority",
                color_discrete_map={"P1": "#DC2626", "P2": "#EA580C", "P3": "#0284C7", "P4": "#0D9488"},
            )
            fig_pri.update_layout(margin=dict(l=10, r=10, t=36, b=10), height=290)
            st.plotly_chart(fig_pri, width="stretch")

        if "department" in df.columns:
            dept_counts = df["department"].value_counts().reset_index().head(8)
            dept_counts.columns = ["Department", "Tickets"]
            fig_dept = px.bar(
                dept_counts,
                x="Department",
                y="Tickets",
                title="Department Routing Load",
                color_discrete_sequence=["#1E3A8A"],
            )
            fig_dept.update_layout(margin=dict(l=10, r=10, t=36, b=10), height=240)
            st.plotly_chart(fig_dept, width="stretch")
    else:
        render_empty_state("No Active Complaints", "The backend returned zero complaint records.")

with grid_col2:
    st.subheader("Operational Risk & Clusters")
    render_risk_index_card(
        score=risk_data.get("risk_index", 0.0),
        level=risk_data.get("risk_level", "LOW"),
        drivers=["SLA Breach Ratio", "P1 Escalation Volume", "Active DBSCAN Clusters"],
    )
    st.info(f"**SLA Compliance:** {sla_str} across {resolved_c} resolved synthetic records.")

    clusters = get_clusters()
    if clusters:
        df_clusters = pd.DataFrame(clusters)
        st.markdown("**Active Incident Clusters**")
        st.dataframe(
            df_clusters[["cluster_label", "complaint_count", "status"]],
            width="stretch",
            hide_index=True,
        )
    else:
        render_empty_state("No Incident Clusters", "No clustered incidents detected yet.")

st.divider()

# Interactive 26-Scenario Explorer directly from Command Center
st.subheader(f"Scenario Explorer ({len(DEMO_SCENARIOS)} Built-In Railway Use Cases)")
sc_col1, sc_col2 = st.columns([2, 1])
with sc_col1:
    sc_search = st.text_input("Search scenarios by keyword, train, or issue", placeholder="e.g. AC, medical, Hinglish, duplicate, refund...")
with sc_col2:
    cats = ["All Categories"] + sorted({s["category"] for s in DEMO_SCENARIOS})
    sc_cat = st.selectbox("Filter by Category", cats)

filtered_sc = [
    s for s in DEMO_SCENARIOS
    if (sc_cat == "All Categories" or s["category"] == sc_cat)
    and (
        not sc_search
        or sc_search.lower() in s["title"].lower()
        or sc_search.lower() in s["text"].lower()
        or sc_search.lower() in s["category"].lower()
    )
]

if filtered_sc:
    sc_df = pd.DataFrame(filtered_sc)[["scenario_id", "title", "category", "complexity", "train_number", "station", "demonstrates"]]
    sc_df.columns = ["ID", "Scenario", "Category", "Complexity", "Train", "Station", "Demonstrates"]
    st.dataframe(sc_df, width="stretch", hide_index=True, height=280)

    pick_col1, pick_col2, pick_col3 = st.columns([2, 1, 1])
    with pick_col1:
        chosen_label = st.selectbox(
            "Select a scenario to test in Submit or AI Lab",
            [f"{s['scenario_id']} — {s['title']}" for s in filtered_sc],
        )
        chosen_id = chosen_label.split(" — ")[0]
        chosen_obj = next(s for s in filtered_sc if s["scenario_id"] == chosen_id)
    with pick_col2:
        if st.button("Open in Submit Complaint", type="primary", use_container_width=True):
            st.session_state["prefill_scenario"] = chosen_obj
            st.switch_page("pages/02_Submit_Complaint.py")
    with pick_col3:
        if st.button("Run in AI Lab & Compare", use_container_width=True):
            st.session_state["ai_lab_scenario"] = chosen_obj
            st.switch_page("pages/03_AI_Analysis.py")
