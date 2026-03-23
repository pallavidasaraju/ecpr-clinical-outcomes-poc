"""Tests for ECPR Clinical Outcomes Data Tracker."""
import pytest
from sample_data import generate_ecpr_registry, generate_outcomes_summary, generate_research_participants


def test_registry_count():
    records = generate_ecpr_registry(50)
    assert len(records) == 50


def test_record_fields():
    records = generate_ecpr_registry(10)
    required = ["patient_id", "arrest_date", "arrest_site", "initial_rhythm", "ecpr_initiated",
                "rosc_achieved", "survived_to_discharge", "hospital_los_days", "primary_diagnosis_icd10",
                "consent_status", "follow_up_30d", "follow_up_90d", "data_complete", "gdpr_compliant"]
    for r in records:
        for field in required:
            assert field in r, f"Missing field: {field}"


def test_gdpr_always_true():
    records = generate_ecpr_registry(100)
    for r in records:
        assert r["gdpr_compliant"] is True


def test_icd10_codes_valid():
    valid = {"I46.0", "I46.9", "I21.9"}
    records = generate_ecpr_registry(50)
    for r in records:
        assert r["primary_diagnosis_icd10"] in valid


def test_los_positive():
    records = generate_ecpr_registry(100)
    for r in records:
        assert r["hospital_los_days"] >= 1


def test_outcomes_summary_fields():
    records = generate_ecpr_registry(100)
    summary = generate_outcomes_summary(records)
    for field in ["total_patients", "ecpr_initiated", "rosc_rate_pct", "survival_to_discharge_pct", "data_completeness_pct"]:
        assert field in summary


def test_outcomes_totals():
    records = generate_ecpr_registry(100)
    summary = generate_outcomes_summary(records)
    assert summary["total_patients"] == 100
    assert 0 <= summary["rosc_rate_pct"] <= 100
    assert 0 <= summary["survival_to_discharge_pct"] <= 100


def test_research_participants_subset():
    records = generate_ecpr_registry(100)
    participants = generate_research_participants(records)
    assert len(participants) <= len(records)
    assert len(participants) > 0


def test_research_participant_fields():
    records = generate_ecpr_registry(50)
    participants = generate_research_participants(records)
    for p in participants:
        assert "participant_id" in p
        assert "consent_status" in p
        assert p["gdpr_compliant"] is True


def test_consent_statuses_valid():
    valid = {"Consent Given", "Consent Waived (Emergency)", "Deferred Consent", "Declined"}
    records = generate_ecpr_registry(50)
    for r in records:
        assert r["consent_status"] in valid
