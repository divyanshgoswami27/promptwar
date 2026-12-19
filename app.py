import os
import hashlib
import json
import time
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from core.analytics import analyze
from core.embeddings import embed_texts
from core.ingestion import ALLOWED, MAX_BYTES, MAX_TOTAL_BYTES, ingest_files
from core.insights import answer_question, is_provider_error, make_plan
from core.providers.nvidia_decider import assess_plan
from core.report import build_report
from core.retrieval import EvidenceIndex
from core.admin_auth import authenticate, credentials_ready, session_valid
from core import vercel_storage
from ui.components import (
    inject_styles,
    render_brand_header,
    render_citation_pill,
    render_empty_hero,
    render_kpi_card,
    render_observation_item,
    render_privacy_footer,
    render_section_heading,
)

load_dotenv()

st.set_page_config(
    page_title="Apka Saal",
    page_icon="Y",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_styles()


def clear_private_session():
    for key in (
        "records", "index", "index_mode", "index_mode_label", "index_record_ids",
        "last_answer", "last_plan", "last_decision", "current_analysis_id",
        "saved_analysis_digest", "saved_upload_fingerprints", "restored_report",
    ):
        st.session_state.pop(key, None)


def require_admin():
    current = st.session_state.get("yearlens_admin_session")
    if current and not session_valid(current):
        clear_private_session()
        st.session_state.pop("yearlens_admin_session", None)
        st.session_state["auth_notice"] = "Your session expired. Sign in again to continue."
    if st.session_state.get("yearlens_admin_session") and session_valid(st.session_state["yearlens_admin_session"]):
        st.sidebar.caption("Signed in as admin")
        if st.sidebar.button("Sign out", key="yearlens_signout"):
            clear_private_session()
            st.session_state.pop("yearlens_admin_session", None)
            st.rerun()
        return
    if not credentials_ready():
        if os.getenv("VERCEL") or os.getenv("VERCEL_ENV"):
            render_brand_header(analysis_ready=bool(os.getenv("GEMINI_API_KEY")), review_ready=False, retrieval_label=None, storage_ready=vercel_storage.storage_configured())
            st.error("Admin sign-in is not configured. Add ADMIN_PASSWORD as a private Vercel environment secret with at least 12 characters before serving the app.")
            st.stop()
        st.sidebar.warning("Local session mode: admin sign-in is not configured.")
        return
    render_brand_header(analysis_ready=bool(os.getenv("GEMINI_API_KEY")), review_ready=False, retrieval_label=None, storage_ready=vercel_storage.storage_configured())
    st.markdown("### Sign in to your YearLens workspace")
    st.caption("Private admin access for your saved records, plans, and reports.")
    notice = st.session_state.pop("auth_notice", None)
    if notice:
        st.warning(notice)
    with st.form("yearlens_admin_login"):
        username = st.text_input("Admin ID", value="admin", autocomplete="username")
        password = st.text_input("Password", type="password", autocomplete="current-password")
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        if authenticate(username, password):
            st.session_state["yearlens_admin_session"] = {"login_at": time.time()}
            st.rerun()
        st.error("The admin ID or password is incorrect.")
    st.stop()


require_admin()
st.sidebar.caption(f"Private Vercel Blob storage: {'configured' if vercel_storage.storage_configured() else 'session only'}")


class RestoredUpload:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


saved_storage_available = vercel_storage.storage_configured()
if saved_storage_available:
    try:
        with st.sidebar.expander("Restore saved data"):
            saved_analyses = vercel_storage.list_saved("analyses")
            if saved_analyses:
                analysis_labels = [f"{row.get('label', 'Analysis')} · {row['id']}" for row in saved_analyses]
                analysis_by_label = dict(zip(analysis_labels, saved_analyses))
                chosen_analysis = st.selectbox("Saved analysis", analysis_labels, key="saved_analysis_choice")
                if st.button("Restore analysis", key="restore_analysis"):
                    restored = vercel_storage.load_analysis(analysis_by_label[chosen_analysis]["id"])
                    st.session_state.records = restored["records"]
                    st.session_state.current_analysis_id = analysis_by_label[chosen_analysis]["id"]
                    st.session_state.last_plan = restored.get("plan")
                    st.rerun()
            else:
                st.caption("No saved analyses yet.")

            saved_plans = vercel_storage.list_saved("plans")
            if saved_plans:
                plan_labels = [f"{row.get('label', 'Plan')} · {row['id']}" for row in saved_plans]
                plan_by_label = dict(zip(plan_labels, saved_plans))
                chosen_plan = st.selectbox("Saved plan", plan_labels, key="saved_plan_choice")
                if st.button("Restore plan", key="restore_plan"):
                    st.session_state.last_plan = vercel_storage.load_plan(plan_by_label[chosen_plan]["id"])["plan"]
                    st.rerun()

            saved_reports = vercel_storage.list_saved("reports")
            if saved_reports:
                report_labels = [f"{row.get('label', 'Report')} · {row['id']}" for row in saved_reports]
                report_by_label = dict(zip(report_labels, saved_reports))
                chosen_report = st.selectbox("Saved report", report_labels, key="saved_report_choice")
                if st.button("Restore report", key="restore_report"):
                    st.session_state.restored_report = vercel_storage.load_report(report_by_label[chosen_report]["id"])["html"]
                    st.rerun()

            saved_uploads = vercel_storage.list_saved("uploads")
            if saved_uploads:
                upload_labels = [f"{row.get('filename', 'Upload')} · {row['id']}" for row in saved_uploads]
                upload_by_label = dict(zip(upload_labels, saved_uploads))
                chosen_upload = st.selectbox("Saved original file", upload_labels, key="saved_upload_choice")
                upload_meta = upload_by_label[chosen_upload]
                try:
                    _, file_bytes = vercel_storage.download_upload(upload_meta["id"])
                    st.download_button("Download original file", file_bytes, upload_meta.get("filename", "upload"), upload_meta.get("content_type", "application/octet-stream"), key="download_saved_upload")
                    if st.button("Load file into this session", key="restore_upload"):
                        st.session_state.records = ingest_files([RestoredUpload(upload_meta.get("filename", "upload.txt"), file_bytes)])
                        st.session_state.current_analysis_id = None
                        st.rerun()
                    st.checkbox("Confirm deletion of this saved file", key="confirm_delete_upload")
                    if st.button("Delete saved file", key="delete_saved_upload", disabled=not st.session_state.get("confirm_delete_upload")):
                        vercel_storage.delete_saved("uploads", upload_meta["id"])
                        st.session_state.confirm_delete_upload = False
                        st.success("Saved upload deleted.")
                        st.rerun()
                except vercel_storage.StorageUnavailable as exc:
                    st.error(f"Private storage unavailable; the file is not available: {exc}")
            if saved_analyses or saved_plans or saved_reports or saved_uploads:
                st.checkbox("Confirm deletion of all saved data", key="confirm_delete_all_data")
                if st.button("Delete all saved YearLens data", key="delete_all_saved", disabled=not st.session_state.get("confirm_delete_all_data")):
                    try:
                        vercel_storage.delete_all_admin_data()
                        clear_private_session()
                        st.session_state.confirm_delete_all_data = False
                        st.success("All saved YearLens data was deleted.")
                        st.rerun()
                    except vercel_storage.StorageUnavailable as exc:
                        st.error(f"Could not delete saved data: {exc}")
    except vercel_storage.StorageUnavailable as exc:
        st.sidebar.error(f"Private storage unavailable; records remain in this browser session only: {exc}")

analysis_ready = bool(os.getenv("GEMINI_API_KEY"))
review_ready = bool(os.getenv("NVIDIA_API_KEY") or os.getenv("api_key"))

max_file_mb = MAX_BYTES // (1024 * 1024)
max_total_mb = MAX_TOTAL_BYTES // (1024 * 1024)
allowed_label = ", ".join(sorted(ext.upper() for ext in ALLOWED))

render_brand_header(
    analysis_ready=analysis_ready,
    review_ready=review_ready,
    retrieval_label=st.session_state.get("index_mode_label"),
    storage_ready=vercel_storage.storage_configured(),
)

with st.expander("Add your records", expanded=not bool(st.session_state.get("records"))):
    uploads = st.file_uploader(
        "Upload journals, calendars, expense sheets, activity logs, or retrospectives",
        type=sorted(ALLOWED),
        accept_multiple_files=True,
        help=(
            f"Supported: {allowed_label}. Processed in memory for this session. "
            f"Limit: {max_file_mb} MB per file, {max_total_mb} MB combined."
        ),
    )
    if uploads:
        try:
            records = ingest_files(uploads)
            st.session_state.records = records
            st.session_state.current_analysis_id = None
            st.session_state.saved_analysis_digest = None
            if saved_storage_available:
                for uploaded in uploads:
                    raw = uploaded.getvalue()
                    upload_id = hashlib.sha256(uploaded.name.encode("utf-8") + raw).hexdigest()[:32]
                    try:
                        vercel_storage.save_upload(uploaded.name, raw, getattr(uploaded, "type", "application/octet-stream"), upload_id)
                    except vercel_storage.StorageUnavailable as exc:
                        st.error(f"This file was processed for the current session but was not saved to private storage: {exc}")
        except Exception as exc:
            st.error(str(exc))

records = st.session_state.get("records", [])

if not records:
    render_empty_hero(storage_ready=saved_storage_available)
    render_privacy_footer(storage_ready=saved_storage_available)
    st.stop()

analytics = analyze(records)
analysis_digest = hashlib.sha256(json.dumps(records, sort_keys=True, default=str).encode("utf-8")).hexdigest()
if saved_storage_available and st.session_state.get("saved_analysis_digest") != analysis_digest:
    analysis_id = analysis_digest[:32]
    try:
        vercel_storage.save_analysis(
            {"records": records, "plan": st.session_state.get("last_plan")},
            analysis_id,
        )
        st.session_state.current_analysis_id = analysis_id
        st.session_state.saved_analysis_digest = analysis_digest
        st.session_state.storage_error = None
    except vercel_storage.StorageUnavailable as exc:
        st.session_state.storage_error = str(exc)
if st.session_state.get("storage_error"):
    st.warning(f"This analysis remains available in this session, but was not saved: {st.session_state.storage_error}")
texts = [r["text"] for r in records if r.get("text")]

if (
    "index_records" not in st.session_state
    or st.session_state.get("index_record_ids") != tuple(id(r) for r in records)
):
    vectors, mode = embed_texts(texts)
    st.session_state.index = EvidenceIndex(records, vectors, mode)
    st.session_state.index_mode = mode
    st.session_state.index_mode_label = (
        "Search: Context + Keywords" if "semantic" in str(mode).lower() else "Search: Keywords"
    )
    st.session_state.index_record_ids = tuple(id(r) for r in records)

index = st.session_state.index
mode = st.session_state.index_mode

monthly = analytics.get("monthly", [])
source_count = len({r["source"] for r in records})
observations = analytics.get("observations", [])

tabs = st.tabs(
    [
        "Overview",
        "Your Insights",
        "Your Year",
        "Your Year Ahead",
        "Your Year in Review",
    ]
)

# --- Tab 1: Overview ---
with tabs[0]:
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Records", f"{len(records):,}", "Parsed evidence entries")
    with k2:
        render_kpi_card("Sources", f"{source_count}", "Uploaded files in session")
    with k3:
        render_kpi_card(
            "Active Months",
            f"{len(monthly)}" if monthly else "—",
            "With recognized dates" if monthly else "No dates detected",
        )
    with k4:
        render_kpi_card(
            "Search Mode",
            "Context" if "semantic" in str(mode).lower() else "Keyword",
            str(mode),
        )

    st.write("")
    left, right = st.columns([3, 2], gap="large")
    with left:
        render_section_heading(
            "Monthly summary",
            "Statistics computed directly from recognized date and numeric columns.",
        )
        if monthly:
            st.dataframe(pd.DataFrame(monthly), use_container_width=True, hide_index=True)
        else:
            st.info("No dates could be recognized in the uploaded records.")

        if analytics.get("expenses") is not None:
            st.write("")
            render_section_heading("Expenses", "Detected expense entries from your files.")
            st.dataframe(analytics["expenses"], use_container_width=True, hide_index=True)

    with right:
        render_section_heading(
            "Evidence observations",
            "Reflects source coverage and parsing quality — no invented scores.",
        )
        if observations:
            for item in observations:
                render_observation_item(item)
        else:
            st.info("No additional observations were extracted from these files.")

# --- Tab 2: Your Insights ---
with tabs[1]:
    render_section_heading(
        "Your Insights",
        "Monthly patterns and trends calculated from your uploaded records.",
    )
    if monthly:
        df = pd.DataFrame(monthly).set_index("month")
        numeric_df = df.select_dtypes("number")
        if not numeric_df.empty:
            st.line_chart(numeric_df, height=340, use_container_width=True)
        st.write("")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No dates could be recognized in the uploaded records.")

# --- Tab 3: Your Year ---
with tabs[2]:
    render_section_heading(
        "Your Year",
        "Ask a question or challenge a conclusion. Apka Saal Guide answers from your own records.",
    )
    with st.container(border=True):
        q = st.text_input(
            "Ask a question about your year",
            placeholder="What took most of my energy in the second half of the year?",
        )
        challenge = st.text_input(
            "Challenge or refine a conclusion (optional)",
            placeholder="Focus only on entries from August onward…",
        )
        submitted = st.button("Explore answer", type="primary", disabled=not q)

    if submitted:
        with st.spinner("Looking through your records and preparing a grounded response…"):
            result = answer_question(q, challenge, index, analytics)
        st.session_state.last_answer = result

    last_answer = st.session_state.get("last_answer")
    if last_answer:
        st.markdown('<div class="yl-card">', unsafe_allow_html=True)
        st.markdown(last_answer["answer"])
        st.markdown("</div>", unsafe_allow_html=True)
        citations = last_answer.get("citations", [])
        if citations:
            st.caption("Supporting excerpts")
            pills_html = "".join(render_citation_pill(c) for c in citations)
            st.markdown(pills_html, unsafe_allow_html=True)

# --- Tab 4: Your Year Ahead ---
with tabs[3]:
    render_section_heading(
        "Your Year Ahead",
        "Shape a realistic plan and suggested actions grounded in what actually happened this year.",
    )
    if st.button("Build Your Year Ahead", type="primary"):
        with st.spinner("Shaping your plan from your evidence…"):
            plan = make_plan(index, analytics)
        if is_provider_error(plan):
            st.session_state.last_plan = None
            st.error(plan)
        else:
            st.session_state.last_plan = plan
            st.session_state.last_decision = None
            if saved_storage_available:
                try:
                    plan_id = vercel_storage.save_plan(plan)
                    st.session_state.last_plan_id = plan_id
                    current_id = st.session_state.get("current_analysis_id")
                    if current_id:
                        vercel_storage.save_analysis({"records": records, "plan": plan}, current_id)
                except vercel_storage.StorageUnavailable as exc:
                    st.warning(f"The plan is available for this session but was not saved: {exc}")

    plan_text = st.session_state.get("last_plan")
    if is_provider_error(plan_text):
        plan_text = None

    if plan_text:
        st.markdown('<div class="yl-card">', unsafe_allow_html=True)
        st.markdown(plan_text)
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        render_section_heading(
            "Review check (optional)",
            "Advisory check for potential risks and whether a human double-check is recommended. Nothing is executed or edited automatically.",
        )
        if st.button("Run a review check", key="decider_plan_check"):
            with st.spinner("Running advisory review check…"):
                decision, error = assess_plan(plan_text)
            if error:
                st.warning(error)
            else:
                st.session_state.last_decision = decision

        decision = st.session_state.get("last_decision")
        if decision:
            d1, d2, d3 = st.columns(3)
            with d1:
                render_kpi_card("Risk Level", str(decision["risk_level"]).title())
            with d2:
                render_kpi_card("Uncertainty Score", str(decision["uncertainty"]))
            with d3:
                render_kpi_card(
                    "Low-Risk Estimate",
                    f"{decision['safe_without_approval_probability']:.0%}",
                    "Advisory model estimate",
                )
            if decision["human_approval_recommended"]:
                st.warning("Human approval is recommended. This check does not authorize execution.")
            else:
                st.info("Estimated low risk, though this remains advisory and does not authorize execution.")

# --- Tab 5: Your Year in Review ---
with tabs[4]:
    render_section_heading(
        "Your Year in Review",
        "Download a calm, self-contained HTML summary of your year, observations, and plan.",
    )
    plan_for_report = st.session_state.get("last_plan") or "No plan generated in this session yet."
    r1, r2, r3 = st.columns(3)
    with r1:
        render_kpi_card("Records Included", f"{len(records):,}")
    with r2:
        render_kpi_card("Source Files", f"{source_count}")
    with r3:
        render_kpi_card(
            "Plan Status",
            "Included" if st.session_state.get("last_plan") else "Not yet built",
        )

    st.write("")
    report = build_report(records, analytics, plan_for_report)
    if st.button("Save this report privately", disabled=not saved_storage_available):
        try:
            report_id = vercel_storage.save_report(report)
            st.session_state.current_report_id = report_id
            st.success("Report saved to private Vercel storage.")
        except vercel_storage.StorageUnavailable as exc:
            st.error(f"Report remains downloadable for this session but was not saved: {exc}")
    st.download_button(
        "Download Year in Review",
        report,
        "apka-saal-review.html",
        "text/html",
        type="primary",
    )
    restored_report = st.session_state.get("restored_report")
    if restored_report:
        st.download_button(
            "Download restored saved report",
            restored_report,
            "apka-saal-saved-review.html",
            "text/html",
            key="download_restored_report",
        )

render_privacy_footer(storage_ready=saved_storage_available)
