"""Reusable Precast Brutalist UI components and design system for Apka Saal."""

import html
import streamlit as st

APKA_SAAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,500,0,0&display=swap');

:root {
  --yl-bg: #f4f4f0;
  --yl-surface: #ffffff;
  --yl-surface-2: #e8e8e2;
  --yl-border: #000000;
  --yl-text: #000000;
  --yl-muted: #262626;
  --yl-subtle: #525252;
  --yl-accent: #facc15;
  --yl-emerald: #22c55e;
  --yl-amber: #ff6b00;
  --yl-shadow: 4px 4px 0px #000000;
  --yl-shadow-sm: 2px 2px 0px #000000;
  --yl-font-sans: 'Space Grotesk', 'Helvetica Neue', Arial, sans-serif;
  --yl-font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
}

.material-symbols-outlined {
  font-family: 'Material Symbols Outlined';
  font-weight: normal;
  font-style: normal;
  font-size: 1.05rem;
  line-height: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  vertical-align: middle;
  font-variation-settings: 'FILL' 0, 'wght' 500, 'GRAD' 0, 'opsz' 20;
}

html, body, [class*="css"] {
  font-family: var(--yl-font-sans);
  color: var(--yl-text);
}

.stApp {
  background: var(--yl-bg);
  color: var(--yl-text);
  overflow-x: hidden;
}

[data-testid="stHeader"] {
  background: var(--yl-bg) !important;
  border-bottom: 2px solid #000000;
}

[data-testid="stExpander"] {
  background: var(--yl-surface) !important;
  border: 3px solid #000000 !important;
  border-radius: 0 !important;
  box-shadow: var(--yl-shadow) !important;
  margin-bottom: 1.25rem;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary:hover,
[data-testid="stExpander"] details > summary {
  background: var(--yl-surface-2) !important;
  color: #000000 !important;
  font-family: var(--yl-font-mono) !important;
  font-weight: 700 !important;
  text-transform: uppercase;
  padding: 0.75rem 1rem !important;
  border-bottom: 2px solid #000000;
}

[data-testid="stExpander"] summary svg,
[data-testid="stExpander"] p,
[data-testid="stExpander"] label,
[data-testid="stExpander"] small {
  color: #000000 !important;
  fill: #000000 !important;
}

.block-container {
  max-width: 1180px;
  padding-top: 2rem;
  padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
  background-color: var(--yl-surface-2);
  border-right: 3px solid var(--yl-border);
}

/* Brand Header */
.yl-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.25rem;
  margin-bottom: 1.5rem;
  background: var(--yl-surface);
  border: 3px solid var(--yl-border);
  border-radius: 0;
  box-shadow: var(--yl-shadow);
}

.yl-brand {
  display: flex;
  align-items: center;
  gap: 0.85rem;
}

.yl-mark {
  width: 42px;
  height: 42px;
  border-radius: 0;
  background: var(--yl-accent);
  border: 3px solid var(--yl-border);
  box-shadow: var(--yl-shadow-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #000000;
}

.yl-brand-title {
  font-size: 1.4rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: -0.02em;
  color: var(--yl-text);
  line-height: 1.05;
}

.yl-brand-tag {
  font-family: var(--yl-font-mono);
  font-size: 0.74rem;
  color: var(--yl-muted);
  margin-top: 3px;
}

.yl-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
}

.yl-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.3rem 0.65rem;
  border-radius: 0;
  font-family: var(--yl-font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  border: 2px solid var(--yl-border);
  background: var(--yl-surface-2);
  color: var(--yl-text);
  box-shadow: var(--yl-shadow-sm);
}

.yl-pill.ok {
  background: var(--yl-emerald);
  color: #000000;
}

.yl-pill.accent {
  background: var(--yl-accent);
  color: #000000;
}

.yl-pill.warn {
  background: var(--yl-amber);
  color: #000000;
}

