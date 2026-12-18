
import streamlit as st
from datetime import datetime
from src.pipeline.pipeline import run_research_pipeline

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NEXUS | AI Research",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SESSION STATE
# ==========================================

if "research_data" not in st.session_state:
    st.session_state.research_data = None

if "research_history" not in st.session_state:
    st.session_state.research_history = []

if "current_topic" not in st.session_state:
    st.session_state.current_topic = ""

# ==========================================
# FUTURISTIC CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #070a12;
    --panel: #0e1422;
    --border: #202c40;
    --cyan: #00e5ff;
    --purple: #a78bfa;
    --muted: #8291a8;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 5%, #11233d 0%, transparent 35%),
        radial-gradient(ellipse at 90% 80%, #21133c 0%, transparent 30%),
        var(--bg);
    color: #e7edf8;
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1120, #080c16);
    border-right: 1px solid #202c40;
}

[data-testid="stSidebar"] * {
    font-family: 'Inter', sans-serif;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
}

.hero {
    padding: 35px;
    border: 1px solid #263b55;
    border-radius: 20px;
    background:
        linear-gradient(120deg,
        rgba(10, 35, 59, 0.95),
        rgba(23, 19, 49, 0.92));
    box-shadow: 0 0 35px rgba(0, 229, 255, 0.07);
    position: relative;
    overflow: hidden;
    margin-bottom: 28px;
}

.hero:after {
    content: "";
    position: absolute;
    width: 240px;
    height: 240px;
    right: -70px;
    top: -100px;
    border-radius: 50%;
    background: rgba(0, 229, 255, 0.10);
    filter: blur(40px);
}

.hero-tag {
    color: #00e5ff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
}

.hero-title {
    color: #f3f7ff;
    font-size: 43px;
    font-weight: 800;
    margin: 15px 0 8px;
    letter-spacing: -1.5px;
}

.hero-description {
    color: #9baec6;
    font-size: 14px;
    line-height: 1.8;
}

.panel {
    background: rgba(14, 20, 34, 0.85);
    border: 1px solid #25334a;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.15);
}

.panel-title {
    color: #dce9fa;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 12px;
}

