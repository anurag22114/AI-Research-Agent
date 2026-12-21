import os
import time
import re
import asyncio


from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_tavily import TavilySearch
from typing import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from observability import observe
from cost_tracker import(CostTracker, set_tracker, tracked_invoke,tracked_ainvoke,get_tracker, extract_usage)

load_dotenv()


# ==========================================
# LLM
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",


)

# ==========================================
# State
# ==========================================
class AgentState(TypedDict):
    user_query: str
    search_queries: list[str]
    research_results: list[dict]
    analysis: str
    claims:list[dict]
    fact_check: str
    retry_count: int
    draft_report: str
    evaluation: dict


# ==========================================
# Structured Output Schemas
# ==========================================

class SearchPlan(BaseModel):
    queries: list[str] = Field(
        description="Focused web search queries needed to research the topic."
    )


class Claim(BaseModel):
    claim: str = Field(
        description="An important factual claim from the research."
    )

    evidence: str = Field(
        description="Evidence supporting the claim."
    )

    source_title: str = Field(
        description="Title of the source supporting the claim."
    )

    source_url: str = Field(
        description="URL of the source supporting the claim."
    )

    confidence: str = Field(
        description="Confidence level: HIGH, MEDIUM, or LOW."
    )


class AnalysisResult(BaseModel):
    claims: list[Claim] = Field(
        description="Important factual claims identified from the research."
    )

    unsupported_claims: list[str] = Field(
        description="Claims that lack sufficient evidence."
    )

    conflicting_information: list[str] = Field(
        description="Areas where sources disagree."
    )

    limitations: list[str] = Field(
        description="Important limitations in the available evidence."
    )

    conclusion: str = Field(
        description="Overall assessment of research reliability."
    )


class FactCheckResult(BaseModel):
    status: str = Field(
        description="PASS if evidence is sufficient, otherwise FAIL."
    )

    claim_reviews: list[str] = Field(
        description="Review of important claims and whether they are supported."
    )

    unsupported_claims: list[str] = Field(
        description="Claims requiring additional research."
    )

    retry_queries: list[str] = Field(
        description="Targeted search queries to investigate unsupported claims."
    )

    explanation: str = Field(
        description="Explanation of why the research passed or failed."
    )


class JudgeResult(BaseModel):
    relevance_score: int = Field(
        description="How relevant the final report is to the user query, from 1 to 5."
    )

    grounding_score: int = Field(
        description="How well the report is supported by the retrieved evidence, from 1 to 5."
    )

    completeness_score: int = Field(
        description="How completely the report addresses the research question, from 1 to 5."
    )

    citation_correctness_score: int = Field(
        description="How correctly citations support the claims, from 1 to 5."
    )

    overall_score: int = Field(
        description="Overall report quality from 1 to 5."
    )

    unsupported_claims: list[str]

    reasoning: str
# ==========================================
# Structured LLMs
# ==========================================

planner_llm = llm.with_structured_output(SearchPlan)

analyst_llm = llm.with_structured_output(AnalysisResult)

fact_checker_llm = llm.with_structured_output(FactCheckResult)

judge_llm = llm.with_structured_output(JudgeResult)

# ==========================================
# Tools
# ==========================================

search_tool = TavilySearch(
    max_results=5
)

def normalize_search_results(raw_results):

    normalized = []

    if not isinstance(raw_results, dict):
        return normalized

    results = raw_results.get("results", [])

    for item in results:

        normalized.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", ""),
            "score": item.get("score", 0)
        })

    return normalized    

def extract_text(response):
    content = response.content

    # Normal string response
    if isinstance(content, str):
        return content

    # Gemini/LangChain structured content blocks
    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))
            elif isinstance(block, str):
                text_parts.append(block)

        return "\n".join(text_parts)

    return str(content)

def deduplicate_sources(results):

    seen_urls = set()
    unique_results = []

    for result in results:

        url = result.get("url")

        if not url:
            continue

        if url not in seen_urls:

            seen_urls.add(url)
            unique_results.append(result)

    return unique_results


  # ==========================================
    # STEP 1: Plan research strategy
    # ==========================================
@observe

