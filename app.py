
import streamlit as st
import pandas as pd
from analyzer import analyze_logs

# ---------- PAGE CONFIGURATION ----------
st.set_page_config(
    page_title="IncidentIQ | Log Analyzer",
    page_icon="⚡",
    layout="wide"
)

# ---------- CUSTOM DESIGN ----------
st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #e2e8f0;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

[data-testid="stSidebar"] {
    background-color: #111c30;
    border-right: 1px solid #26364f;
}

.hero {
    background: linear-gradient(120deg, #172b4d, #10213b);
    padding: 30px;
    border: 1px solid #29466d;
    border-radius: 16px;
    margin-bottom: 25px;
}

.hero h1 {
    color: #ffffff;
    font-size: 32px;
    margin-bottom: 8px;
}

.hero p {
    color: #a9bad2;
    font-size: 15px;
}

.section-title {
    color: #f1f5f9;
    font-size: 21px;
    font-weight: 650;
    margin-top: 25px;
    margin-bottom: 15px;
}

.metric-card {
    background: #142238;
    border: 1px solid #293c59;
    border-radius: 13px;
    padding: 20px;
}

.metric-label {
    color: #9fb1ca;
    font-size: 13px;
}

.metric-value {
    color: #ffffff;
    font-size: 30px;
    font-weight: 700;
    margin-top: 7px;
}

.result-card {
    background: #142238;
    border: 1px solid #293c59;
    border-radius: 13px;
    padding: 22px;
    margin-bottom: 15px;
}

.result-card h3 {
    color: #eaf2ff;
    font-size: 18px;
}

.result-card p {
    color: #c0cde0;
}

.small-note {
    color: #8295b1;
    font-size: 12px;
}

.stButton > button {
    background: #2878e5;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 10px 20px;
}

.stButton > button:hover {
    background: #1763c9;
    color: white;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# ---------- SIDEBAR ----------
with st.sidebar:

    st.markdown("## ⚡ IncidentIQ")
    st.caption("ON-CALL ENGINEERING TOOL")

    st.divider()

    st.markdown("### Log Input")

    st.write(
        "Upload a server log file or paste logs "
        "into the workspace."
    )

    uploaded_file = st.file_uploader(
        "Upload log file",
        type=["log", "txt", "csv"]
    )

    st.divider()

    st.markdown("### Supported Analysis")

    st.write("✓ Error detection")
    st.write("✓ Repeated error grouping")
    st.write("✓ Incident timeline")
    st.write("✓ Possible root cause")
    st.write("✓ Debugging suggestions")
    st.write("✓ Incident severity")

    st.divider()

    st.caption("IncidentIQ v1.0 | Rule-based analysis")


# ---------- MAIN HEADER ----------
st.markdown("""
<div class="hero">
    <h1>⚡ Incident Log Analyzer</h1>
    <p>
        Understand incidents faster. Detect errors,
        analyze patterns and identify possible root
        causes from your server logs.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------- INCIDENT WORKSPACE ----------
st.markdown(
    '<div class="section-title">Incident Workspace</div>',
    unsafe_allow_html=True
)


# ---------- LOG INPUT ----------
uploaded_text = ""

if uploaded_file:
    uploaded_text = uploaded_file.getvalue().decode(
        "utf-8",
        errors="replace"
    )

log_text = st.text_area(
    "Paste or review your server logs",
    value=uploaded_text,
    height=190,
    placeholder="Paste your server logs here..."
)

analyze_clicked = st.button(
    "⚡ Analyze Incident",
    type="primary",
    use_container_width=True
)


# ---------- ANALYSIS ----------
if analyze_clicked:

    if not log_text.strip():

        st.warning("Please upload or paste some logs first.")

    else:

        result = analyze_logs(log_text)

        # ---------- SEVERITY DETECTION ----------
        if (
            "CRITICAL" in log_text.upper()
            or "FATAL" in log_text.upper()
        ):
            severity = "CRITICAL"
            severity_color = "#ef4444"

        elif result["error_count"] > 0:
            severity = "WARNING"
            severity_color = "#f59e0b"

        else:
            severity = "HEALTHY"
            severity_color = "#22c55e"

        st.success("Analysis completed successfully.")

        # ---------- SEVERITY INDICATOR ----------
        st.markdown(f"""
        <div style="
            background:#142238;
            border:1px solid {severity_color};
            border-radius:12px;
            padding:15px 20px;
            margin-bottom:20px;
        ">
            <span style="color:#9fb1ca;">
                INCIDENT SEVERITY
            </span>
            <h2 style="
                color:{severity_color};
                margin:5px 0;
            ">
                {severity}
            </h2>
        </div>
        """, unsafe_allow_html=True)


        # ---------- METRICS ----------
        st.markdown(
            '<div class="section-title">Incident Overview</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">TOTAL LOG LINES</div>
                <div class="metric-value">
                    {result["total"]}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">ERROR COUNT</div>
                <div class="metric-value">
                    {result["error_count"]}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">UNIQUE ERROR TYPES</div>
                <div class="metric-value">
                    {len(result["timeline"])}
                </div>
            </div>
            """, unsafe_allow_html=True)


        # ---------- INCIDENT TIMELINE ----------
        st.markdown(
            '<div class="section-title">📊 Incident Timeline</div>',
            unsafe_allow_html=True
        )

        if result["timeline"]:

            df = pd.DataFrame(result["timeline"])

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No errors were detected in these logs.")


        # ---------- ROOT CAUSE ----------
        st.markdown(
            '<div class="section-title">🔎 Root Cause Analysis</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"""
        <div class="result-card">
            <h3>Possible Root Cause</h3>
            <p>{result["root_cause"]}</p>
        </div>
        """, unsafe_allow_html=True)


        # ---------- RECOMMENDATIONS ----------
        st.markdown(
            '<div class="section-title">🛠️ Recommended Actions</div>',
            unsafe_allow_html=True
        )

        for i, suggestion in enumerate(
            result["suggestions"],
            start=1
        ):

            st.markdown(f"""
            <div class="result-card">
                <p><b>{i}.</b> {suggestion}</p>
            </div>
            """, unsafe_allow_html=True)


        # ---------- DISCLAIMER ----------
        st.caption(
            "Disclaimer: Severity and root causes are "
            "rule-based assessments, not confirmed diagnoses."
        )


# ---------- EMPTY DASHBOARD ----------
else:

    st.info(
        "Your analysis dashboard will appear here "
        "after you analyze logs."
    )


# ---------- FOOTER ----------
st.divider()

st.markdown(
    '<p class="small-note" style="text-align:center;">'
    'IncidentIQ • Built for faster incident investigation '
    '• Version 1.0'
    '</p>',
    unsafe_allow_html=True
)
