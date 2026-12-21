import asyncio
import html
import time

import streamlit as st

from graph_agent import (
    graph,
    evaluate_agent,
    evaluate_with_llm,
    calculate_llm_quality_score,
    calculate_final_score,
    get_quality_grade,
)

from cost_tracker import CostTracker, set_tracker


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM DARK UI
# ============================================================

st.markdown(
    """
    <style>

    /* ---------- GLOBAL ---------- */

    .stApp {
        background:
            radial-gradient(
                circle at 15% 10%,
                rgba(80, 70, 180, 0.10),
                transparent 28%
            ),
            radial-gradient(
                circle at 85% 20%,
                rgba(0, 180, 170, 0.07),
                transparent 25%
            ),
            #0b0d12;
        color: #f4f4f5;
    }

    /* ---------- SIDEBAR ---------- */

    section[data-testid="stSidebar"] {
        background: #10131a;
        border-right: 1px solid #242833;
    }

    /* ---------- HEADINGS ---------- */

    h1 {
        font-size: 2.7rem !important;
        font-weight: 750 !important;
        letter-spacing: -0.04em;
    }

    h2, h3 {
        font-weight: 650 !important;
    }

    /* ---------- HERO ---------- */

    .hero {
        padding: 28px 30px;
        border: 1px solid #252936;
        border-radius: 18px;
        background:
            linear-gradient(
                135deg,
                rgba(35, 39, 55, 0.95),
                rgba(16, 19, 26, 0.96)
            );
        margin-bottom: 24px;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.22);
    }

    .hero-title {
        font-size: 2.2rem;
        font-weight: 750;
        margin-bottom: 8px;
    }

    .hero-subtitle {
        color: #a7adba;
        font-size: 1rem;
        line-height: 1.6;
    }

    .badge {
        display: inline-block;
        padding: 5px 11px;
        margin-bottom: 14px;
        border-radius: 999px;
        background: rgba(99, 102, 241, 0.13);
        border: 1px solid rgba(99, 102, 241, 0.28);
        color: #b9bbff;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* ---------- CARDS ---------- */

    .metric-card {
        background: #12151d;
        border: 1px solid #272b36;
        border-radius: 14px;
        padding: 17px;
        min-height: 105px;
    }

    .metric-label {
        color: #8f96a5;
        font-size: 0.78rem;
        margin-bottom: 7px;
    }

    .metric-value {
        color: #f5f5f5;
        font-size: 1.45rem;
        font-weight: 700;
    }

    .metric-description {
        color: #727988;
        font-size: 0.72rem;
        margin-top: 4px;
    }

    /* ---------- REPORT ---------- */

    .report-card {
        background: #10131a;
        border: 1px solid #292d38;
        border-radius: 16px;
        padding: 28px;
        line-height: 1.75;
    }

    .section-title {
        margin-top: 12px;
        margin-bottom: 15px;
        font-size: 1.35rem;
        font-weight: 700;
    }

    /* ---------- SOURCE CARD ---------- */

    .source-card {
        background: #11141b;
        border: 1px solid #292d38;
        border-radius: 12px;
        padding: 15px 18px;
        margin-bottom: 10px;
    }

    .source-title {
        font-weight: 650;
        margin-bottom: 5px;
    }

    .source-url {
        color: #8d93a2;
        font-size: 0.78rem;
        word-break: break-all;
    }

    /* ---------- STATUS ---------- */

    .status {
        display: inline-flex;
        align-items: center;
        padding: 6px 12px;
        border-radius: 999px;
        background: rgba(34, 197, 94, 0.10);
        border: 1px solid rgba(34, 197, 94, 0.25);
        color: #86efac;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* ---------- FOOTER ---------- */

    .footer {
        text-align: center;
        color: #666d7b;
        font-size: 0.75rem;
        padding: 35px 0 10px;
    }

    /* ---------- BUTTON ---------- */

    .stButton > button {
        border-radius: 10px;
        font-weight: 650;
        min-height: 44px;
    }

    /* ---------- TEXT AREA ---------- */

    textarea {
        background: #10131a !important;
        border: 1px solid #303542 !important;
        border-radius: 12px !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HELPERS
# ============================================================

def run_agent(query: str):
    """
    Runs the existing LangGraph and evaluation pipeline.
    """

    tracker = CostTracker(model_name="gemini-3.6-flash")
    set_tracker(tracker)

    initial_state = {
        "user_query": query,
        "search_queries": [],
        "research_results": [],
        "analysis": "",
        "claims": [],
        "fact_check": "",
        "retry_count": 0,
        "draft_report": "",
        "evaluation": {},
    }

    start_time = time.perf_counter()

    result = asyncio.run(
        graph.ainvoke(initial_state)
    )

    latency = time.perf_counter() - start_time

    # Deterministic evaluation
    evaluation = evaluate_agent(result)

    evaluation["latency_seconds"] = round(latency, 3)

    # LLM evaluation
    judge_result = evaluate_with_llm(result)

    llm_scores = {
        "relevance": (judge_result.relevance_score / 5) * 100,
        "grounding": (judge_result.grounding_score / 5) * 100,
        "completeness": (judge_result.completeness_score / 5) * 100,
        "citation_correctness": (
            judge_result.citation_correctness_score / 5
        ) * 100,
        "overall_quality": (
            judge_result.overall_score / 5
        ) * 100,
    }

    llm_quality_score = calculate_llm_quality_score(
        llm_scores
    )

    final_score = calculate_final_score(
        evaluation,
        llm_quality_score
    )

    grade = get_quality_grade(final_score)

    cost_report = tracker.report()

    return {
        "result": result,
        "evaluation": evaluation,
        "judge_result": judge_result,
        "llm_scores": llm_scores,
        "llm_quality_score": llm_quality_score,
        "final_score": final_score,
        "grade": grade,
        "cost_report": cost_report,
    }


def get_sources(result):
    """
    Safely extract sources from research results.
    """

    sources = []

    research_results = result.get(
        "research_results",
        []
    )

    for item in research_results:

        if not isinstance(item, dict):
            continue

        possible_sources = item.get("sources", [])

        if isinstance(possible_sources, list):
            sources.extend(possible_sources)

    # Remove duplicates
    unique = []

    seen = set()

    for source in sources:

        if not isinstance(source, dict):
            continue

        url = source.get("url", "")

        if url and url not in seen:
            seen.add(url)
            unique.append(source)

    return unique


def metric_card(label, value, description=""):
    return f"""
    <div class="metric-card">
        <div class="metric-label">{html.escape(str(label))}</div>
        <div class="metric-value">{html.escape(str(value))}</div>
        <div class="metric-description">
            {html.escape(str(description))}
        </div>
    </div>
    """


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🤖 AI Research Agent")

    st.caption(
        "Multi-agent research and fact-checking system"
    )

    st.divider()

    st.markdown("### System")

    st.markdown(
        """
        **Architecture**

        • LangGraph orchestration  
        • Gemini LLM  
        • Tavily web research  
        • Async parallel search  
        • Fact-checking + retries  
        • Automated evaluation  
        • Cost tracking  
        • Observability
        """
    )

    st.divider()

    st.markdown("### Workflow")

    st.markdown(
        """
        `Planner`

        ↓

        `Research`

        ↓

        `Analyst`

        ↓

        `Fact Checker`

        ↓

        `Writer`

        ↓

        `Evaluator`
        """
    )

    st.divider()

    st.caption(
        "Built as an AI Engineering portfolio project."
    )


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
<div class="hero">
<div class="badge">MULTI-AGENT INTELLIGENCE PLATFORM</div>
<div class="hero-title">AI Research Agent</div>
<div class="hero-subtitle">
An autonomous research workflow that plans investigations,
performs parallel web research, analyzes evidence, fact-checks
claims, retries weak findings, and generates a grounded report
with quality and cost metrics.
</div>
</div>
""",
    unsafe_allow_html=True
)
# ============================================================
# QUERY INPUT
# ============================================================