def planner_node(state: AgentState):

    print("\n[Planner Agent] Running...")

    query = state["user_query"]

    prompt = f"""
You are an expert research planner.

The user wants research on:

{query}

Generate exactly 3 focused web search queries.

Cover different dimensions:

1. Market statistics and current trends
2. Technical architecture and developments
3. Enterprise adoption, use cases, risks, and governance

Queries must be specific enough for a web search engine.

Do not answer the research question.
Only generate the search queries.
"""

    result = tracked_invoke(
    planner_llm,
    prompt,
    node_name="planner"
)

    queries = result.queries[:3]

    print("\n[Planner Agent] Queries:")

    for q in queries:
        print("-", q)

    return {
        "search_queries": queries,
        "retry_count": state.get("retry_count", 0)
    }
    # ==========================================
    # STEP 2: Generate search queries
    # ==========================================
@observe


async def research_node(state: AgentState):

    print("\n[Research Agent] Running...")

    query = state["user_query"]

    retry_count = state.get("retry_count", 0)

    if retry_count > 0:
        print(f"\n[Research Agent] Targeted retry #{retry_count}")

    search_queries = state["search_queries"]

    print("\nSearch queries:")

    for q in search_queries:
        print("-", q)

    # ==========================================
    # STEP 3: Async Web Search
    # ==========================================

    async def run_search(search_query):

        print(f"\n[Search Tool] Searching: {search_query}")

        try:

            result = await search_tool.ainvoke({
                "query": search_query
            })
            tracker = get_tracker()
            if tracker:
                tracker.add_tool_call()

            print(
                f"[Search Tool] Search completed: "
                f"{search_query}"
            )

            normalized = normalize_search_results(result)

            return normalized

        except Exception as e:

            print(
                f"[Search Tool] ERROR "
                f"for '{search_query}': {e}"
            )

            return []

    # Create async tasks
    search_tasks = [
        run_search(search_query)
        for search_query in search_queries[:3]
    ]

    # Execute searches concurrently
    results = await asyncio.gather(*search_tasks)

    # ==========================================
    # STEP 4: Combine search results
    # ==========================================

    search_results = []

    for result in results:
        search_results.extend(result)

    print(
        f"\n[Research Agent] "
        f"Raw sources collected: {len(search_results)}"
    )

    # ==========================================
    # STEP 5: Deduplicate sources
    # ==========================================

    search_results = deduplicate_sources(
        search_results
    )

    # ==========================================
    # STEP 6: Limit context
    # ==========================================

    search_results = search_results[:10]

    print(
        f"\n[Research Agent] "
        f"Final sources: {len(search_results)}"
    )

    # ==========================================
    # STEP 7: Prepare evidence
    # ==========================================

    evidence = "\n\n".join(
        f"""
SOURCE {i + 1}

Title: {r['title']}
URL: {r['url']}
Content: {r['content']}
Relevance Score: {r['score']}
"""
        for i, r in enumerate(search_results)
    )

    # ==========================================
    # STEP 8: Gemini synthesis
    # ==========================================

    synthesis_prompt = f"""
You are an evidence-based research agent.

Research question:

{query}

Web sources:

{evidence}

Produce a research synthesis based ONLY on these sources.

Rules:

1. Do not invent statistics.
2. Do not invent URLs.
3. Do not introduce external knowledge.
4. Every factual statement must be supported by a source.
5. Clearly distinguish forecasts from current facts.
6. If evidence is weak, explicitly state that.
7. Preserve source titles and URLs.
8. If sources disagree, mention the disagreement.

Create a concise evidence-based synthesis.
"""

    # If llm supports async
    synthesis_response = await tracked_ainvoke(
        llm,
        synthesis_prompt,
        node_name="research_synthesis"
    )

    synthesis_text = extract_text(
        synthesis_response
    )

    # ==========================================
    # STEP 9: Return state
    # ==========================================

    return {
        "research_results": [
            {
                "research": synthesis_text,
                "sources": search_results
            }
        ]
    }
