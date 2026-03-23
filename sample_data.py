"""
ECPR Clinical Outcomes Data Tracker — Synthetic Data Generator
Generates realistic NHS ECPR/HEMS cardiac arrest patient registry datasets.
"""
from __future__ import annotations
import random
from datetime import datetime, timedelta
from typing import Any

OUTCOMES = ["ROSC", "Survived to Hospital", "Survived to Discharge", "Deceased", "Unknown"]
RHYTHMS = ["VF", "VT", "PEA", "Asystole", "Unknown"]
SITES = ["Royal London Hospital", "Barts Health - Whitechapel", "Homerton", "Newham"]
CONSENT_STATUSES = ["Consent Given", "Consent Waived (Emergency)", "Deferred Consent", "Declined"]
FOLLOW_UP_STATUSES = ["Complete", "Pending", "Missed", "Withdrawn"]
ICD10_CARDIAC = {"I46.0": "Cardiac arrest with successful resuscitation", "I46.9": "Cardiac arrest, unspecified", "I21.9": "Acute MI unspecified"}


def random_date(start_days_ago: int = 365, end_days_ago: int = 0) -> datetime:
    days = random.randint(end_days_ago, start_days_ago)
    return datetime.now() - timedelta(days=days)


def generate_ecpr_registry(n: int = 200) -> list[dict[str, Any]]:
    records = []
    for i in range(n):
        arrest_date = random_date(365, 0)
        rosc = random.choice([True, False, False])
        survived_discharge = rosc and random.random() > 0.4
        icd = random.choice(list(ICD10_CARDIAC.keys()))
        records.append({
            "patient_id": f"ECPR-{i+1:05d}",
            "arrest_date": arrest_date.strftime("%Y-%m-%d"),
            "arrest_site": random.choice(SITES),
            "initial_rhythm": random.choice(RHYTHMS),
            "ecpr_initiated": random.random() > 0.2,
            "rosc_achieved": rosc,
            "survived_to_discharge": survived_discharge,
            "hospital_los_days": random.randint(1, 45) if survived_discharge else random.randint(1, 14),
            "primary_diagnosis_icd10": icd,
            "primary_diagnosis": ICD10_CARDIAC[icd],
            "consent_status": random.choice(CONSENT_STATUSES),
            "follow_up_30d": random.choice(FOLLOW_UP_STATUSES),
            "follow_up_90d": random.choice(FOLLOW_UP_STATUSES),
            "data_complete": random.random() > 0.1,
            "gdpr_compliant": True,
        })
    return records


def generate_outcomes_summary(records: list[dict]) -> dict[str, Any]:
    total = len(records)
    rosc = sum(1 for r in records if r["rosc_achieved"])
    survived = sum(1 for r in records if r["survived_to_discharge"])
    ecpr = sum(1 for r in records if r["ecpr_initiated"])
    complete = sum(1 for r in records if r["data_complete"])
    return {
        "total_patients": total,
        "ecpr_initiated": ecpr,
        "rosc_rate_pct": round(rosc / total * 100, 1),
        "survival_to_discharge_pct": round(survived / total * 100, 1),
        "data_completeness_pct": round(complete / total * 100, 1),
        "rosc_count": rosc,
        "survived_count": survived,
    }


def generate_research_participants(registry: list[dict]) -> list[dict]:
    """Subset of patients enrolled in the HEMS research study."""
    enrolled = [r for r in registry if r["consent_status"] in ("Consent Given", "Consent Waived (Emergency)")]
    return [
        {
            "participant_id": f"HEMS-{i+1:04d}",
            "patient_id": p["patient_id"],
            "consent_status": p["consent_status"],
            "enrollment_date": p["arrest_date"],
            "follow_up_30d_status": p["follow_up_30d"],
            "follow_up_90d_status": p["follow_up_90d"],
            "data_locked": random.random() > 0.3,
            "gdpr_compliant": True,
        }
        for i, p in enumerate(enrolled)
    ]


if __name__ == "__main__":
    registry = generate_ecpr_registry(200)
    summary = generate_outcomes_summary(registry)
    participants = generate_research_participants(registry)
    print(f"Registry: {summary['total_patients']} patients, ROSC rate: {summary['rosc_rate_pct']}%")
    print(f"Survival to discharge: {summary['survival_to_discharge_pct']}%")
    print(f"Research participants enrolled: {len(participants)}")
