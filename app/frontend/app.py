import sys
import os

FRONTEND_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.dirname(FRONTEND_DIR)
PROJECT_DIR = os.path.dirname(APP_DIR)

for path in [FRONTEND_DIR, APP_DIR, PROJECT_DIR]:
    if path not in sys.path:
        sys.path.insert(0, path)

import streamlit as st

st.set_page_config(
    page_title="RailHelpAI — Railway Operations Intelligence",
    page_icon=":material/train:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from design.styles import inject_custom_css

command_center = st.Page("pages/01_Overview.py", title="Command Center", icon=":material/dashboard:", default=True)
submit_complaint = st.Page("pages/02_Submit_Complaint.py", title="Submit & Test Scenarios", icon=":material/edit_note:")
ai_analysis = st.Page("pages/03_AI_Analysis.py", title="AI Lab & Compare", icon=":material/psychology:")
complaint_queue = st.Page("pages/04_Complaint_Queue.py", title="Complaint Queue", icon=":material/view_list:")
sla_monitor = st.Page("pages/05_SLA_Monitor.py", title="SLA Monitor", icon=":material/timer:")
human_review = st.Page("pages/06_Human_Review_Queue.py", title="Human Review Queue", icon=":material/fact_check:")
incident_clusters = st.Page("pages/10_Incident_Clusters.py", title="Incident Clusters", icon=":material/hub:")
train_intel = st.Page("pages/08_Train_Intelligence.py", title="Train Intelligence", icon=":material/train:")
station_intel = st.Page("pages/09_Station_Intelligence.py", title="Station Intelligence", icon=":material/location_city:")
executive_intel = st.Page("pages/11_Executive_Intelligence.py", title="Executive Intelligence", icon=":material/monitoring:")
complaint_detail = st.Page("pages/07_Complaint_Detail.py", title="Complaint Detail", icon=":material/article:")

pg = st.navigation(
    {
        "COMMAND": [command_center],
        "WORKFLOWS": [submit_complaint, ai_analysis, complaint_queue, human_review, sla_monitor],
        "INTELLIGENCE": [incident_clusters, train_intel, station_intel, executive_intel],
        "INSPECT": [complaint_detail],
    }
)

with st.sidebar:
    sidebar_brand = (
        '<div style="padding:0.5rem 0 0.75rem 0;border-bottom:1px solid #E2E8F0;margin-bottom:0.75rem;">'
        '<div style="font-size:1.1rem;font-weight:800;color:#0F172A;letter-spacing:0.04em;">RAILHELPAI</div>'
        '<div style="font-size:0.74rem;color:#0D9488;font-weight:600;">Railway Grievance Intelligence</div>'
        '<div style="font-size:0.68rem;color:#64748B;margin-top:0.2rem;">26 Scenarios • Synthetic Simulation</div>'
        '</div>'
    )
    st.markdown(sidebar_brand, unsafe_allow_html=True)

inject_custom_css()
pg.run()
