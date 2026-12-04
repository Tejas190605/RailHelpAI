from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.ai.pipeline import analyze_complaint
from app.database.connection import Base
from app.database.demo_scenarios import DEMO_SCENARIOS, seed_synthetic_demo_data
from app.database.models import Complaint
from app.services.analytics_service import get_overview_kpis


def test_all_26_railhelp_scenarios_process_cleanly():
    assert len(DEMO_SCENARIOS) >= 25
    seen_ids = set()
    for sc in DEMO_SCENARIOS:
        assert sc["scenario_id"] not in seen_ids
        seen_ids.add(sc["scenario_id"])
        res = analyze_complaint(
            sc["text"],
            {
                "train_number": sc["train_number"],
                "station": sc["station"],
                "coach": None if sc["coach"] == "N/A" else sc["coach"],
                "seat": None if sc["seat"] == "N/A" else sc["seat"],
            },
        )
        assert res.category.value
        assert res.priority.level in {"P1", "P2", "P3", "P4"}
        assert res.department.name


def test_zero_denominator_and_idempotent_seeding():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        empty_kpis = get_overview_kpis(db)
        assert empty_kpis["total_complaints"] == 0
        assert empty_kpis["ai_automation_rate"] is None
        assert empty_kpis["sla_compliance_rate"] is None

        inserted_first = seed_synthetic_demo_data(db, target_total=180)
        assert inserted_first == 180
        inserted_second = seed_synthetic_demo_data(db, target_total=180)
        assert inserted_second == 0
        assert db.query(Complaint).count() == 180

        populated_kpis = get_overview_kpis(db)
        assert populated_kpis["total_complaints"] == 180
        assert populated_kpis["open_complaints"] > 0
        assert populated_kpis["resolved_complaints"] > 0
        assert 0.0 < populated_kpis["ai_automation_rate"] < 100.0
    finally:
        db.close()
