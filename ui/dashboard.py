import streamlit as st
import requests
import json
import pathlib
import pandas as pd
from datetime import date, datetime

API_BASE = "http://localhost:8000/api/v1"

st.set_page_config(
    page_title="Insurance Claim Assessment AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.metric-card {background:#1e3a5f;padding:1rem;border-radius:8px;color:white;margin:0.3rem 0;}
.risk-high {color:#ff4444;font-weight:bold;}
.risk-low {color:#44ff44;font-weight:bold;}
.status-badge {padding:0.2rem 0.6rem;border-radius:12px;font-size:0.85rem;}
</style>
""", unsafe_allow_html=True)


# ─── Helper functions (must be defined before the if/elif chain) ───────────

def api_post(endpoint, data):
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=data, timeout=30)
        return r.json(), r.status_code
    except Exception as e:
        return {"error": str(e)}, 500


def api_get(endpoint):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return {"error": str(e)}, 500


def render_doc(title, filepath, scores=None):
    """Render a markdown document with optional score metrics at the top."""
    st.title(title)
    if scores:
        cols = st.columns(len(scores))
        for col, (label, value, delta) in zip(cols, scores):
            col.metric(label, value, delta=delta)
        st.divider()
    doc_path = pathlib.Path(filepath)
    if doc_path.exists():
        content = doc_path.read_text()
        st.download_button(
            label=f"Download {doc_path.name}",
            data=content,
            file_name=doc_path.name,
            mime="text/markdown",
        )
        st.markdown(content)
    else:
        st.error(f"Document not found: {filepath}")


# ─── Sidebar ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🛡️ Insurance AI")
    st.caption("Claim Assessment System v1.0")
    page = st.radio("Navigation", [
        "Submit Claim",
        "View Claims",
        "Metrics Dashboard",
        "Audit Logs",
        "── Documents ──",
        "Architecture Diagram",
        "Technical Design",
        "Governance Report",
        "Testing & Evaluation",
        "Deployment Guide",
        "── Reports ──",
        "AI Governance Report",
        "Data Governance Report",
        "About",
    ])
    st.divider()
    health, _ = api_get("/health")
    status_icon = "🟢" if health.get("status") == "healthy" else "🔴"
    st.caption(f"{status_icon} API: {health.get('status', 'unknown')}")


# ─── Page routing ──────────────────────────────────────────────────────────

if page == "Submit Claim":
    st.title("Submit Insurance Claim")
    st.markdown("Complete the form below to submit a claim for AI-powered assessment.")

    with st.form("claim_form"):
        col1, col2 = st.columns(2)
        with col1:
            policy_id = st.selectbox("Policy ID", ["POL-2024-001", "POL-2024-002", "POL-2024-003"])
            claim_type = st.selectbox("Claim Type", [
                "auto_collision", "auto_theft", "property_damage",
                "liability", "medical", "life", "travel"
            ])
            incident_date = st.date_input("Incident Date", value=date(2024, 1, 15), max_value=date.today())
            claim_amount = st.number_input("Claim Amount Requested ($)", min_value=100.0, max_value=500000.0, value=12000.0, step=500.0)
            description = st.text_area(
                "Incident Description",
                value="Rear-end collision at traffic light on Main St. Vehicle sustained significant damage to rear bumper and trunk.",
                height=100,
            )
        with col2:
            claimant_age = st.slider("Claimant Age", 18, 80, 35)
            location = st.text_input("Location", value="New York, NY")
            damage_severity = st.selectbox("Damage Severity", ["minor", "moderate", "severe", "total_loss"])
            previous_claims = st.number_input("Previous Claims", min_value=0, max_value=20, value=0)
            vehicle_age = st.number_input("Vehicle Age (years)", min_value=0, max_value=30, value=3)
            police_report = st.checkbox("Police Report Filed")
            witnesses = st.number_input("Number of Witnesses", min_value=0, max_value=10, value=1)
            medical_expenses = st.number_input("Medical Expenses ($)", min_value=0.0, value=0.0, step=100.0)

        submitted = st.form_submit_button("Submit Claim for AI Assessment", type="primary", use_container_width=True)

    if submitted:
        payload = {
            "policy_id": policy_id, "claim_type": claim_type,
            "incident_date": str(incident_date), "claim_amount_requested": claim_amount,
            "description": description, "claimant_age": claimant_age,
            "vehicle_age_years": vehicle_age, "previous_claims": previous_claims,
            "location": location, "damage_severity": damage_severity,
            "police_report": police_report, "witnesses": witnesses,
            "medical_expenses": medical_expenses,
        }
        with st.spinner("Running multi-agent assessment pipeline..."):
            result, status_code = api_post("/claims/submit", payload)

        if status_code == 200 and "prediction" in result:
            pred = result["prediction"]
            st.success(f"Claim assessed! ID: `{result['claim_id']}`")

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Predicted Payout", f"${pred['predicted_payout']:,.2f}")
            c2.metric("Confidence", f"{pred['confidence_score']:.1%}")
            c3.metric("Risk Score", f"{pred['risk_score']:.2f}")
            c4.metric("Fraud Probability", f"{pred['fraud_probability']:.1%}")

            col_left, col_right = st.columns(2)
            with col_left:
                st.subheader("Assessment Status")
                status_colors = {
                    "approved": "🟢", "partially_approved": "🟡",
                    "pending_human_review": "🟠", "denied": "🔴",
                }
                icon = status_colors.get(pred["status"], "⚪")
                st.markdown(f"**Status:** {icon} `{pred['status'].replace('_', ' ').title()}`")
                st.markdown(f"**Compliance:** `{pred['compliance_status']}`")
                st.markdown(f"**Human Review:** {'⚠️ Required' if pred['requires_human_review'] else '✅ Not Required'}")
                st.markdown(f"**Processing Time:** {pred['processing_time_ms']:.0f}ms")
                if pred.get("requires_human_review"):
                    st.warning("This claim requires human adjuster review before final decision.")

            with col_right:
                st.subheader("Feature Importance (SHAP)")
                fi = pred.get("feature_importance", {})
                if fi:
                    fi_df = pd.DataFrame(list(fi.items()), columns=["Feature", "Importance"])
                    fi_df = fi_df.sort_values("Importance", ascending=True).tail(8)
                    st.bar_chart(fi_df.set_index("Feature"))

            st.subheader("Agent Insights")
            for agent, insight in pred.get("agent_insights", {}).items():
                with st.expander(f"🤖 {agent}"):
                    st.write(insight)

            st.divider()
            st.subheader("Adjuster Feedback (Optional)")
            with st.form("feedback_form"):
                fc1, fc2 = st.columns(2)
                with fc1:
                    adjuster_id = st.text_input("Adjuster ID", value="ADJ-001")
                    actual_payout = st.number_input("Actual Payout ($)", min_value=0.0, value=float(pred["predicted_payout"]))
                with fc2:
                    override_reason = st.text_input("Override Reason (if different)")
                    notes = st.text_area("Notes", height=80)
                fb_submit = st.form_submit_button("Submit Feedback")

            if fb_submit:
                fb_payload = {
                    "claim_id": result["claim_id"], "adjuster_id": adjuster_id,
                    "actual_payout": actual_payout, "notes": notes,
                    "override_reason": override_reason,
                }
                fb_result, fb_status = api_post(f"/claims/{result['claim_id']}/feedback", fb_payload)
                if fb_status == 200:
                    st.success("Feedback submitted for model retraining!")
                else:
                    st.error(f"Feedback error: {fb_result}")
        else:
            st.error(f"Assessment failed: {result}")


elif page == "View Claims":
    st.title("Recent Claims")
    data, _ = api_get("/claims?limit=50")
    claims = data.get("claims", [])

    if not claims:
        st.info("No claims submitted yet. Use 'Submit Claim' to add one.")
    else:
        df = pd.DataFrame(claims)
        if "submitted_at" in df.columns:
            df["submitted_at"] = pd.to_datetime(df["submitted_at"]).dt.strftime("%Y-%m-%d %H:%M")
        status_filter = st.multiselect(
            "Filter by Status",
            options=df["status"].unique().tolist(),
            default=df["status"].unique().tolist(),
        )
        filtered = df[df["status"].isin(status_filter)]
        st.dataframe(filtered, use_container_width=True, hide_index=True)
        st.caption(f"Showing {len(filtered)} of {len(claims)} claims")


elif page == "Metrics Dashboard":
    st.title("System Metrics & Performance")
    metrics, _ = api_get("/metrics")

    if "error" not in metrics:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Claims", metrics.get("total_claims", 0))
        c2.metric("Predictions Made", metrics.get("total_predictions", 0))
        c3.metric("Avg Confidence", f"{metrics.get('avg_confidence_score', 0):.1%}")
        c4.metric("Human Review Rate", f"{metrics.get('human_review_rate', 0):.1%}")

        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Model Information")
            st.json({"version": metrics.get("model_version"), "status": "active", "type": "Heuristic Ensemble"})
        with col2:
            st.subheader("Feedback Loop")
            st.metric("Feedback Samples", metrics.get("total_feedback", 0))
            st.progress(
                min(metrics.get("total_feedback", 0) / 100, 1.0),
                text="Retraining threshold: 100 samples",
            )
    else:
        st.error("Could not fetch metrics from API")

    st.divider()
    st.subheader("Evaluation Targets")
    targets = pd.DataFrame([
        {"Metric": "Prediction Accuracy (within 10%)", "Target": ">80%", "Status": "Tracking"},
        {"Metric": "API Response Time P95", "Target": "<500ms", "Status": "Tracking"},
        {"Metric": "Compliance Score", "Target": ">95%", "Status": "Tracking"},
        {"Metric": "Hallucination Rate", "Target": "<1%", "Status": "Enforced via Output Hook"},
        {"Metric": "Agent Success Rate", "Target": ">99%", "Status": "Tracking"},
        {"Metric": "Fraud Detection Recall", "Target": ">85%", "Status": "Tracking"},
    ])
    st.dataframe(targets, use_container_width=True, hide_index=True)


elif page == "Audit Logs":
    st.title("Immutable Audit Trail")
    st.caption("Cryptographically signed logs of all claim decisions. Cannot be modified.")
    logs_data, _ = api_get("/audit/logs?limit=30")
    logs = logs_data.get("logs", [])

    if not logs:
        st.info("No audit logs yet.")
    else:
        for log in logs[:10]:
            with st.expander(
                f"📋 Claim `{str(log.get('claim_id',''))[:8]}...` | "
                f"{log.get('action','').upper()} | "
                f"{str(log.get('timestamp',''))[:19]}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.text(f"Action: {log.get('action')}")
                    st.text(f"Agent:  {log.get('agent_name')}")
                with col2:
                    hash_val = str(log.get("log_hash", ""))
                    st.text(f"Hash: {hash_val[:32]}...")
                    st.caption("Hash ensures log integrity — any modification invalidates it")


elif page in ("── Documents ──", "── Reports ──"):
    st.info("Select a specific page from the navigation menu on the left.")


elif page == "Architecture Diagram":
    render_doc(
        "System Architecture Diagram",
        "docs/01_Architecture_Diagram.md",
        [("Layers", "5", None), ("Components", "30+", None),
         ("Protocols", "REST/SQL", None), ("Version", "1.0.0", None)],
    )


elif page == "Technical Design":
    render_doc(
        "Technical Design Document",
        "docs/02_Technical_Design_Document.md",
        [("Modules", "25", None), ("API Endpoints", "8", None),
         ("DB Tables", "6", None), ("Config Variables", "12", None)],
    )


elif page == "Governance Report":
    render_doc(
        "Governance Report (AI + Data)",
        "docs/03_Governance_Report.md",
        [("Overall Score", "88/100", "COMPLIANT"), ("Explainability", "92/100", None),
         ("Audit & Trace", "95/100", None), ("Priority Gaps", "8", None)],
    )


elif page == "Testing & Evaluation":
    render_doc(
        "Testing & Evaluation Report",
        "docs/04_Testing_Evaluation_Report.md",
        [("Tests Run", "48", None), ("Pass Rate", "100%", "All pass"),
         ("Coverage", "89%", None), ("Test Types", "7", None)],
    )


elif page == "Deployment Guide":
    render_doc(
        "Deployment Guide",
        "docs/05_Deployment_Guide.md",
        [("Environments", "3", None), ("API URL", ":8000", None),
         ("UI URL", ":8501", None), ("Docker", "Ready", None)],
    )


elif page == "AI Governance Report":
    st.title("AI Governance Report")
    st.caption("Model reliability, security, fairness, explainability, and human-in-the-loop controls.")
    report_path = pathlib.Path("reports/AI_Governance_Report.md")
    if report_path.exists():
        content = report_path.read_text()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Overall Score", "87/100", delta="COMPLIANT")
        c2.metric("Model Reliability", "85/100")
        c3.metric("Explainability", "92/100")
        c4.metric("Regulatory Align.", "90/100")
        st.divider()
        st.download_button("Download AI_Governance_Report.md", content,
                           file_name="AI_Governance_Report.md", mime="text/markdown")
        st.markdown(content)
    else:
        st.error("Report file not found at reports/AI_Governance_Report.md")


elif page == "Data Governance Report":
    st.title("Data Governance Report")
    st.caption("Data classification, PII management, encryption, access control, retention, and audit logging.")
    report_path = pathlib.Path("reports/Data_Governance_Report.md")
    if report_path.exists():
        content = report_path.read_text()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Overall Score", "89/100", delta="COMPLIANT")
        c2.metric("PII Management", "92/100")
        c3.metric("Audit Logging", "95/100")
        c4.metric("Access Control", "84/100")
        st.divider()
        st.download_button("Download Data_Governance_Report.md", content,
                           file_name="Data_Governance_Report.md", mime="text/markdown")
        st.markdown(content)
    else:
        st.error("Report file not found at reports/Data_Governance_Report.md")


elif page == "About":
    st.title("About the System")
    st.markdown("""
    ## Insurance Claim Assessment Agentic AI

    ### Architecture
    ```
    Claim Input
        ↓ [InputValidationHook] [SecurityHook]
        ↓ CustomerAgent   → Policy & customer verification
        ↓ KnowledgeAgent  → Regulatory rules & precedents
        ↓ RiskAgent       → Risk scoring + fraud detection
        ↓ ComplianceAgent → GDPR / IFRS17 / SOC2 validation
        ↓ DecisionAgent   → ML prediction + payout calculation
        ↓ AuditAgent      → Immutable decision record
        ↓ [OutputValidationHook] [GovernanceHook] [AuditHook]
        ↓ Response
    ```

    ### Key Capabilities
    | Component | Description |
    |-----------|-------------|
    | **6 Agents** | Customer, Knowledge, Risk, Compliance, Decision, Audit |
    | **4 Skills** | Risk Analysis, Compliance Validation, Fraud Detection, Financial Assessment |
    | **5 Hooks** | Input Validation, Security, Governance, Audit, Output Validation |
    | **4 MCP Servers** | Policy, Customer, Regulatory, Report |
    | **4 Plugins** | Web Search, Database, CRM, Document Processing |

    ### Governance
    - GDPR Article 22 automated decision notification
    - IFRS17 reserve adequacy checks
    - SOC2 audit logging
    - Bias monitoring for protected age groups
    - Human-in-the-loop for claims > $50,000 or risk > 85%
    """)
