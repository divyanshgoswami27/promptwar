import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from core.ingestion import ingest_files
from core.analytics import analyze
from core.embeddings import embed_texts
from core.retrieval import EvidenceIndex
from core.insights import answer_question, make_plan
from core.report import build_report

load_dotenv()

st.set_page_config(page_title="YearLens AI", page_icon="🔎", layout="wide")
provider=st.sidebar.selectbox("AI provider", ["gemini", "nvidia"], index=0 if __import__("os").getenv("YEARLENS_PROVIDER", "gemini").lower()=="gemini" else 1)
__import__("os").environ["YEARLENS_PROVIDER"]=provider
st.sidebar.caption(f"Active provider: {provider.title()}")
st.title("🔎 YearLens AI")
st.caption("An evidence-backed review of your year. Uploaded files stay in this browser session; selected text may be sent to Gemini and the configured embedding provider when you ask for AI analysis.")
uploads = st.file_uploader("Add journals, calendars, expenses, activity logs, or retrospectives", type=["pdf","csv","txt","json"], accept_multiple_files=True, help="Files are processed in memory and limited to 10 MB each.")
if uploads:
    try:
        records = ingest_files(uploads)
        st.session_state.records = records
    except Exception as e: st.error(str(e))
records = st.session_state.get("records", [])
if not records:
    st.info("Upload one or more files to start. No sample statistics are shown.")
    st.stop()
analytics = analyze(records)
texts = [r["text"] for r in records if r.get("text")]
if "index_records" not in st.session_state or st.session_state.get("index_record_ids") != tuple(id(r) for r in records):
    vectors, mode = embed_texts(texts)
    st.session_state.index = EvidenceIndex(records, vectors, mode)
    st.session_state.index_mode = mode
    st.session_state.index_record_ids = tuple(id(r) for r in records)
index = st.session_state.index
mode = st.session_state.index_mode
st.caption(f"Retrieval mode: **{mode}**")
tabs = st.tabs(["Overview", "Monthly insights", "Ask Your Year AI", "Next-year planner", "Shareable report"])
with tabs[0]:
    st.subheader("Data overview")
    st.write(f"{len(records)} evidence records from {len(set(r['source'] for r in records))} file(s).")
    st.dataframe(pd.DataFrame(analytics.get("monthly", [])), use_container_width=True)
    if analytics.get("expenses") is not None:
        st.subheader("Expenses"); st.dataframe(analytics["expenses"], use_container_width=True)
    st.subheader("Evidence observations")
    for item in analytics.get("observations", []): st.write("• " + item)
    st.caption("Confidence reflects source coverage and parsing quality; statistics below are computed from recognized date and numeric columns.")
with tabs[1]:
    st.subheader("Monthly patterns")
    monthly=analytics.get("monthly", [])
    if monthly:
        df=pd.DataFrame(monthly).set_index("month")
        st.line_chart(df.select_dtypes("number"))
        st.dataframe(df, use_container_width=True)
    else: st.info("No dates could be recognized in the uploaded records.")
with tabs[2]:
    q=st.text_input("Ask a question about your year")
    challenge=st.text_input("Challenge or refine a conclusion (optional)")
    if st.button("Answer", type="primary", disabled=not q):
        with st.spinner("Finding evidence and preparing a grounded answer…"):
            result=answer_question(q, challenge, index, analytics)
        st.markdown(result["answer"])
        for c in result["citations"]: st.caption(c)
with tabs[3]:
    st.subheader("Next-year plan")
    if st.button("Generate plan"):
        with st.spinner("Building a plan from your evidence…"): plan=make_plan(index, analytics)
        st.session_state.last_plan=plan
        st.markdown(plan)
with tabs[4]:
    st.subheader("Shareable year-in-review")
    plan=st.session_state.get("last_plan", "No plan generated in this session yet.")
    report=build_report(records, analytics, plan)
    st.download_button("Download HTML report", report, "yearlens-review.html", "text/html")
