# cost_tracker.py

import time
from dataclasses import dataclass, field
from typing import Dict, Any
from contextvars import ContextVar


# =========================================================
# MODEL PRICING
# =========================================================
# USD per 1 million tokens.
#
# Keep these configurable because provider pricing can change.
# =========================================================

MODEL_PRICING = {
    "gemini-3.6-flash": {
        "input": 0.10,
        "output": 0.40,
    },

    "gemini-2.5-flash": {
        "input": 0.30,
        "output": 2.50,
    },
}


# =========================================================
# COST TRACKER
# =========================================================

@dataclass
class CostTracker:

    model_name: str = "gemini-3.6-flash"

    input_tokens: int = 0
    output_tokens: int = 0

    llm_calls: int = 0
    tool_calls: int = 0

    total_latency: float = 0.0

    # Per-node statistics
    node_usage: Dict[str, Dict[str, Any]] = field(
        default_factory=dict
    )

    metadata: Dict[str, Any] = field(
        default_factory=dict
    )

    # =====================================================
    # ADD LLM USAGE
    # =====================================================

    def add_llm_usage(
        self,
        input_tokens: int,
        output_tokens: int,
        latency: float = 0.0,
        node_name: str = "unknown",
    ):

        input_tokens = int(input_tokens or 0)
        output_tokens = int(output_tokens or 0)

        self.input_tokens += input_tokens
        self.output_tokens += output_tokens

        self.llm_calls += 1
        self.total_latency += latency

        # ---------------------------------------------
        # Per-node tracking
        # ---------------------------------------------

        if node_name not in self.node_usage:

            self.node_usage[node_name] = {
                "calls": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "latency": 0.0,
            }

        self.node_usage[node_name]["calls"] += 1

        self.node_usage[node_name]["input_tokens"] += (
            input_tokens
        )

        self.node_usage[node_name]["output_tokens"] += (
            output_tokens
        )

        self.node_usage[node_name]["latency"] += (
            latency
        )

    # =====================================================
    # TOOL CALL
    # =====================================================

    def add_tool_call(self):

        self.tool_calls += 1

    # =====================================================
    # TOTAL TOKENS
    # =====================================================

    @property
    def total_tokens(self):

        return (
            self.input_tokens
            + self.output_tokens
        )

    # =====================================================
    # COST
    # =====================================================

    def calculate_cost(self):

        pricing = MODEL_PRICING.get(
            self.model_name,
            {
                "input": 0.0,
                "output": 0.0,
            },
        )

        input_cost = (
            self.input_tokens / 1_000_000
        ) * pricing["input"]

        output_cost = (
            self.output_tokens / 1_000_000
        ) * pricing["output"]

        return input_cost + output_cost

    # =====================================================
    # REPORT
    # =====================================================

    def report(self):

        return {

            "model": self.model_name,

            "input_tokens": self.input_tokens,

            "output_tokens": self.output_tokens,

            "total_tokens": self.total_tokens,

            "llm_calls": self.llm_calls,

            "tool_calls": self.tool_calls,

            "estimated_cost_usd": round(
                self.calculate_cost(),
                6,
            ),

            "total_latency_seconds": round(
                self.total_latency,
                3,
            ),

            "node_usage": self.node_usage,
        }

    # =====================================================
    # RESET
    # =====================================================

    def reset(self):

        self.input_tokens = 0
        self.output_tokens = 0

        self.llm_calls = 0
        self.tool_calls = 0

        self.total_latency = 0.0

        self.node_usage.clear()
        self.metadata.clear()


# =========================================================
# REQUEST-SCOPED TRACKER
# =========================================================
#
# ContextVar is important.
#
# Later when you move this project to FastAPI, multiple
# users can run the agent at the same time.
#
# A global CostTracker would mix their costs.
#
# ContextVar keeps each request's tracker separate.
# =========================================================

_current_tracker = ContextVar(
    "current_cost_tracker",
    default=None,
)


def set_tracker(tracker: CostTracker):

    _current_tracker.set(tracker)


def get_tracker():

    return _current_tracker.get()


# =========================================================
# EXTRACT USAGE FROM LANGCHAIN RESPONSE
# =========================================================

def extract_usage(response):

    usage = getattr(
        response,
        "usage_metadata",
        None,
    )

    if usage is None:

        return 0, 0

    input_tokens = usage.get(
        "input_tokens",
        0,
    )

    output_tokens = usage.get(
        "output_tokens",
        0,
    )

    return (
        input_tokens or 0,
        output_tokens or 0,
    )


# =========================================================
# TRACKED SYNC INVOKE
# =========================================================

def tracked_invoke(
    llm,
    prompt,
    node_name="unknown",
):

    tracker = get_tracker()

    start = time.perf_counter()

    response = llm.invoke(prompt)

    latency = (
        time.perf_counter()
        - start
    )

    if tracker:

        input_tokens, output_tokens = (
            extract_usage(response)
        )

        tracker.add_llm_usage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency=latency,
            node_name=node_name,
        )

        print(
            f"[COST] {node_name} | "
            f"input={input_tokens} | "
            f"output={output_tokens} | "
            f"latency={latency:.3f}s"
        )

    return response


# =========================================================
# TRACKED ASYNC INVOKE
# =========================================================

async def tracked_ainvoke(
    llm,
    prompt,
    node_name="unknown",
):

    tracker = get_tracker()

    start = time.perf_counter()

    response = await llm.ainvoke(prompt)

    latency = (
        time.perf_counter()
        - start
    )

    if tracker:

        input_tokens, output_tokens = (
            extract_usage(response)
        )

        tracker.add_llm_usage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency=latency,
            node_name=node_name,
        )

        print(
            f"[COST] {node_name} | "
            f"input={input_tokens} | "
            f"output={output_tokens} | "
            f"latency={latency:.3f}s"
        )

    return response


# =========================================================
# TIMER
# =========================================================

class Timer:

    def __init__(self):

        self.start_time = None
        self.elapsed = 0.0

    def __enter__(self):

        self.start_time = time.perf_counter()

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ):

        self.elapsed = (
            time.perf_counter()
            - self.start_time
        )