st.markdown("### 🔎 Start a research task")

query = st.text_area(
    "Research query",
    placeholder=(
        "Example: Compare the latest approaches to "
        "AI agent evaluation in 2026..."
    ),
    height=110,
    label_visibility="collapsed",
)

col1, col2, col3 = st.columns([1, 1, 4])

with col1:

    research_clicked = st.button(
        "🚀 Research",
        use_container_width=True,
        type="primary",
    )

with col2:

    clear_clicked = st.button(
        "Clear",
        use_container_width=True,
    )

if clear_clicked:
    st.rerun()


# ============================================================
# EXECUTION
# ============================================================

if research_clicked:

    if not query.strip():

        st.warning(
            "Please enter a research topic first."
        )

    else:

        progress = st.status(
            "Running AI research workflow...",
            expanded=True,
        )

        try:

            progress.write(
                "🧠 Planner: generating focused research queries..."
            )

            start = time.perf_counter()

            data = run_agent(query.strip())

            elapsed = time.perf_counter() - start

            progress.write(
                "🔎 Researchers: gathering evidence..."
            )

            progress.write(
                "📊 Analyst: extracting claims and limitations..."
            )

            progress.write(
                "🛡️ Fact checker: validating claims..."
            )

            progress.write(
                "✍️ Writer: generating final report..."
            )

            progress.write(
                "📈 Evaluator: measuring quality..."
            )

            progress.update(
                label=f"Research completed in {elapsed:.2f}s",
                state="complete",
                expanded=False,
            )

            st.session_state["research_data"] = data


       

        except Exception as e:

            progress.update(
                label="Research failed",
                state="error",
                expanded=False,
            )

            error_text = str(e).upper()

            if (
                "RESOURCE_EXHAUSTED" in error_text
                or "429" in error_text
            ):
                st.error(
                    "Gemini API quota exhausted. "
                    "Please wait for the quota reset, "
                    "check another available model, or "
                    "review your API billing settings."
                )

                with st.expander("Technical details"):
                    st.code(str(e)[:2000])

            elif "503" in error_text or "UNAVAILABLE" in error_text:
                st.warning(
                    "Gemini is temporarily unavailable. "
                    "Please try again later."
                )

            else:
                st.error(
                    "The research workflow failed. "
                    "Check the technical details for more information."
                )

                with st.expander("Technical details"):
                    st.code(str(e)[:2000])


