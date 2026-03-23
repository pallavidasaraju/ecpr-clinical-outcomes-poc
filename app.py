"""
ECPR Clinical Outcomes Data Tracker
Demonstrates: clinical data collection/validation, GDPR-compliant patient registry management,
cardiac arrest outcomes analysis, and HEMS research participant tracking for NHS clinical research.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from sample_data import generate_ecpr_registry, generate_outcomes_summary, generate_research_participants

st.set_page_config(page_title="ECPR Clinical Outcomes Tracker", layout="wide", page_icon="🫀")

@st.cache_data
def load_data():
    registry = generate_ecpr_registry(250)
    summary = generate_outcomes_summary(registry)
    participants = generate_research_participants(registry)
    return pd.DataFrame(registry), summary, pd.DataFrame(participants)

df, summary, participants_df = load_data()

st.title("🫀 ECPR Clinical Outcomes Data Tracker")
st.caption("Barts Health NHS Trust & London's Air Ambulance — HEMS Research")
st.markdown("Demonstrates clinical data collection, GDPR-compliant patient registry management, cardiac arrest outcomes tracking, and HEMS research study data management.")
st.divider()

tab1, tab2, tab3 = st.tabs(["📊 Outcomes Dashboard", "🔍 Data Quality & Validation", "📋 Research Registry"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Patients", f"{summary['total_patients']:,}")
    col2.metric("ECPR Initiated", f"{summary['ecpr_initiated']:,}")
    col3.metric("ROSC Rate", f"{summary['rosc_rate_pct']}%")
    col4.metric("Survival to Discharge", f"{summary['survival_to_discharge_pct']}%")

    rhythm_counts = df["initial_rhythm"].value_counts().reset_index()
    rhythm_counts.columns = ["Rhythm", "Count"]
    fig = px.pie(rhythm_counts, names="Rhythm", values="Count", title="Initial Arrest Rhythm Distribution",
                 color_discrete_sequence=px.colors.qualitative.Set1)
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        site_counts = df["arrest_site"].value_counts().reset_index()
        site_counts.columns = ["Site", "Patients"]
        fig2 = px.bar(site_counts, x="Site", y="Patients", title="Cases by Hospital Site", color="Site")
        st.plotly_chart(fig2, use_container_width=True)
    with col_b:
        diag_counts = df["primary_diagnosis"].value_counts().reset_index()
        diag_counts.columns = ["Diagnosis (ICD-10)", "Count"]
        fig3 = px.bar(diag_counts, x="Count", y="Diagnosis (ICD-10)", orientation="h",
                      title="Primary Diagnoses", color="Count", color_continuous_scale="Reds")
        st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader("Data Quality Dashboard")
    st.info("GDPR-compliant data validation across the ECPR patient registry.")
    complete_pct = round(df["data_complete"].mean() * 100, 1)
    gdpr_pct = round(df["gdpr_compliant"].mean() * 100, 1)
    col1, col2, col3 = st.columns(3)
    col1.metric("Data Completeness", f"{complete_pct}%", delta="↑" if complete_pct >= 90 else "↓")
    col2.metric("GDPR Compliance", f"{gdpr_pct}%")
    col3.metric("Incomplete Records", str(int(df["data_complete"].eq(False).sum())))

    consent_counts = df["consent_status"].value_counts().reset_index()
    consent_counts.columns = ["Consent Status", "Count"]
    fig4 = px.bar(consent_counts, x="Consent Status", y="Count", title="Consent Status Distribution",
                  color="Consent Status")
    st.plotly_chart(fig4, use_container_width=True)

    with st.expander("Incomplete Records"):
        incomplete = df[~df["data_complete"]][["patient_id", "arrest_date", "arrest_site", "initial_rhythm", "consent_status"]]
        st.dataframe(incomplete, use_container_width=True)

with tab3:
    st.subheader("HEMS Research Participant Registry")
    st.success(f"{len(participants_df):,} participants enrolled in HEMS research study — all GDPR compliant.")

    fu_30 = participants_df["follow_up_30d_status"].value_counts().reset_index()
    fu_30.columns = ["Status", "Count"]
    col_a, col_b = st.columns(2)
    with col_a:
        fig5 = px.pie(fu_30, names="Status", values="Count", title="30-Day Follow-Up Status")
        st.plotly_chart(fig5, use_container_width=True)
    with col_b:
        fu_90 = participants_df["follow_up_90d_status"].value_counts().reset_index()
        fu_90.columns = ["Status", "Count"]
        fig6 = px.pie(fu_90, names="Status", values="Count", title="90-Day Follow-Up Status")
        st.plotly_chart(fig6, use_container_width=True)

    st.dataframe(participants_df[["participant_id", "consent_status", "follow_up_30d_status", "follow_up_90d_status", "data_locked"]].head(30), use_container_width=True)
