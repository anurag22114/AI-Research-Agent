import time

from graph_agent import (
    graph,
    evaluate_agent,
    evaluate_with_llm,
    calculate_llm_quality_score,
    calculate_final_score,
    get_quality_grade,
)

from claim_evaluator import evaluate_claims


BENCHMARK_QUESTIONS = [
    "What are AI agents and how do they differ from traditional chatbots?",
    "How are enterprises using AI agents in 2026?",
    "What are the major challenges of deploying autonomous AI agents?",
    "How do multi-agent systems work?",
    "What is the role of RAG in enterprise AI agents?",
]


def create_initial_state(question):

    return {
        "user_query": question,
        "search_queries": [],
        "research_results": [],
        "analysis": "",
        "claims": [],
        "fact_check": "",
        "retry_count": 0,
        "draft_report": "",
        "evaluation": {}
    }


def run_benchmark(question):

    # Agent
    initial_state = create_initial_state(question)

    start_time = time.perf_counter()

    result = graph.invoke(initial_state)

    latency = time.perf_counter() - start_time

    # Deterministic evaluation
    evaluation = evaluate_agent(result)

    # LLM Judge
    judge_result = evaluate_with_llm(result)

    llm_scores = {
        "relevance":
            (judge_result.relevance_score / 5) * 100,

        "grounding":
            (judge_result.grounding_score / 5) * 100,

        "completeness":
            (judge_result.completeness_score / 5) * 100,

        "citation_correctness":
            (judge_result.citation_correctness_score / 5) * 100,

        "overall_quality":
            (judge_result.overall_score / 5) * 100
    }

    llm_quality_score = calculate_llm_quality_score(
        llm_scores
    )

    final_score = calculate_final_score(
        evaluation,
        llm_quality_score
    )

    grade = get_quality_grade(final_score)

    # Claim evaluator
    claim_evaluation = evaluate_claims(
        result.get("claims", [])
    )

    claim_summary = claim_evaluation["summary"]

    # Print
    print("\n" + "=" * 70)
    print("CLAIM EVALUATION")
    print("=" * 70)

    print(
        f"Total Claims:        {claim_summary['total_claims']}"
    )

    print(
        f"Supported:           {claim_summary['supported']}"
    )

    print(
        f"Partially Supported: "
        f"{claim_summary['partially_supported']}"
    )

    print(
        f"Unsupported:         {claim_summary['unsupported']}"
    )

    print(
        f"Grounding Score:     "
        f"{claim_summary['grounding_score']:.3f}"
    )

    print("\n" + "=" * 70)
    print("FINAL BENCHMARK")
    print("=" * 70)

    print(f"Final Score:         {final_score}")
    print(f"Grade:               {grade}")
    print(f"Latency:             {latency:.2f}s")

    return {
        "question": question,

        "quality": {
            "relevance": llm_scores["relevance"],
            "grounding": llm_scores["grounding"],
            "completeness": llm_scores["completeness"],
            "citation_correctness":
                llm_scores["citation_correctness"],
            "llm_quality_score": llm_quality_score,
            "final_score": final_score,
            "grade": grade
        },

        "claims": {
            "total":
                claim_summary["total_claims"],

            "supported":
                claim_summary["supported"],

            "partially_supported":
                claim_summary["partially_supported"],

            "unsupported":
                claim_summary["unsupported"],

            "grounding_score":
                claim_summary["grounding_score"]
        },

        "citations": {
            "count":
                evaluation["citations"]["count"],

            "coverage":
                evaluation["citations"]["coverage"]
        },

        "sources": {
            "total":
                evaluation["sources"]["total"],

            "unique":
                evaluation["sources"]["unique"]
        },

        "agent": {
            "retry_count":
                evaluation["agent"]["retry_count"]
        },

        "latency":
            round(latency, 2)
    }


def main():

    results = []

    for question in BENCHMARK_QUESTIONS:

        result = run_benchmark(question)

        results.append(result)

    print("\n\n")
    print("=" * 70)
    print("BENCHMARK SUMMARY")
    print("=" * 70)

    for result in results:

        print("\nQuestion:")
        print(result["question"])

        print(
            "Final Score:",
            result["quality"]["final_score"]
        )

        print(
            "Claim Grounding:",
            result["claims"]["grounding_score"]
        )

        print(
            "Unsupported Claims:",
            result["claims"]["unsupported"]
        )

        print(
            "Citation Coverage:",
            result["citations"]["coverage"]
        )

        print(
            "Latency:",
            result["latency"],
            "seconds"
        )


if __name__ == "__main__":
    main()