# -------------------------
# Analyst Node
# -------------------------
@observe
def analyst_node(state: AgentState):

    print("\n[Analyst Agent] Running...")

    query = state["user_query"]
    research_results = state["research_results"]

    research_text = ""

    for item in research_results:

        research_text += f"""

RESEARCH SYNTHESIS:

{item.get("research", "")}

SOURCES:

"""

        for source in item.get("sources", []):

            research_text += f"""
Title: {source.get("title", "")}
URL: {source.get("url", "")}
Content: {source.get("content", "")}
Score: {source.get("score", 0)}

-------------------------
"""

    prompt = f"""
You are a senior research analyst.

Research question:

{query}

Research:

{research_text}

Analyze the research critically.

Extract only important factual claims.

For every claim:

- determine the supporting evidence
- identify the source
- preserve the exact source URL
- assign HIGH, MEDIUM, or LOW confidence

Also identify:

- unsupported claims
- conflicting information
- limitations

Do not invent evidence.

A claim should only be HIGH confidence when the provided
sources clearly support it.
"""

    result = tracked_invoke(
        analyst_llm,
        prompt,
        node_name="analyst"
    )

    claims = [
        claim.model_dump()
        for claim in result.claims
    ]

    print(
        f"[Analyst Agent] Extracted {len(result.claims)} claims"
    )

    return {
        
            "analysis": result.conclusion,
           
            "claims": claims
            
        }
    

# -------------------------
# Fact Checker Node 
# -------------------------
def fact_checker_node(state: AgentState):

    print("\n[Fact Checker Agent] Running...")

    query = state["user_query"]

    analysis = state["analysis"]

    research_results = state["research_results"]

    sources = ""

    for item in research_results:

        for source in item.get("sources", []):

            sources += f"""
Title: {source.get("title", "")}
URL: {source.get("url", "")}
Content: {source.get("content", "")}

-----------------------------
"""

    prompt = f"""
You are a strict enterprise research fact checker.

Research question:

{query}

ANALYST OUTPUT:

{analysis}

AVAILABLE SOURCES:

{sources}

Evaluate every important claim.

A claim is SUPPORTED only when the available sources
provide sufficient evidence.

Classify the overall research:

PASS:
Evidence is sufficient for a reliable report.

FAIL:
One or more important claims lack sufficient evidence.

If FAIL:

1. Identify unsupported claims.
2. Explain what evidence is missing.
3. Generate targeted search queries to find that evidence.

The retry queries must directly address the missing evidence.

Do not generate generic queries.

For example:

Bad:
"AI agents 2026"

Good:
"enterprise AI coding agent adoption percentage 2026 survey"


If everything is adequately supported, return PASS
and an empty retry_queries list.
"""

    result = tracked_invoke(
        fact_checker_llm,
        prompt,
        node_name="fact_checker"
    )

    print("\n[Fact Checker]")
    print("Status:", result.status)

    if result.unsupported_claims:

        print("\nUnsupported claims:")

        for claim in result.unsupported_claims:
            print("-", claim)

    if result.retry_queries:

        print("\nTargeted retry queries:")

        for query in result.retry_queries:
            print("-", query)

    return {
        "fact_check": result.model_dump_json(indent=2)
    }
# ==========================================
# Fact Check Router
# ==========================================

def fact_check_router(state: AgentState):

    fact_check_data = FactCheckResult.model_validate_json(
        state["fact_check"]
    )

    retry_count = state.get("retry_count", 0)

    print(
        f"\n[Router] Fact check status: "
        f"{fact_check_data.status}"
    )

    # ------------------------------------------
    # PASS
    # ------------------------------------------

    if fact_check_data.status.upper() == "PASS":

        print("[Router] Evidence sufficient -> Writer")

        return "writer"

    # ------------------------------------------
    # Maximum retries
    # ------------------------------------------

    if retry_count >= 2:

        print(
            "[Router] Maximum retries reached -> Writer"
        )

        return "writer"

    # ------------------------------------------
    # No targeted queries
    # ------------------------------------------

    if not fact_check_data.retry_queries:

        print(
            "[Router] No targeted queries -> Writer"
        )

        return "writer"

    # ------------------------------------------
    # Intelligent retry
    # ------------------------------------------

    print(
        "[Router] Evidence insufficient "
        "-> Targeted Research"
    )

    state["search_queries"] = (
        fact_check_data.retry_queries[:3]
    )

    state["retry_count"] = retry_count + 1

    print("\n[Router] New research queries:")

    for query in state["search_queries"]:
        print("-", query)

    return "research"
# -------------------------
# Writer Node
# -------------------------

@observe