# ============================================================
# RESULTS
# ============================================================

if "research_data" in st.session_state:

    data = st.session_state["research_data"]

    result = data["result"]
    evaluation = data["evaluation"]
    cost = data["cost_report"]
    llm_scores = data["llm_scores"]

    st.divider()

    st.markdown(
        '<span class="status">● Research completed</span>',
        unsafe_allow_html=True,
    )

    st.markdown("### 📊 Research Overview")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.markdown(
            metric_card(
                "Quality",
                f"{data['final_score']:.1f}%",
                data["grade"],
            ),
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            metric_card(
                "Sources",
                evaluation.get("sources", 0),
                "Evidence collected",
            ),
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            metric_card(
                "LLM Calls",
                cost.get("llm_calls", 0),
                "Model invocations",
            ),
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            metric_card(
                "Tokens",
                f"{cost.get('total_tokens', 0):,}",
                "Input + output",
            ),
            unsafe_allow_html=True,
        )

    with col5:
        st.markdown(
            metric_card(
                "Latency",
                f"{evaluation.get('latency_seconds', 0):.2f}s",
                "End-to-end",
            ),
            unsafe_allow_html=True,
        )

    st.write("")

    # ========================================================
    # MAIN TABS
    # ========================================================

    tab_report, tab_sources, tab_eval, tab_trace = st.tabs(
        [
            "📄 Report",
            "📚 Sources",
            "📊 Evaluation",
            "🔧 Agent Details",
        ]
    )

    # ========================================================
    # REPORT
    # ========================================================

    with tab_report:

        st.markdown(
            '<div class="section-title">Research Report</div>',
            unsafe_allow_html=True,
        )

        report = result.get(
            "draft_report",
            "No report generated."
        )

        st.markdown(
            f'<div class="report-card">{report}</div>',
            unsafe_allow_html=True,
        )

    # ========================================================
    # SOURCES
    # ========================================================

    with tab_sources:

        st.markdown(
            '<div class="section-title">Research Sources</div>',
            unsafe_allow_html=True,
        )

        sources = get_sources(result)

        if not sources:

            st.info(
                "No source metadata was returned."
            )

        else:

            st.caption(
                f"{len(sources)} unique sources"
            )

            for index, source in enumerate(
                sources,
                start=1
            ):

                title = source.get(
                    "title",
                    f"Source {index}"
                )

                url = source.get(
                    "url",
                    ""
                )

                st.markdown(
                    f"""
                    <div class="source-card">

                        <div class="source-title">
                            {index}. {html.escape(str(title))}
                        </div>

                        <div class="source-url">
                            {html.escape(str(url))}
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if url:
                    st.link_button(
                        "Open source",
                        url,
                    )

    # ========================================================
    # EVALUATION
    # ========================================================

    with tab_eval:

        st.markdown(
            '<div class="section-title">Quality Evaluation</div>',
            unsafe_allow_html=True,
        )

        st.markdown("#### LLM Judge")

        c1, c2, c3, c4, c5 = st.columns(5)

        with c1:
            st.metric(
                "Relevance",
                f"{llm_scores['relevance']:.0f}%"
            )

        with c2:
            st.metric(
                "Grounding",
                f"{llm_scores['grounding']:.0f}%"
            )

        with c3:
            st.metric(
                "Completeness",
                f"{llm_scores['completeness']:.0f}%"
            )

        with c4:
            st.metric(
                "Citation",
                f"{llm_scores['citation_correctness']:.0f}%"
            )

        with c5:
            st.metric(
                "Overall",
                f"{llm_scores['overall_quality']:.0f}%"
            )

        st.divider()

        st.markdown("#### System Metrics")

        st.json(evaluation)

        judge = data["judge_result"]

        st.markdown("#### Judge Reasoning")

        reasoning = getattr(
            judge,
            "reasoning",
            ""
        )

        st.info(reasoning)

        unsupported = getattr(
            judge,
            "unsupported_claims",
            []
        )

        if unsupported:

            st.markdown(
                "#### ⚠️ Unsupported Claims"
            )

            for claim in unsupported:
                st.warning(claim)

    # ========================================================
    # AGENT DETAILS
    # ========================================================

    with tab_trace:

        st.markdown(
            '<div class="section-title">Agent Execution</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            ### Workflow

            **1. Planner**  
            Converts the user request into focused search queries.

            **2. Async Researcher**  
            Executes multiple Tavily searches concurrently.

            **3. Analyst**  
            Extracts claims, evidence and conflicting information.

            **4. Fact Checker**  
            Validates claims and identifies unsupported information.

            **5. Retry Router**  
            Sends targeted queries back to research when evidence is insufficient.

            **6. Writer**  
            Produces the final grounded report.

            **7. Evaluator**  
            Calculates deterministic and LLM-based quality metrics.
            """
        )

        st.markdown("### Search Queries")

        queries = result.get(
            "search_queries",
            []
        )

        for i, q in enumerate(queries, 1):
            st.code(
                f"{i}. {q}",
                language="text"
            )

        st.markdown("### Cost Breakdown")

        st.json(cost)


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        AI Research Agent • LangGraph • Gemini • Tavily
        <br>
        Multi-agent research, evaluation and observability
    </div>
    """,
    unsafe_allow_html=True,
)