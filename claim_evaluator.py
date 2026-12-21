from pdb import main
from typing import TypedDict
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os


load_dotenv()


# ============================================================
# LLM
# ============================================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0
)


# ============================================================
# STRUCTURED OUTPUT
# ============================================================

class ClaimEvaluation(BaseModel):
    claim: str
    verdict: str
    reasoning: str
    evidence_quality: int


class ClaimEvaluationResult(BaseModel):
    evaluations: list[ClaimEvaluation]


claim_evaluator_llm = llm.with_structured_output(
    ClaimEvaluationResult
)


# ============================================================
# CLAIM EVALUATOR
# ============================================================

def evaluate_claims(claims: list[dict]):

    if not claims:
        return {
            "evaluations": [],
            "summary": {
                "total_claims": 0,
                "supported": 0,
                "partially_supported": 0,
                "unsupported": 0,
                "grounding_score": 0
            }
        }

    formatted_claims = ""

    for i, claim in enumerate(claims, 1):

        formatted_claims += f"""
CLAIM {i}

Claim:
{claim.get("claim", "")}

Evidence:
{claim.get("evidence", "")}

Source:
{claim.get("source_title", "")}

URL:
{claim.get("source_url", "")}

Confidence:
{claim.get("confidence", "")}

-----------------------------------
"""

    prompt = f"""
You are a claim-level fact checking evaluator.

Your task is to determine whether each claim is actually
supported by the evidence provided for that claim.

Evaluate each claim independently.

Possible verdicts:

SUPPORTED
- Evidence directly supports the claim.

PARTIALLY_SUPPORTED
- Evidence supports only part of the claim or lacks
  enough information for the complete claim.

UNSUPPORTED
- Evidence does not support the claim.

Do NOT judge whether the claim is generally true from
your own knowledge.

Judge ONLY whether the supplied evidence supports it.

For each claim provide:

1. claim
2. verdict
3. reasoning
4. evidence_quality from 1 to 5

Claims:

{formatted_claims}
"""

    result = claim_evaluator_llm.invoke(prompt)

    evaluations = result.evaluations

    supported = 0
    partially_supported = 0
    unsupported = 0

    for evaluation in evaluations:

        verdict = evaluation.verdict.upper()

        if verdict == "SUPPORTED":
            supported += 1

        elif verdict == "PARTIALLY_SUPPORTED":
            partially_supported += 1

        elif verdict == "UNSUPPORTED":
            unsupported += 1

    total = len(evaluations)

    if total > 0:

        grounding_score = (
            supported
            + (partially_supported * 0.5)
        ) / total

    else:
        grounding_score = 0

    return {
        "evaluations": evaluations,
        "summary": {
            "total_claims": total,
            "supported": supported,
            "partially_supported": partially_supported,
            "unsupported": unsupported,
            "grounding_score": round(
                grounding_score,
                3
            )
        }
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    

    test_claims = [
        {
            "claim": "AI agents can use external tools.",
            "evidence": (
                "AI agents can interact with external "
                "tools and APIs to perform tasks."
            ),
            "source_title": "Example Source",
            "source_url": "https://example.com",
            "confidence": "high"
        },
        {
            "claim": "AI agents completely eliminate "
                    "the need for human oversight.",
            "evidence": (
                "AI agents can autonomously execute "
                "certain tasks."
            ),
            "source_title": "Example Source",
            "source_url": "https://example.com",
            "confidence": "medium"
        }
    ]

    result = evaluate_claims(test_claims)

    print("\n" + "=" * 70)
    print("CLAIM EVALUATION")
    print("=" * 70)

    for evaluation in result["evaluations"]:

        print("\nClaim:")
        print(evaluation.claim)

        print("Verdict:")
        print(evaluation.verdict)

        print("Reasoning:")
        print(evaluation.reasoning)

        print(
            "Evidence Quality:",
            evaluation.evidence_quality
        )

    print("\nSummary:")
    print(result["summary"])

  