async def writer_node(state: AgentState):

    print("\n[Writer Agent] Running...")

    query = state["user_query"]
    research = state["research_results"]
    analysis = state["analysis"]
    fact_check = state["fact_check"]

    prompt = f"""
You are a senior technical research report writer.

Research question:

{query}

RESEARCH:

{research}

STRUCTURED ANALYSIS:

{analysis}

FACT CHECK:

{fact_check}

Write the final report.

Rules:

1. Use only evidence-supported claims.
2. Never invent statistics.
3. Never invent sources.
4. Do not include unsupported claims.
5. Distinguish forecasts from confirmed facts.
6. Preserve important limitations.
7. Include citations for major claims.
8. Use the source URLs provided by the research.
9. Do not cite sources that do not support the claim.

Structure:

# Title

## Executive Summary

## Key Findings

## Analysis

## Implications

## Limitations

## Sources

Use numbered citations:

[1]
[2]
[3]

Then provide the corresponding source title and URL.
"""

    response = await tracked_ainvoke(
        llm,
        prompt,
        node_name="writer"
    )

    return {
        "draft_report": extract_text(response)
    }

def evaluate_agent(state: AgentState):

    print("\n========== EVALUATION ==========")

    research_results = state.get("research_results", [])
    analysis = state.get("analysis", "")
    fact_check = state.get("fact_check", "")
    report = state.get("draft_report", "")
    retry_count = state.get("retry_count", 0)

    # ==========================================
    # 1. SOURCE METRICS
    # ==========================================

    all_sources = []

    for item in research_results:

        for source in item.get("sources", []):

            all_sources.append(source)

    total_sources = len(all_sources)

    unique_urls = set(
        source.get("url")
        for source in all_sources
        if source.get("url")
    )

    unique_sources = len(unique_urls)

    # ==========================================
    # 2. ANALYST CLAIM METRICS
    # ==========================================

    try:

        analysis_data = AnalysisResult.model_validate_json(
            analysis
        )

        total_claims = len(analysis_data.claims)

        unsupported_claims = len(
            analysis_data.unsupported_claims
        )

    except Exception:

        total_claims = 0
        unsupported_claims = 0

    # ==========================================
    # 3. FACT CHECK METRICS
    # ==========================================

    try:

        fact_check_data = FactCheckResult.model_validate_json(
            fact_check
        )

        fact_check_status = fact_check_data.status

        retry_queries_generated = len(
            fact_check_data.retry_queries
        )

    except Exception:

        fact_check_status = "UNKNOWN"
        retry_queries_generated = 0

    # ==========================================
    # 4. CITATION COVERAGE
    # ==========================================

    citation_count = 0

    if report:

        citation_patterns = [
            r"\[\d+\]",
            r"https?://"
        ]

        for pattern in citation_patterns:

            citation_count += len(
                re.findall(pattern, report)
            )

    if total_claims > 0:

        citation_coverage = min(
            citation_count / total_claims,
            1.0
        )

    else:

        citation_coverage = 0.0

    # ==========================================
    # 5. SOURCE UTILIZATION
    # ==========================================

    source_utilization = 0.0

    if total_sources > 0:

        source_utilization = (
            unique_sources / total_sources
        )

    # ==========================================
    # 6. UNSUPPORTED CLAIM RATE
    # ==========================================

    if total_claims > 0:

        unsupported_claim_rate = (
            unsupported_claims / total_claims
        )

    else:

        unsupported_claim_rate = 0.0

    # ==========================================
    # 7. FINAL EVALUATION
    # ==========================================

    evaluation = {

        "sources": {
            "total": total_sources,
            "unique": unique_sources,
            "utilization": round(
                source_utilization,
                3
            )
        },

        "claims": {
            "total": total_claims,
            "unsupported": unsupported_claims,
            "unsupported_rate": round(
                unsupported_claim_rate,
                3
            )
        },

        "citations": {
            "count": citation_count,
            "coverage": round(
                citation_coverage,
                3
            )
        },

        "fact_check": {
            "status": fact_check_status,
            "retry_queries_generated":
                retry_queries_generated
        },

        "agent": {
            "retry_count": retry_count
        }
    }

    print("\nSources:")
    print("Total:", total_sources)
    print("Unique:", unique_sources)

    print("\nClaims:")
    print("Total:", total_claims)
    print("Unsupported:", unsupported_claims)

    print("\nCitations:")
    print("Count:", citation_count)
    print(
        "Coverage:",
        round(citation_coverage * 100, 2),
        "%"
    )

    print("\nFact Check:")
    print("Status:", fact_check_status)

    print("\nRetries:", retry_count)

    return evaluation