.agent-card {
    background: linear-gradient(145deg, #111c2c, #0c1220);
    border: 1px solid #26374e;
    border-radius: 13px;
    padding: 17px 12px;
    text-align: center;
    min-height: 130px;
}

.agent-icon {
    font-size: 26px;
    margin-bottom: 10px;
}

.agent-name {
    font-size: 13px;
    color: #e7edf8;
    font-weight: 700;
}

.agent-description {
    font-size: 10px;
    color: #8497b1;
    margin-top: 5px;
}

.agent-done {
    color: #35e5a0;
    font-size: 10px;
    margin-top: 10px;
    letter-spacing: 1px;
}

.agent-wait {
    color: #8291a8;
    font-size: 10px;
    margin-top: 10px;
    letter-spacing: 1px;
}

.metric {
    background: rgba(13, 23, 39, 0.9);
    border: 1px solid #24354d;
    padding: 17px;
    border-radius: 12px;
}

.metric-label {
    color: #8291a8;
    font-size: 11px;
    letter-spacing: 1px;
}

.metric-value {
    font-size: 22px;
    color: #00e5ff;
    font-weight: 700;
    margin-top: 7px;
}

.stTextArea textarea {
    background: #0a1120 !important;
    color: #e7edf8 !important;
    border: 1px solid #30445f !important;
    border-radius: 12px !important;
}

.stTextArea textarea:focus {
    border-color: #00e5ff !important;
    box-shadow: 0 0 12px rgba(0,229,255,0.15) !important;
}

.stButton > button {
    background: linear-gradient(100deg, #00c8e8, #7561e9);
    color: white;
    border: none;
    border-radius: 10px;
    height: 47px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    box-shadow: 0 0 22px rgba(0,229,255,0.35);
    border: none;
    color: white;
}

.stDownloadButton > button {
    background: #121d30;
    color: #00e5ff;
    border: 1px solid #30445f;
    border-radius: 8px;
}

.stTabs [data-baseweb="tab"] {
    color: #9baec6;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #00e5ff !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: #00e5ff;
}

hr {
    border-color: #26354b;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 5px 25px;">
        <div style="color:#00e5ff;font-size:12px;
                    letter-spacing:3px;font-weight:800;">
            ◈ NEXUS SYSTEM
        </div>
        <div style="font-size:22px;font-weight:800;
                    margin-top:8px;color:#e7edf8;">
            Research Hub
        </div>
        <div style="color:#8291a8;font-size:11px;
                    margin-top:5px;">
            MULTI-AGENT INTELLIGENCE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### ◈ SYSTEM STATUS")

    st.markdown("""
    <div style="background:#101c2b;padding:13px;
                border-radius:10px;border:1px solid #263b50;">
        <span style="color:#35e5a0;">●</span>
        <span style="color:#dce9fa;font-size:13px;">
            System initialized
        </span>
        <div style="color:#8291a8;font-size:10px;
                    margin-top:8px;">
            LANGCHAIN ENGINE · ONLINE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### ◈ RESEARCH HISTORY")

    if st.session_state.research_history:

        for i, item in enumerate(
            reversed(st.session_state.research_history)
        ):

            if st.button(
                f"◈ {item['topic'][:25]}",
                key=f"history_{i}"
            ):
                st.session_state.research_data = item["data"]
                st.session_state.current_topic = item["topic"]
                st.rerun()

    else:
        st.caption("No research sessions available.")

    st.markdown("---")

    if st.button("＋ NEW RESEARCH", use_container_width=True):
        st.session_state.research_data = None
        st.session_state.current_topic = ""
        st.rerun()

    st.markdown("""
    <div style="position:relative;padding-top:30px;
                color:#65758d;font-size:10px;">
        NEXUS AI RESEARCH SYSTEM<br>
        VERSION 1.0.0
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">◈ AUTONOMOUS INTELLIGENCE PLATFORM</div>
    <div class="hero-title">Think Beyond Information.</div>
    <div class="hero-description">
        Deploy an intelligent multi-agent research team.
        Discover information, extract knowledge, synthesize
        insights and evaluate results — all in one workspace.
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# RESEARCH INPUT
# ==========================================

st.markdown("### ◈ INITIATE RESEARCH")

st.markdown("""
<p style="color:#8291a8;font-size:13px;">
    Define your research objective. Your AI agents will handle the rest.
</p>
""", unsafe_allow_html=True)

with st.form("research_form"):

    topic = st.text_area(
        "Research Objective",
        value=st.session_state.current_topic,
        placeholder="e.g. Explore the latest advancements in Agentic AI, multi-agent orchestration and autonomous AI systems...",
        height=110,
        label_visibility="collapsed"
    )

    submitted = st.form_submit_button(
        "◈  EXECUTE RESEARCH SEQUENCE",
        use_container_width=True
    )


# ==========================================
# AGENT PIPELINE VISUALIZATION
# ==========================================

st.markdown("### ◈ AGENT ORCHESTRATION")

agents = [
    ("🔎", "SEARCH AGENT", "Discover web resources"),
    ("📖", "READER AGENT", "Extract webpage content"),
    ("✦", "WRITER ENGINE", "Generate research report"),
    ("⬡", "CRITIC ENGINE", "Evaluate report quality")
]

cols = st.columns(4)

for col, (icon, name, description) in zip(cols, agents):

    with col:

        st.markdown(f"""
        <div class="agent-card">
            <div class="agent-icon">{icon}</div>
            <div class="agent-name">{name}</div>
            <div class="agent-description">{description}</div>
            <div class="agent-wait">○ STANDBY</div>
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# EXECUTE PIPELINE
# ==========================================

if submitted:

    if not topic.strip():

        st.warning("Please enter a research objective.")

    else:

        st.session_state.research_data = None
        st.session_state.current_topic = topic.strip()

        try:

            with st.status(
                "◈ Research sequence running...",
                expanded=True
            ) as status:

                st.write("🔎 Search Agent: Discovering relevant resources")

                research_data = run_research_pipeline(topic.strip())

                st.write("📖 Reader Agent: Content extraction completed")
                st.write("✦ Writer Engine: Report generation completed")
                st.write("⬡ Critic Engine: Evaluation completed")

                status.update(
                    label="Research sequence completed",
                    state="complete",
                    expanded=False
                )

            st.session_state.research_data = research_data

            st.session_state.research_history.append({
                "topic": topic.strip(),
                "data": research_data,
                "time": datetime.now().strftime("%H:%M")
            })

            st.success("Research successfully completed.")

        except Exception as e:

            st.error(f"Research execution failed: {e}")


# ==========================================
# RESULTS WORKSPACE
# ==========================================

data = st.session_state.research_data

if data:

    st.markdown("---")

    st.markdown("## ◈ INTELLIGENCE WORKSPACE")

    st.markdown(
        f"<p style='color:#00e5ff;font-size:13px;'>"
        f"ACTIVE RESEARCH: {st.session_state.current_topic}"
        f"</p>",
        unsafe_allow_html=True
    )

    # METRICS

    metric_cols = st.columns(4)

    metrics = [
        ("01", "SEARCH", "Completed"),
        ("02", "EXTRACTION", "Completed"),
        ("03", "GENERATION", "Completed"),
        ("04", "EVALUATION", "Completed")
    ]

    for col, (number, label, value) in zip(metric_cols, metrics):

        with col:
            st.markdown(f"""
            <div class="metric">
                <div class="metric-label">{number} / {label}</div>
                <div class="metric-value">✓</div>
                <div style="color:#35e5a0;font-size:11px;">
                    {value}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # RESULT TABS

    tab1, tab2, tab3, tab4 = st.tabs([
        "⌕ SEARCH INTELLIGENCE",
        "◉ EXTRACTED KNOWLEDGE",
        "▤ RESEARCH REPORT",
        "⬡ CRITIC ANALYSIS"
    ])

    with tab1:

        st.markdown("### Search Intelligence")

        result = data.get("search_results", "")

        st.markdown(result if result else "No search results available.")

        st.download_button(
            "↓ EXPORT SEARCH RESULTS",
            str(result),
            file_name="search_results.txt",
            mime="text/plain"
        )

    with tab2:

        st.markdown("### Extracted Knowledge")

        result = data.get("scraped_content", "")

        st.markdown(result if result else "No extracted content available.")

        st.download_button(
            "↓ EXPORT EXTRACTED CONTENT",
            str(result),
            file_name="extracted_content.txt",
            mime="text/plain"
        )

    with tab3:

        st.markdown("### Generated Research Report")

        report = data.get("report", "")

        st.markdown(report if report else "No report available.")

        st.download_button(
            "↓ EXPORT RESEARCH REPORT",
            str(report),
            file_name="research_report.md",
            mime="text/markdown"
        )

    with tab4:

        st.markdown("### Critic Analysis")

        feedback = data.get("feedback", "")

        st.markdown(feedback if feedback else "No critic feedback available.")

        st.download_button(
            "↓ EXPORT CRITIC REVIEW",
            str(feedback),
            file_name="critic_feedback.txt",
            mime="text/plain"
        )

else:

    st.markdown("---")

    st.markdown("""
    <div style="text-align:center;padding:35px;
                border:1px dashed #30445f;border-radius:15px;
                background:rgba(12,20,35,0.5);">
        <div style="font-size:35px;">◈</div>
        <div style="font-size:17px;font-weight:700;
                    color:#dce9fa;margin-top:12px;">
            Awaiting Research Objective
        </div>
        <div style="font-size:12px;color:#8291a8;
                    margin-top:8px;">
            Your intelligence workspace will appear here
            after research execution.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#60718a;
            font-size:10px;letter-spacing:2px;padding:10px;">
    ◈ NEXUS AI &nbsp; | &nbsp; MULTI-AGENT RESEARCH SYSTEM
    &nbsp; | &nbsp; POWERED BY LANGCHAIN
</div>
""", unsafe_allow_html=True)
