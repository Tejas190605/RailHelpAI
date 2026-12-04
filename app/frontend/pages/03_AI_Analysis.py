import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st
from app.database.demo_scenarios import DEMO_SCENARIOS
from design.components import render_page_header
from design.layout import setup_app_layout
from utils_api import analyze_text

setup_app_layout("AI Lab & Compare")

render_page_header(
    title="AI Incident Assessment & Scenario Comparison Lab",
    subtitle="Inspect single-complaint NLP classification or compare two railway scenarios side-by-side using the live FastAPI pipeline.",
)

tab_single, tab_compare = st.tabs(["Single Scenario Assessment", "Side-by-Side Scenario Comparison"])

sc_labels = [f"{s['scenario_id']} — {s['title']}" for s in DEMO_SCENARIOS]

with tab_single:
    col_in, col_out = st.columns([1, 1])
    with col_in:
        default_idx = 0
        prefill = st.session_state.get("ai_lab_scenario")
        if prefill:
            for idx, s in enumerate(DEMO_SCENARIOS):
                if s["scenario_id"] == prefill.get("scenario_id"):
                    default_idx = idx
                    break
        pick = st.selectbox("Select Scenario from 26-Case Library", sc_labels, index=default_idx)
        sc = DEMO_SCENARIOS[sc_labels.index(pick)]
        text_input = st.text_area("Complaint Text", value=sc["text"], height=130)
        c1, c2 = st.columns(2)
        with c1:
            train_no = st.text_input("Train Number", value=sc["train_number"])
        with c2:
            station_name = st.text_input("Station", value=sc["station"])
        run_ai = st.button("Run Live AI Assessment", type="primary")

    with col_out:
        st.subheader("Live Classification Output")
        if run_ai or sc:
            res = analyze_text(text_input, {"train_number": train_no, "station": station_name})
            if res.get("success"):
                data = res.get("data", {})
                cat = data.get("category", {})
                pri = data.get("priority", {})
                dept = data.get("department", {})
                sent = data.get("sentiment", {})

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Category", cat.get("value", "Other"), f"{round(cat.get('confidence', 0)*100, 1)}% conf")
                m2.metric("Priority", pri.get("level", "P3"), f"Score {pri.get('score', 0)}")
                m3.metric("Department", (dept.get("name") or "Ops")[:18])
                m4.metric("Sentiment", sent.get("label", "Neutral"))

                st.markdown("**Priority Rationale**")
                for r in pri.get("reasons", []):
                    st.write(f"• {r}")
                st.markdown("**Extracted Entities**")
                st.json(data.get("entities", {}))
            else:
                st.error(f"Error running AI analysis: {res.get('error')}")

with tab_compare:
    st.subheader("Compare Any Two Scenarios Live")
    ca, cb = st.columns(2)
    with ca:
        pick_a = st.selectbox("Scenario A", sc_labels, index=3)
        sc_a = DEMO_SCENARIOS[sc_labels.index(pick_a)]
        st.caption(sc_a["text"])
    with cb:
        pick_b = st.selectbox("Scenario B", sc_labels, index=16)
        sc_b = DEMO_SCENARIOS[sc_labels.index(pick_b)]
        st.caption(sc_b["text"])

    if st.button("Execute Side-by-Side Comparison", type="primary") or True:
        res_a = analyze_text(sc_a["text"], {"train_number": sc_a["train_number"], "station": sc_a["station"]})
        res_b = analyze_text(sc_b["text"], {"train_number": sc_b["train_number"], "station": sc_b["station"]})
        if res_a.get("success") and res_b.get("success"):
            da, db = res_a["data"], res_b["data"]
            comp_df = pd.DataFrame([
                {
                    "Metric": "Category",
                    sc_a["scenario_id"]: da["category"]["value"],
                    sc_b["scenario_id"]: db["category"]["value"],
                },
                {
                    "Metric": "Confidence",
                    sc_a["scenario_id"]: f"{round(da['category']['confidence']*100, 1)}%",
                    sc_b["scenario_id"]: f"{round(db['category']['confidence']*100, 1)}%",
                },
                {
                    "Metric": "Priority Level",
                    sc_a["scenario_id"]: da["priority"]["level"],
                    sc_b["scenario_id"]: db["priority"]["level"],
                },
                {
                    "Metric": "Priority Score",
                    sc_a["scenario_id"]: da["priority"]["score"],
                    sc_b["scenario_id"]: db["priority"]["score"],
                },
                {
                    "Metric": "Department",
                    sc_a["scenario_id"]: da["department"]["name"],
                    sc_b["scenario_id"]: db["department"]["name"],
                },
                {
                    "Metric": "Sentiment",
                    sc_a["scenario_id"]: da["sentiment"]["label"],
                    sc_b["scenario_id"]: db["sentiment"]["label"],
                },
            ])
            st.dataframe(comp_df, width="stretch", hide_index=True)