def evaluate_with_llm(state: AgentState):

    print("\n========== LLM JUDGE ==========")

    query = state["user_query"]

    report = state.get(
        "draft_report",
        ""
    )

    research_results = state.get(
        "research_results",
        []
    )

    analysis = state.get(
        "analysis",
        ""
    )

    evidence_parts = []

    for item in research_results:

        sources = item.get(
            "sources",
            []
        )

        for source in sources:

            evidence_parts.append(
                f"""
SOURCE TITLE:
{source.get("title", "")}

SOURCE URL:
{source.get("url", "")}

SOURCE CONTENT:
{source.get("content", "")}
"""
            )

    evidence = "\n\n".join(
        evidence_parts
    )

    prompt = f"""
You are an expert evaluator of enterprise AI research agents.

Evaluate the final research report against the original
research question and the evidence retrieved by the agent.

USER QUESTION:
{query}

FINAL REPORT:
{report}

ANALYST OUTPUT:
{analysis}

RETRIEVED EVIDENCE:
{evidence}

Evaluate the report using these criteria.

1. Relevance
Does the report directly answer the user's question?

2. Grounding
Are factual claims supported by the retrieved evidence?

3. Completeness
Does the report cover the important aspects of the question?

4. Citation correctness
Do the cited sources actually support the claims they are
associated with?

5. Overall quality
Would this report be useful to an enterprise analyst?

Use scores from 1 to 5.

Important:

Do not reward confident writing if evidence is missing.

Identify unsupported claims explicitly.

Do not assume a source supports a claim merely because
the source is topically related.

Return only the structured evaluation.
"""

    result = tracked_invoke(
        judge_llm,
        prompt,
        node_name="llm_judge"
    )

    print("\nRelevance:",
        result.relevance_score)

    print("Grounding:",
        result.grounding_score)

    print("Completeness:",
        result.completeness_score)

    print("Citation correctness:",
        result.citation_correctness_score)

    print("Overall Quality:",
        result.overall_score)

    if result.unsupported_claims:

        print("\nUnsupported claims:")

        for claim in result.unsupported_claims:

            print("-", claim)

    return result



def calculate_llm_quality_score(scores):

    print("\n[DEBUG] LLM score keys:")
    print(scores)

    required_keys = [
        "relevance",
        "grounding",
        "completeness",
        "citation_correctness",
        "overall_quality"
    ]

    for key in required_keys:
        if key not in scores:
            raise ValueError(
                f"Missing evaluation score: '{key}'. "
                f"Available keys: {list(scores.keys())}"
            )

    score = (
        scores["grounding"] * 0.30
        + scores["citation_correctness"] * 0.25
        + scores["relevance"] * 0.20
        + scores["completeness"] * 0.15
        + scores["overall_quality"] * 0.10
    )

    return round(score, 2)

def calculate_final_score(
    evaluation,
    llm_quality_score
):

    citation_coverage = (
        evaluation["citations"]["coverage"]
    )

    unsupported_rate = (
        evaluation["claims"]["unsupported_rate"]
    )

    grounding = (
        1 - unsupported_rate
    )

    deterministic_score = (
        citation_coverage * 0.5
        +
        grounding * 0.5
    ) * 100

    final_score = (
        deterministic_score * 0.40
        +
        llm_quality_score * 0.60
    )

    return round(
        final_score,
        2
    )
def get_quality_grade(score):

    if score >= 90:
        return "Excellent"

    elif score >= 80:
        return "Good"

    elif score >= 70:
        return "Acceptable"

    elif score >= 60:
        return "Needs Improvement"

    else:
        return "Poor"
# -------------------------
# Build Graph
# -------------------------

builder = StateGraph(AgentState)
builder.add_node("planner", planner_node)
builder.add_node("research", research_node)
builder.add_node("analyst", analyst_node)
builder.add_node("fact_check", fact_checker_node)
builder.add_node("writer", writer_node)

builder.add_edge(START, "planner")
builder.add_edge("planner", "research")
builder.add_edge("research", "analyst")
builder.add_edge("analyst", "fact_check")

builder.add_conditional_edges(
    "fact_check",
    fact_check_router,
    {
        "research": "research",
        "writer": "writer"
    }
)
builder.add_edge("writer", END)

graph = builder.compile()




# -------------------------
# Run Graph
# -------------------------

