"""Deterministic synthetic railway complaint scenarios and operational dataset seeder.

Provides 26 distinct demonstration scenarios and ~180 supporting complaint records
for public portfolio evaluation. All passenger identities and complaint records are
completely fictional and not affiliated with Indian Railways.
"""

from datetime import datetime, timedelta, timezone
import random
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.ai.multilingual import detect_language
from app.ai.pipeline import analyze_complaint
from app.database.models import (
    AIPrediction,
    AIReview,
    Complaint,
    ComplaintCluster,
    Resolution,
)
from app.services.sla_engine import calculate_sla_deadlines

DEMO_SCENARIOS: List[Dict[str, Any]] = [
    {
        "scenario_id": "RH-SC-01",
        "title": "Express Train Extended Delay",
        "category": "Train Operations",
        "complexity": "Standard",
        "train_number": "12951",
        "train_name": "Mumbai Rajdhani Express (Sim)",
        "station": "Vadodara Jn",
        "coach": "B2",
        "seat": "18",
        "text": "Train 12951 is delayed by over 3 hours near Vadodara with no arrival update on the passenger display.",
        "demonstrates": "Operational delay detection, train number extraction, and operations routing.",
    },
    {
        "scenario_id": "RH-SC-02",
        "title": "Last-Minute Train Cancellation",
        "category": "Train Operations",
        "complexity": "High",
        "train_number": "12002",
        "train_name": "Shatabdi Express (Sim)",
        "station": "New Delhi",
        "coach": "C4",
        "seat": "12",
        "text": "Train 12002 was cancelled at New Delhi 20 minutes before departure without alternative coach arrangement.",
        "demonstrates": "High-impact disruption classification and commercial/operations escalation.",
    },
    {
        "scenario_id": "RH-SC-03",
        "title": "Missing Coach Amenities & Bedding",
        "category": "Coach Maintenance",
        "complexity": "Standard",
        "train_number": "12301",
        "train_name": "Howrah Rajdhani (Sim)",
        "station": "Kanpur Central",
        "coach": "A2",
        "seat": "09",
        "text": "Missing blankets, pillows, and broken tray table in AC coach A2 seat 09 on train 12301.",
        "demonstrates": "Coach maintenance entity extraction and mechanical engineering routing.",
    },
    {
        "scenario_id": "RH-SC-04",
        "title": "Air-Conditioning Cooling Failure",
        "category": "Air Conditioning",
        "complexity": "High",
        "train_number": "12951",
        "train_name": "Mumbai Rajdhani Express (Sim)",
        "station": "Pune Jn",
        "coach": "B4",
        "seat": "21",
        "text": "AC is not cooling in coach B4 seat 21 since Pune; cabin temperature is suffocating for elderly passengers.",
        "demonstrates": "HVAC failure classification, coach/seat NER, and elevated P2 priority scoring.",
    },
    {
        "scenario_id": "RH-SC-05",
        "title": "Dirty Coach Floor & Overflowing Bin",
        "category": "Cleanliness",
        "complexity": "Standard",
        "train_number": "12627",
        "train_name": "Karnataka Express (Sim)",
        "station": "Solapur",
        "coach": "S5",
        "seat": "44",
        "text": "Coach S5 corridor is filthy with spilled food and overflowing garbage bins since morning.",
        "demonstrates": "Sanitation keyword detection and housekeeping SLA assignment.",
    },
    {
        "scenario_id": "RH-SC-06",
        "title": "Unclean Restroom & Clogged Basin",
        "category": "Cleanliness",
        "complexity": "Standard",
        "train_number": "11077",
        "train_name": "Jhelum Express (Sim)",
        "station": "Bhopal Jn",
        "coach": "S3",
        "seat": "45",
        "text": "Restroom near coach S3 is unusable, washbasin is clogged, and foul smell spreads into seats 40-48.",
        "demonstrates": "Restroom sanitation triage and housekeeping routing.",
    },
    {
        "scenario_id": "RH-SC-07",
        "title": "Coach Drinking-Water Shortage",
        "category": "Water Supply",
        "complexity": "High",
        "train_number": "12423",
        "train_name": "Dibrugarh Rajdhani (Sim)",
        "station": "Patna Jn",
        "coach": "B6",
        "seat": "31",
        "text": "No water in coach B6 taps or washrooms for 4 hours after Patna Jn on train 12423.",
        "demonstrates": "Water Operations urgent routing with 2-hour SLA target.",
    },
    {
        "scenario_id": "RH-SC-08",
        "title": "Stale Pantry Food Quality",
        "category": "Catering",
        "complexity": "Standard",
        "train_number": "12801",
        "train_name": "Purushottam Express (Sim)",
        "station": "Prayagraj Jn",
        "coach": "B1",
        "seat": "16",
        "text": "Pantry dinner served in coach B1 tasted stale and cold with broken packaging seal.",
        "demonstrates": "Catering Services classification and negative sentiment detection.",
    },
    {
        "scenario_id": "RH-SC-09",
        "title": "Vendor Food Overcharging",
        "category": "Catering",
        "complexity": "Standard",
        "train_number": "12627",
        "train_name": "Karnataka Express (Sim)",
        "station": "Itarsi Jn",
        "coach": "S7",
        "seat": "28",
        "text": "Catering vendor overcharged Rs 180 for a standard Rs 80 meal tray and refused to issue a receipt.",
        "demonstrates": "Overcharging detection within Catering Services workflow.",
    },
    {
        "scenario_id": "RH-SC-10",
        "title": "Duplicate Seat Allocation Conflict",
        "category": "Ticketing",
        "complexity": "Standard",
        "train_number": "22691",
        "train_name": "Bengaluru Rajdhani (Sim)",
        "station": "Nagpur",
        "coach": "B3",
        "seat": "52",
        "text": "Two passengers hold confirmed tickets for the exact same berth B3 seat 52 on train 22691.",
        "demonstrates": "Ticketing & Commercial conflict classification.",
    },
    {
        "scenario_id": "RH-SC-11",
        "title": "Unauthorized Seat Occupation",
        "category": "Security",
        "complexity": "High",
        "train_number": "11077",
        "train_name": "Jhelum Express (Sim)",
        "station": "Gwalior",
        "coach": "S2",
        "seat": "15",
        "text": "Unreserved passengers forcibly occupying reserved seat 15 in coach S2 and refusing to vacate.",
        "demonstrates": "Security / RPF priority escalation for passenger dispute.",
    },
    {
        "scenario_id": "RH-SC-12",
        "title": "Ticket Verification & PNR Glitch",
        "category": "Ticketing",
        "complexity": "Standard",
        "train_number": "12002",
        "train_name": "Shatabdi Express (Sim)",
        "station": "Agra Cantt",
        "coach": "C2",
        "seat": "41",
        "text": "Chart status shows seat 41 unconfirmed despite confirmed booking confirmation SMS at Agra Cantt.",
        "demonstrates": "Ticketing & Commercial issue extraction.",
    },
    {
        "scenario_id": "RH-SC-13",
        "title": "Cancelled Ticket Refund Delay",
        "category": "Ticketing",
        "complexity": "Low",
        "train_number": "12301",
        "train_name": "Howrah Rajdhani (Sim)",
        "station": "Howrah Jn",
        "coach": "A1",
        "seat": "04",
        "text": "Refund for cancelled ticket filed 12 days ago has still not been credited back to passenger account.",
        "demonstrates": "Low-urgency commercial/refund SLA classification (P3/P4).",
    },
    {
        "scenario_id": "RH-SC-14",
        "title": "Missing Luggage After Transfer",
        "category": "Luggage",
        "complexity": "High",
        "train_number": "12801",
        "train_name": "Purushottam Express (Sim)",
        "station": "Lucknow",
        "coach": "B5",
        "seat": "07",
        "text": "Checked-in suitcase is missing from coach B5 luggage rack after Lucknow station halt.",
        "demonstrates": "Luggage & Parcel Office routing and tracking.",
    },
    {
        "scenario_id": "RH-SC-15",
        "title": "Wheelchair Accessibility Assistance",
        "category": "Station Facilities",
        "complexity": "High",
        "train_number": "22691",
        "train_name": "Bengaluru Rajdhani (Sim)",
        "station": "Bengaluru City",
        "coach": "B1",
        "seat": "02",
        "text": "Requested wheelchair assistance at Bengaluru City platform 3 for senior citizen in coach B1, no attendant arrived.",
        "demonstrates": "Accessibility & Station Administration priority handling.",
    },
    {
        "scenario_id": "RH-SC-16",
        "title": "Harassment & Safety Concern",
        "category": "Security",
        "complexity": "Critical",
        "train_number": "12951",
        "train_name": "Mumbai Rajdhani Express (Sim)",
        "station": "Surat",
        "coach": "B7",
        "seat": "33",
        "text": "Urgent passenger safety concern in coach B7: intoxicated individual harassing passengers near doorway.",
        "demonstrates": "Critical P1 RPF security response with 1-hour SLA.",
    },
    {
        "scenario_id": "RH-SC-17",
        "title": "Acute Medical Emergency Onboard",
        "category": "Medical",
        "complexity": "Critical",
        "train_number": "12301",
        "train_name": "Howrah Rajdhani (Sim)",
        "station": "Kanpur Central",
        "coach": "A1",
        "seat": "14",
        "text": "Medical emergency in coach A1 seat 14: passenger experiencing severe chest pain and dizziness, doctor needed immediately.",
        "demonstrates": "Critical P1 Medical Emergency triage and highest priority score.",
    },
    {
        "scenario_id": "RH-SC-18",
        "title": "Coach Corridor Lighting Failure",
        "category": "Electrical",
        "complexity": "Standard",
        "train_number": "11077",
        "train_name": "Jhelum Express (Sim)",
        "station": "Jhansi",
        "coach": "S4",
        "seat": "19",
        "text": "All aisle lights and reading lamps in coach S4 are completely dead since Jhansi departure.",
        "demonstrates": "Electrical Maintenance classification and coach entity parsing.",
    },
    {
        "scenario_id": "RH-SC-19",
        "title": "Power Charging Socket Failure",
        "category": "Electrical",
        "complexity": "Low",
        "train_number": "12002",
        "train_name": "Shatabdi Express (Sim)",
        "station": "Mathura Jn",
        "coach": "C5",
        "seat": "64",
        "text": "Power charging socket beside seat 64 in coach C5 has no voltage output.",
        "demonstrates": "Low-severity electrical maintenance classification.",
    },
    {
        "scenario_id": "RH-SC-20",
        "title": "Rude Onboard Staff Behavior",
        "category": "Staff Behaviour",
        "complexity": "Standard",
        "train_number": "12627",
        "train_name": "Karnataka Express (Sim)",
        "station": "Pune Jn",
        "coach": "B2",
        "seat": "27",
        "text": "Coach attendant spoke rudely and refused to log a cleanliness request for passenger in coach B2.",
        "demonstrates": "Passenger Grievance Cell routing and sentiment polarity.",
    },
    {
        "scenario_id": "RH-SC-21",
        "title": "Platform Cleanliness & Waterlogging",
        "category": "Station Facilities",
        "complexity": "Standard",
        "train_number": "12423",
        "train_name": "Dibrugarh Rajdhani (Sim)",
        "station": "Patna Jn",
        "coach": "N/A",
        "seat": "N/A",
        "text": "Platform 2 at Patna Jn has standing dirty water and litter near the main waiting bench.",
        "demonstrates": "Station-level complaint classification without coach metadata.",
    },
    {
        "scenario_id": "RH-SC-22",
        "title": "Broken Platform Announcement Audio",
        "category": "Station Facilities",
        "complexity": "Low",
        "train_number": "12801",
        "train_name": "Purushottam Express (Sim)",
        "station": "New Delhi",
        "coach": "N/A",
        "seat": "N/A",
        "text": "Platform 5 public announcement speakers at New Delhi are distorted and inaudible during platform changes.",
        "demonstrates": "Station Administration facilities routing.",
    },
    {
        "scenario_id": "RH-SC-23",
        "title": "Missing Elderly Passenger Assistance",
        "category": "Station Facilities",
        "complexity": "High",
        "train_number": "12951",
        "train_name": "Mumbai Rajdhani Express (Sim)",
        "station": "Mumbai Central",
        "coach": "A3",
        "seat": "06",
        "text": "Pre-booked battery-cart escort for elderly traveler at Mumbai Central did not arrive before boarding.",
        "demonstrates": "Priority passenger assistance escalation.",
    },
    {
        "scenario_id": "RH-SC-24",
        "title": "Duplicate Cluster — B4 AC Outage",
        "category": "Air Conditioning",
        "complexity": "High",
        "train_number": "12951",
        "train_name": "Mumbai Rajdhani Express (Sim)",
        "station": "Surat",
        "coach": "B4",
        "seat": "24",
        "text": "Coach B4 air conditioning completely failed on train 12951, very hot near seat 24 after Surat.",
        "demonstrates": "Duplicate similarity detection & DBSCAN incident clustering with RH-SC-04.",
    },
    {
        "scenario_id": "RH-SC-25",
        "title": "Multilingual / Code-Mixed Complaint",
        "category": "Water Supply",
        "complexity": "High",
        "train_number": "12423",
        "train_name": "Dibrugarh Rajdhani (Sim)",
        "station": "Lucknow",
        "coach": "S6",
        "seat": "11",
        "text": "Coach S6 mein paani bilkul khatam ho gaya hai, washroom bahut ganda hai near Lucknow.",
        "demonstrates": "Hinglish / code-mixed language detection and sanitation/water classification.",
    },
    {
        "scenario_id": "RH-SC-26",
        "title": "Pest Sighting in Sleeper Coach",
        "category": "Pest Control",
        "complexity": "Standard",
        "train_number": "11077",
        "train_name": "Jhelum Express (Sim)",
        "station": "Ahmedabad Jn",
        "coach": "S8",
        "seat": "39",
        "text": "Cockroaches spotted around seat 39 and under lower berth in sleeper coach S8 on train 11077.",
        "demonstrates": "Pest Control Division routing and sanitation sub-classification.",
    },
]

