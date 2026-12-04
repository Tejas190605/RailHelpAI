import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from app.database.demo_scenarios import DEMO_SCENARIOS
from design.components import render_page_header
from design.layout import setup_app_layout
from utils_api import analyze_multimodal, create_complaint, detect_duplicates, get_complaint_detail

setup_app_layout("Submit & Test Scenarios")

render_page_header(
    title="Submit Passenger Complaint & Scenario Sandbox",
    subtitle="Load any of the 26 synthetic scenarios or enter custom text to test real AI classification, SLA routing, and duplicate detection.",
)

if "visitor_submissions" not in st.session_state:
    st.session_state["visitor_submissions"] = []

# Quick Scenario Picker
sc_bar1, sc_bar2, sc_bar3 = st.columns([2, 1, 1])
with sc_bar1:
    sc_options = [f"{s['scenario_id']} — {s['title']} ({s['category']})" for s in DEMO_SCENARIOS]
    default_idx = 0
    prefill = st.session_state.get("prefill_scenario")
    if prefill:
        for i, s in enumerate(DEMO_SCENARIOS):
            if s["scenario_id"] == prefill.get("scenario_id"):
                default_idx = i
                break
    selected_label = st.selectbox("Choose Sample Scenario (26 available)", sc_options, index=default_idx)
    selected_scenario = DEMO_SCENARIOS[sc_options.index(selected_label)]

with sc_bar2:
    if st.button("Try Sample Complaint", type="secondary", use_container_width=True):
        st.session_state["prefill_scenario"] = selected_scenario
        st.rerun()

with sc_bar3:
    if st.button("Reset Session Workspace", use_container_width=True):
        st.session_state["visitor_submissions"] = []
        st.session_state.pop("prefill_scenario", None)
        st.rerun()

active_prefill = st.session_state.get("prefill_scenario") or selected_scenario
st.caption(f"**Scenario Focus ({active_prefill['scenario_id']}):** {active_prefill['demonstrates']}")

form_col, info_col = st.columns([3, 2])

with form_col:
    with st.form("guided_submission_form"):
        st.subheader("Incident Details")
        complaint_text = st.text_area(
            "Grievance Description *",
            value=active_prefill["text"],
            height=120,
        )

        c1, c2 = st.columns(2)
        with c1:
            train_number = st.text_input("Train Number", value=active_prefill.get("train_number", ""))
            coach = st.text_input("Coach", value="" if active_prefill.get("coach") == "N/A" else active_prefill.get("coach", ""))
        with c2:
            station = st.text_input("Station", value=active_prefill.get("station", ""))
            seat = st.text_input("Seat / Berth", value="" if active_prefill.get("seat") == "N/A" else active_prefill.get("seat", ""))

        uploaded_file = st.file_uploader("Attach Evidence Image (Optional, max 5 MB)", type=["jpg", "jpeg", "png"])
        submitted = st.form_submit_button("Submit & Run Live AI Pipeline", type="primary")

        if submitted:
            if not complaint_text or len(complaint_text.strip()) < 5:
                st.error("Please enter a valid complaint description (at least 5 characters).")
            else:
                payload = {
                    "complaint_text": complaint_text.strip(),
                    "train_number": train_number.strip() or None,
                    "station": station.strip() or None,
                    "coach": coach.strip() or None,
                    "seat": seat.strip() or None,
                }
                with st.spinner("Running classification, NER, priority scoring, and SLA routing..."):
                    res = create_complaint(payload)

                if res.get("success"):
                    data = res.get("data", {})
                    cid = data.get("complaint_id")
                    if cid and cid not in st.session_state["visitor_submissions"]:
                        st.session_state["visitor_submissions"].insert(0, cid)

                    st.success(f"Logged synthetic complaint `{cid}` in database.")
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Category", data.get("complaint_type", "Other"))
                    m2.metric("Priority", data.get("priority", "P3"), f"Score {data.get('priority_score', 0)}")
                    m3.metric("Department", (data.get("department") or "Ops")[:18])
                    m4.metric("Language", data.get("language", "en"))

                    dup_res = detect_duplicates(payload["complaint_text"], limit=3)
                    if dup_res.get("success"):
                        matches = dup_res.get("data", {}).get("similar_complaints", [])
                        if matches:
                            st.info(f"Duplicate/Cluster Similarity Check: found {len(matches)} related synthetic records.")

                    if uploaded_file is not None:
                        mm_res = analyze_multimodal(
                            text=payload["complaint_text"],
                            image_bytes=uploaded_file.getvalue(),
                            filename=uploaded_file.name,
                            mime_type=uploaded_file.type,
                            metadata=payload,
                        )
                        if mm_res.get("success"):
                            st.json(mm_res.get("data", {}))
                else:
                    st.error(f"Submission failed: {res.get('error')}")

with info_col:
    st.subheader("Your Isolated Session Submissions")
    st.caption("Complaints submitted during your browser session appear here without altering other visitors' workspaces.")
    subs = st.session_state.get("visitor_submissions", [])
    if not subs:
        st.info("No complaints submitted in this session yet. Click **Submit & Run Live AI Pipeline** to test end-to-end routing.")
    else:
        for cid in subs[:6]:
            rec = get_complaint_detail(cid)
            if rec:
                with st.container(border=True):
                    st.markdown(f"**`{rec.get('complaint_id')}`** • `{rec.get('complaint_type')}` • **{rec.get('priority')}**")
                    st.caption(f"{rec.get('department')} • Status: {rec.get('status')}")
                    st.write((rec.get("complaint_text") or "")[:140])