async def main():
     # ==========================================
    # COST TRACKER
    # ==========================================
    tracker = CostTracker(
        model_name="gemini-3.6-flash"
   )
    set_tracker(tracker)

     # ==========================================
    # INITIAL STATE
    # ==========================================
    initial_state = {
        "user_query": "Research AI agents in 2026",
        "search_queries": [],
        "research_results": [],
        "analysis": "",
        "claims": [],
        "fact_check": "",
        "retry_count": 0,
        "draft_report": "",
        "evaluation": {}
    }

    start_time = time.perf_counter()

    # IMPORTANT:
    # Pass initial_state directly.
    # Do NOT wrap it inside {"state": ...}
    result = await graph.ainvoke(initial_state)

    end_time = time.perf_counter()

    latency = end_time - start_time

    evaluation =  evaluate_agent(result)

    evaluation["latency_seconds"] = round(
        latency,
        3
    )

    judge_result = evaluate_with_llm(result)

    llm_scores = {

        "relevance":
            (
                judge_result.relevance_score
                / 5
            ) * 100,

        "grounding":
            (
                judge_result.grounding_score
                / 5
            ) * 100,

        "completeness":
            (
                judge_result.completeness_score
                / 5
            ) * 100,

        "citation_correctness":
            (
                judge_result.citation_correctness_score
                / 5
            ) * 100,

        "overall_quality":
            (
                judge_result.overall_score
                / 5
            ) * 100
    }

    llm_quality_score = calculate_llm_quality_score(
        llm_scores
    )

    final_score = calculate_final_score(
        evaluation,
        llm_quality_score
    )

    grade = get_quality_grade(
        final_score
    )

    print(
        f"\nQuality Grade: {grade}"
    )

    print("\n========== FINAL REPORT ==========")

    print(
        result["draft_report"]
    )

    print("\n========== FINAL EVALUATION ==========")

    print(
        f"\nRelevance: "
        f"{llm_scores['relevance']}/100"
    )

    print(
        f"Grounding: "
        f"{llm_scores['grounding']}/100"
    )

    print(
        f"Completeness: "
        f"{llm_scores['completeness']}/100"
    )

    print(
        f"Citation Correctness: "
        f"{llm_scores['citation_correctness']}/100"
    )

    print(
        f"Overall Quality: "
        f"{llm_scores['overall_quality']}/100"
    )

    print(
        f"\nCitation Coverage: "
        f"{evaluation['citations']['coverage'] * 100:.2f}%"
    )

    print(
        f"Unsupported Claim Rate: "
        f"{evaluation['claims']['unsupported_rate'] * 100:.2f}%"
    )

    print(
        f"Retry Count: "
        f"{evaluation['agent']['retry_count']}"
    )

    print(
        f"Latency: "
        f"{evaluation['latency_seconds']} sec"
    )

    print(
        f"\nLLM Quality Score: "
        f"{llm_quality_score}/100"
    )

    print(
        f"FINAL AGENT SCORE: "
        f"{final_score}/100"
    )
        # ==========================================
    # COST REPORT
    # ==========================================

    cost_report = tracker.report()

    print("\n")
    print("=" * 60)
    print("💰 COST REPORT")
    print("=" * 60)

    print(
        f"Model: "
        f"{cost_report['model']}"
    )

    print(
        f"LLM Calls: "
        f"{cost_report['llm_calls']}"
    )

    print(
        f"Tool Calls: "
        f"{cost_report['tool_calls']}"
    )

    print(
        f"Input Tokens: "
        f"{cost_report['input_tokens']}"
    )

    print(
        f"Output Tokens: "
        f"{cost_report['output_tokens']}"
    )

    print(
        f"Total Tokens: "
        f"{cost_report['total_tokens']}"
    )

    print(
        f"Estimated Cost: "
        f"${cost_report['estimated_cost_usd']}"
    )

    print(
        f"LLM Latency: "
        f"{cost_report['total_latency_seconds']} sec"
    )

    # ==========================================
    # PER NODE COST / USAGE
    # ==========================================

    print("\n========== PER NODE USAGE ==========")

    for node, data in cost_report[
        "node_usage"
    ].items():

        print(f"\n[{node}]")

        print(
            f"Calls: "
            f"{data['calls']}"
        )

        print(
            f"Input tokens: "
            f"{data['input_tokens']}"
        )

        print(
            f"Output tokens: "
            f"{data['output_tokens']}"
        )

        print(
            f"Latency: "
            f"{data['latency']:.3f}s"
        ) 

if __name__ == "__main__":
    asyncio.run(main())