_TRAINS = [
    ("12951", "Mumbai Rajdhani Express (Sim)"),
    ("12301", "Howrah Rajdhani (Sim)"),
    ("12002", "Shatabdi Express (Sim)"),
    ("22691", "Bengaluru Rajdhani (Sim)"),
    ("12423", "Dibrugarh Rajdhani (Sim)"),
    ("12627", "Karnataka Express (Sim)"),
    ("12801", "Purushottam Express (Sim)"),
    ("11077", "Jhelum Express (Sim)"),
]

_STATIONS = [
    "New Delhi",
    "Mumbai Central",
    "Pune Jn",
    "Vadodara Jn",
    "Kanpur Central",
    "Patna Jn",
    "Bengaluru City",
    "Lucknow",
    "Surat",
    "Ahmedabad Jn",
]


def seed_synthetic_demo_data(db: Session, target_total: int = 180) -> int:
    """Idempotently populate ~180 realistic synthetic complaints, predictions, reviews, resolutions & clusters."""
    existing = db.query(Complaint).count()
    if existing >= 50:
        return 0

    rng = random.Random(42)
    now = datetime.now(timezone.utc)
    created_complaints: List[Complaint] = []

    for idx in range(target_total):
        scenario = DEMO_SCENARIOS[idx % len(DEMO_SCENARIOS)]
        if idx < len(DEMO_SCENARIOS):
            train_no = scenario["train_number"]
            train_name = scenario["train_name"]
            station = scenario["station"]
            coach = scenario["coach"]
            seat = scenario["seat"]
            text = scenario["text"]
        else:
            train_no, train_name = rng.choice(_TRAINS)
            station = rng.choice(_STATIONS)
            coach = rng.choice(["A1", "A2", "B1", "B2", "B4", "S2", "S3", "S5", "C4"])
            seat = str(rng.randint(1, 72))
            text = (
                f"{scenario['text']} [Synthetic batch #{idx + 1}: train {train_no}, "
                f"station {station}, coach {coach} seat {seat}]"
            )

        meta = {
            "train_number": train_no,
            "station": station,
            "coach": None if coach == "N/A" else coach,
            "seat": None if seat == "N/A" else seat,
        }
        ai_res = analyze_complaint(text, meta)
        lang_info = detect_language(text)

        age_hours = rng.randint(1, 24 * 28)
        created_at = now - timedelta(hours=age_hours)
        resp_deadline, res_deadline = calculate_sla_deadlines(ai_res.priority.level, created_at)

        # Realistic mix of statuses: ~58% Resolved, ~24% Assigned/In Progress, ~18% Pending Review
        roll = rng.random()
        if idx in (3, 23):  # Ensure active B4 AC cluster remains visible & open
            status_val = "ASSIGNED"
            resolved_at = None
        elif roll < 0.58:
            status_val = "Resolved"
            # ~86% within SLA, ~14% resolved slightly after SLA
            if rng.random() < 0.86:
                res_mins = rng.uniform(20.0, max(35.0, (res_deadline - created_at).total_seconds() / 60.0 * 0.85))
            else:
                res_mins = rng.uniform(
                    (res_deadline - created_at).total_seconds() / 60.0 * 1.05,
                    (res_deadline - created_at).total_seconds() / 60.0 * 1.45,
                )
            resolved_at = created_at + timedelta(minutes=res_mins)
        elif roll < 0.82:
            status_val = "ASSIGNED" if ai_res.routing_mode == "AUTOMATIC" else "IN_PROGRESS"
            resolved_at = None
        else:
            status_val = "PENDING_REVIEW"
            resolved_at = None

        comp = Complaint(
            complaint_id=f"RAI-SIM-{1001 + idx:04d}",
            complaint_text=text,
            complaint_type=ai_res.category.value,
            subcategory=ai_res.category.subcategory,
            train_number=train_no,
            train_name=train_name,
            station=station,
            coach=None if coach == "N/A" else coach,
            seat=None if seat == "N/A" else seat,
            incident_datetime=created_at,
            priority=ai_res.priority.level,
            priority_score=round(float(ai_res.priority.score), 1),
            sentiment=ai_res.sentiment.label,
            language=lang_info["language"],
            department=ai_res.department.name,
            status=status_val,
            response_deadline=resp_deadline,
            sla_deadline=res_deadline,
            assigned_to="System Auto-Router" if status_val != "PENDING_REVIEW" else None,
            assigned_at=created_at if status_val != "PENDING_REVIEW" else None,
            created_at=created_at,
            updated_at=resolved_at or created_at,
            resolved_at=resolved_at,
            rating=rng.choice([4, 5, 5, 3]) if status_val == "Resolved" else None,
        )
        db.add(comp)
        created_complaints.append(comp)

    db.flush()

    for idx, comp in enumerate(created_complaints):
        db.add(
            AIPrediction(
                complaint_id=comp.id,
                model_name="railhelp_tfidf_rules",
                model_version="1.0.0",
                category=comp.complaint_type,
                category_confidence=round(0.76 + (idx % 19) * 0.01, 2),
                priority=comp.priority,
                priority_confidence=round(0.78 + (idx % 17) * 0.01, 2),
                sentiment=comp.sentiment,
                sentiment_confidence=round(0.80 + (idx % 15) * 0.01, 2),
                created_at=comp.created_at,
            )
        )

        # ~18% human-reviewed records -> authentic ~82% automation rate
        if comp.status == "PENDING_REVIEW" or idx % 6 == 0:
            db.add(
                AIReview(
                    complaint_id=comp.id,
                    reviewer="Ops Supervisor (Sim)",
                    original_category=comp.complaint_type,
                    final_category=comp.complaint_type,
                    original_priority=comp.priority,
                    final_priority=comp.priority,
                    original_department=comp.department,
                    final_department=comp.department,
                    action="Approve" if idx % 12 != 0 else "Override",
                    reason="Verified synthetic triage classification",
                    created_at=comp.created_at + timedelta(minutes=12),
                )
            )

        if comp.status == "Resolved" and comp.resolved_at is not None:
            res_mins = max(10.0, (comp.resolved_at - comp.created_at).total_seconds() / 60.0)
            db.add(
                Resolution(
                    complaint_id=comp.id,
                    resolution_text=f"Resolved by {comp.department} in synthetic operational simulation.",
                    resolution_type="Automated Dispatch" if idx % 3 != 0 else "Field Escalation",
                    resolved_at=comp.resolved_at,
                    resolution_time_minutes=round(res_mins, 1),
                )
            )

    # Seed 4 meaningful incident clusters for Cluster & Command Center pages
    cluster_defs = [
        ("CLU-HVAC-12951", "Train 12951 Coach B4 AC Outage", [3, 23, 29, 55, 81], 0.91),
        ("CLU-WATER-12423", "Train 12423 Coach Water Shortage", [6, 24, 32, 58, 84], 0.88),
        ("CLU-SAN-S3", "Sleeper Coach Sanitation Backlog", [4, 5, 30, 31, 56], 0.85),
        ("CLU-CAT-SURGE", "Pantry Quality & Overcharging Cluster", [7, 8, 33, 34, 60], 0.82),
    ]
    for cid, label, indices, sim in cluster_defs:
        for i_pos in indices:
            if i_pos < len(created_complaints):
                db.add(
                    ComplaintCluster(
                        cluster_id=cid,
                        complaint_id=created_complaints[i_pos].id,
                        similarity_score=sim,
                        cluster_label=label,
                    )
                )

    db.commit()
    return len(created_complaints)