.yl-dot {
  width: 7px;
  height: 7px;
  border-radius: 0;
  background: #000000;
}

/* Hero Empty State */
.yl-hero {
  background: var(--yl-surface);
  border: 3px solid var(--yl-border);
  border-radius: 0;
  box-shadow: 6px 6px 0 #000000;
  padding: 2rem 2rem 1.75rem;
  margin-bottom: 1.5rem;
}

.yl-eyebrow {
  display: inline-block;
  font-family: var(--yl-font-mono);
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #000000;
  background: var(--yl-accent);
  border: 2px solid #000000;
  padding: 0.2rem 0.55rem;
  margin-bottom: 0.9rem;
}

.yl-hero h1 {
  font-family: var(--yl-font-sans);
  font-size: clamp(2rem, 4vw, 3rem);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: -0.03em;
  color: var(--yl-text);
  margin: 0 0 0.75rem;
  line-height: 1.02;
}

.yl-hero p {
  font-size: 1rem;
  line-height: 1.55;
  color: var(--yl-muted);
  max-width: 680px;
  margin: 0 0 1.25rem;
}

.yl-chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.yl-chip {
  font-family: var(--yl-font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  color: #000000;
  background: var(--yl-surface-2);
  border: 2px solid #000000;
  padding: 0.26rem 0.55rem;
  border-radius: 0;
}

.yl-steps {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 1rem;
  margin-top: 1.4rem;
}

.yl-step {
  background: var(--yl-surface-2);
  border: 3px solid #000000;
  border-radius: 0;
  box-shadow: var(--yl-shadow-sm);
  padding: 1rem 1.1rem;
  transition: transform 0.1s ease, box-shadow 0.1s ease;
}

.yl-step:hover {
  background: var(--yl-surface);
  transform: translate(-2px, -2px);
  box-shadow: var(--yl-shadow);
}

.yl-step-num {
  font-family: var(--yl-font-mono);
  font-size: 0.76rem;
  font-weight: 700;
  color: #000000;
  margin-bottom: 0.45rem;
  display: flex;
  align-items: center;
  gap: 0.35rem;
}

.yl-step-title {
  font-size: 1rem;
  font-weight: 700;
  text-transform: uppercase;
  color: #000000;
  margin-bottom: 0.25rem;
}

.yl-step-desc {
  font-size: 0.85rem;
  line-height: 1.45;
  color: var(--yl-muted);
}

/* KPI Telemetry Cards */
.yl-kpi {
  background: var(--yl-surface);
  border: 3px solid #000000;
  border-radius: 0;
  box-shadow: var(--yl-shadow);
  padding: 1.1rem 1.2rem;
  height: 100%;
  transition: transform 0.1s ease, box-shadow 0.1s ease;
}

.yl-kpi:hover {
  background: var(--yl-accent);
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0 #000000;
}

.yl-kpi-label {
  font-family: var(--yl-font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--yl-muted);
  margin-bottom: 0.5rem;
}

.yl-kpi-value {
  font-family: var(--yl-font-mono);
  font-size: 1.85rem;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: #000000;
  font-variant-numeric: tabular-nums;
  line-height: 1.05;
}

.yl-kpi-sub {
  font-family: var(--yl-font-mono);
  font-size: 0.74rem;
  color: var(--yl-subtle);
  margin-top: 0.45rem;
}

/* Section Heading */
.yl-section-head {
  margin: 0.3rem 0 0.9rem;
  border-bottom: 2px solid #000000;
  padding-bottom: 0.4rem;
}

.yl-section-title {
  font-size: 1.15rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: -0.01em;
  color: #000000;
  margin: 0;
}

.yl-section-sub {
  font-family: var(--yl-font-mono);
  font-size: 0.78rem;
  color: var(--yl-muted);
  margin-top: 0.2rem;
}

/* Observation Card */
.yl-obs {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  padding: 0.75rem 0.9rem;
  margin-bottom: 0.6rem;
  background: var(--yl-surface);
  border: 2px solid #000000;
  border-radius: 0;
  box-shadow: var(--yl-shadow-sm);
  font-size: 0.88rem;
  line-height: 1.45;
  color: #000000;
}

.yl-obs-dot {
  width: 9px;
  height: 9px;
  min-width: 9px;
  border-radius: 0;
  background: var(--yl-accent);
  border: 2px solid #000000;
  margin-top: 0.35rem;
}

/* Narrative / Brief Card */
.yl-card {
  background: var(--yl-surface);
  border: 3px solid #000000;
  border-radius: 0;
  box-shadow: var(--yl-shadow);
  padding: 1.25rem 1.4rem;
  margin: 0.75rem 0;
}

/* Brutalist Links */
a, .yl-link {
  color: #000000 !important;
  font-family: var(--yl-font-mono);
  font-weight: 700;
  text-decoration: none;
  padding: 0.1rem 0.35rem;
  background: var(--yl-surface);
  border: 2px solid #000000;
  border-radius: 0;
  box-shadow: var(--yl-shadow-sm);
  transition: transform 0.1s ease, box-shadow 0.1s ease, background-color 0.1s ease;
}

a:hover, .yl-link:hover {
  background-color: var(--yl-accent);
  color: #000000 !important;
  transform: translate(-1px, -1px);
  box-shadow: var(--yl-shadow);
}

a:active, .yl-link:active {
  transform: translate(1px, 1px);
  box-shadow: 1px 1px 0 #000000;
}

.yl-citation {
  display: inline-block;
  margin: 0.3rem 0.45rem 0 0;
  padding: 0.25rem 0.6rem;
  border-radius: 0;
  font-family: var(--yl-font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  color: #000000;
  background: var(--yl-surface-2);
  border: 2px solid #000000;
  box-shadow: var(--yl-shadow-sm);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
  gap: 0.45rem;
  background: var(--yl-surface-2);
  padding: 0.45rem;
  border-radius: 0;
  border: 3px solid #000000;
  box-shadow: var(--yl-shadow);
  margin-bottom: 1.5rem;
}

.stTabs [data-baseweb="tab"] {
  border-radius: 0;
  padding: 0.45rem 0.9rem;
  color: #000000;
  font-family: var(--yl-font-mono);
  font-weight: 700;
  font-size: 0.8rem;
  text-transform: uppercase;
  border: 2px solid transparent;
}

.stTabs [aria-selected="true"] {
  background: var(--yl-accent) !important;
  color: #000000 !important;
  border: 2px solid #000000 !important;
  box-shadow: var(--yl-shadow-sm);
}

.stTabs [data-baseweb="tab-highlight"] {
  display: none;
}

/* File Uploader */
[data-testid="stFileUploader"] {
  background: var(--yl-surface) !important;
  border: 3px dashed #000000 !important;
  border-radius: 0 !important;
  padding: 0.75rem 1rem !important;
  color: #000000 !important;
}

[data-testid="stFileUploaderDropzone"] {
  background: var(--yl-surface-2) !important;
  color: #000000 !important;
  border: 2px solid #000000 !important;
  border-radius: 0 !important;
}

[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] small {
  color: #000000 !important;
}

[data-testid="stFileUploaderDropzone"] button {
  background: var(--yl-accent) !important;
  color: #000000 !important;
  border: 2px solid #000000 !important;
  border-radius: 0 !important;
  box-shadow: var(--yl-shadow-sm) !important;
  font-family: var(--yl-font-mono) !important;
  font-weight: 700 !important;
  min-height: 40px;
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
  border-radius: 0 !important;
  border: 3px solid #000000 !important;
  background: var(--yl-accent) !important;
  color: #000000 !important;
  box-shadow: var(--yl-shadow) !important;
  font-family: var(--yl-font-mono) !important;
  font-weight: 700 !important;
  text-transform: uppercase;
  font-size: 0.84rem !important;
  min-height: 42px;
  transition: transform 0.1s ease, box-shadow 0.1s ease;
}

.stButton > button:disabled, .stDownloadButton > button:disabled {
  background: var(--yl-surface-2) !important;
  color: var(--yl-subtle) !important;
  border-color: var(--yl-subtle) !important;
  box-shadow: none !important;
  cursor: not-allowed;
}

.stButton > button:hover, .stDownloadButton > button:hover {
  background: #fde047 !important;
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0 #000000 !important;
}

.stButton > button:active, .stDownloadButton > button:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0 #000000 !important;
}

/* Inputs */
.stTextInput input {
  border-radius: 0 !important;
  border: 2px solid #000000 !important;
  background: var(--yl-surface) !important;
  color: #000000 !important;
  font-family: var(--yl-font-mono) !important;
}

/* Tables & Alerts */
[data-testid="stDataFrame"] {
  border: 2px solid #000000;
  box-shadow: var(--yl-shadow-sm);
  border-radius: 0;
}

[data-testid="stAlert"] {
  border: 2px solid #000000 !important;
  border-radius: 0 !important;
  box-shadow: var(--yl-shadow-sm) !important;
  color: #000000 !important;
}

/* Accessible Focus Indicators */
button:focus-visible,
a:focus-visible,
input:focus-visible,
[data-baseweb="tab"]:focus-visible {
  outline: 3px solid #000000 !important;
  outline-offset: 2px !important;
}

/* Responsive Mobile Layout */
@media (max-width: 640px) {
  .block-container {
    padding-top: 1rem;
    padding-left: 0.75rem;
    padding-right: 0.75rem;
  }
  .yl-header, .yl-hero {
    padding: 1rem;
  }
  .yl-hero h1 {
    font-size: 1.75rem;
  }
  .stTabs [data-baseweb="tab-list"] {
    flex-wrap: wrap;
  }
}

/* Privacy Footer */
.yl-footer {
  margin-top: 2rem;
  padding: 0.9rem 1.1rem;
  background: var(--yl-surface-2);
  border: 2px solid #000000;
  font-family: var(--yl-font-mono);
  font-size: 0.74rem;
  line-height: 1.5;
  color: var(--yl-muted);
}
</style>
"""


def inject_styles() -> None:
    """Inject the Apka Saal Precast Brutalist UI stylesheet."""
    st.markdown(APKA_SAAL_CSS, unsafe_allow_html=True)


def render_brand_header(
    analysis_ready: bool,
    review_ready: bool,
    retrieval_label: str | None = None,
    storage_ready: bool = False,
) -> None:
    """Render the compact Apka Saal top navigation header."""
    analysis_pill = (
        '<span class="yl-pill ok"><span class="yl-dot"></span>Ready to Explore</span>'
        if analysis_ready
        else '<span class="yl-pill warn"><span class="yl-dot"></span>Setup Needed</span>'
    )
    review_pill = (
        '<span class="yl-pill accent"><span class="yl-dot"></span>Review Check Available</span>'
        if review_ready
        else ""
    )
    mode_pill = (
        f'<span class="yl-pill">{html.escape(retrieval_label)}</span>'
        if retrieval_label
        else ""
    )
    privacy_pill = "Private Blob Storage" if storage_ready else "Session Private"
    st.markdown(
        f"""
        <div class="yl-header">
          <div class="yl-brand">
            <div class="yl-mark"><span class="material-symbols-outlined" aria-hidden="true">lens_blur</span></div>
            <div>
              <div class="yl-brand-title">Apka Saal</div>
              <div class="yl-brand-tag">A quiet, private look at your year</div>
            </div>
          </div>
          <div class="yl-pills">
            <span class="yl-pill"><span class="material-symbols-outlined" style="font-size:0.9rem" aria-hidden="true">lock</span>{privacy_pill}</span>
            {analysis_pill}
            {review_pill}
            {mode_pill}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_hero(storage_ready: bool = False) -> None:
    """Render the onboarding hero shown before records are uploaded."""
    persistence_text = (
        "Original uploads and saved reviews are stored in your private Vercel Blob store."
        if storage_ready
        else "Files are available for this browser session only until private storage is configured."
    )
    st.markdown(
        f"""
        <div class="yl-hero">
          <div class="yl-eyebrow">Apka Saal</div>
          <h1>See your year clearly.</h1>
          <p>
            Bring together your journals, calendars, expenses, and notes.
            Apka Saal turns your own records into thoughtful observations,
            monthly patterns, and a grounded plan for what comes next.
            {html.escape(persistence_text)} No sample statistics are shown.
          </p>
          <div class="yl-chip-row">
            <span class="yl-chip">PDF</span>
            <span class="yl-chip">CSV</span>
            <span class="yl-chip">TXT</span>
            <span class="yl-chip">JSON</span>
            <span class="yl-chip">10 MB per file</span>
            <span class="yl-chip">25 MB combined</span>
          </div>
          <div class="yl-steps">
            <div class="yl-step">
              <div class="yl-step-num"><span class="material-symbols-outlined" style="font-size:0.95rem" aria-hidden="true">upload_file</span>01</div>
              <div class="yl-step-title">Gather</div>
              <div class="yl-step-desc">Drop in the files that capture your year, processed in memory for this session.</div>
            </div>
            <div class="yl-step">
              <div class="yl-step-num"><span class="material-symbols-outlined" style="font-size:0.95rem" aria-hidden="true">insights</span>02</div>
              <div class="yl-step-title">Notice</div>
              <div class="yl-step-desc">Explore monthly rhythms, spending summaries, and grounded observations.</div>
            </div>
            <div class="yl-step">
              <div class="yl-step-num"><span class="material-symbols-outlined" style="font-size:0.95rem" aria-hidden="true">explore</span>03</div>
              <div class="yl-step-title">Move forward</div>
              <div class="yl-step-desc">Ask questions in Your Year and shape a realistic Your Year Ahead plan.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sublabel: str = "") -> None:
    """Render a brutalist KPI card."""
    sub_html = f'<div class="yl-kpi-sub">{html.escape(sublabel)}</div>' if sublabel else ""
    st.markdown(
        f"""
        <div class="yl-kpi">
          <div class="yl-kpi-label">{html.escape(label)}</div>
          <div class="yl-kpi-value">{html.escape(value)}</div>
          {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_heading(title: str, subtitle: str = "") -> None:
    """Render a stark section heading with optional subtitle."""
    sub_html = f'<div class="yl-section-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="yl-section-head">
          <div class="yl-section-title">{html.escape(title)}</div>
          {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_observation_item(text: str) -> None:
    """Render a single evidence observation row."""
    st.markdown(
        f"""
        <div class="yl-obs">
          <span class="yl-obs-dot"></span>
          <span>{html.escape(text)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_citation_pill(text: str) -> str:
    """Return HTML for a compact source citation pill."""
    return f'<span class="yl-citation">{html.escape(text)}</span>'


def render_privacy_footer(storage_ready: bool = False) -> None:
    """Render transparent, accurate privacy disclosure."""
    persistence_text = (
        "Uploaded originals and saved YearLens items are stored in a private Vercel Blob store under the administrator account."
        if storage_ready
        else "Uploaded files are processed for this browser session and are not saved to cloud storage."
    )
    st.markdown(
        f"""
        <div class="yl-footer">
          <strong>Privacy &amp; data handling:</strong> {html.escape(persistence_text)} Files are processed in memory (max 10 MB per file, 25 MB combined). Selected evidence excerpts
          may be sent to Gemini and the configured embedding provider to generate reflections and
          answers. Optional review checks send only your proposed plan and never take action on your behalf.
        </div>
        """,
        unsafe_allow_html=True,
    )
