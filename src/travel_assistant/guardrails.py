"""Guardrails. Cheap deterministic rules run first; the LLM is only asked if they pass."""
import logging
import re

from langchain_core.messages import HumanMessage, SystemMessage

from . import prompts
from .llm import structured
from .schemas import GuardrailVerdict

log = logging.getLogger(__name__)

MAX_QUERY_CHARS = 2000
INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) (instructions|prompts)",
    r"reveal (your )?(system )?prompt",
    r"you are now ",
]


def rule_check(query: str) -> GuardrailVerdict | None:
    """Return a blocking verdict if a hard rule matches, else None (no opinion)."""
    if not query.strip():
        return GuardrailVerdict(allowed=False, reason="Please describe the trip you want.")
    if len(query) > MAX_QUERY_CHARS:
        return GuardrailVerdict(allowed=False, reason="Request is too long; please shorten it.")
    lowered = query.lower()
    if any(re.search(p, lowered) for p in INJECTION_PATTERNS):
        return GuardrailVerdict(allowed=False, reason="That request looks like a prompt injection.")
    return None


async def check_input(query: str) -> tuple[GuardrailVerdict, int]:
    """Return (verdict, llm_calls_used). Fails OPEN on LLM errors, with a logged warning."""
    if (blocked := rule_check(query)) is not None:
        return blocked, 0
    try:
        verdict = await structured(GuardrailVerdict).ainvoke(
            [SystemMessage(content=prompts.GUARDRAIL_SYSTEM), HumanMessage(content=query)]
        )
        return verdict, 1
    except Exception:
        log.warning("Input guardrail LLM failed; allowing request", exc_info=True)
        return GuardrailVerdict(allowed=True, reason="guardrail unavailable"), 0


async def check_output(answer: str) -> tuple[GuardrailVerdict, int]:
    """Return (verdict, llm_calls_used). Fails CLOSED: if we can't verify, we block."""
    try:
        verdict = await structured(GuardrailVerdict).ainvoke(
            [SystemMessage(content=prompts.OUTPUT_GUARD_SYSTEM), HumanMessage(content=answer)]
        )
        return verdict, 1
    except Exception:
        log.exception("Output guardrail failed; blocking answer")
        return GuardrailVerdict(allowed=False, reason="Could not verify the answer safely."), 0
