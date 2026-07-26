"""LangGraph orchestration for the product-oriented Clauder flow."""

import json
import re
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from clauder_product.services import (
    find_nearby_developers,
    rank_candidates,
    read_profile_tags,
)


class ClauderState(TypedDict, total=False):
    """Graph state with safe outputs separated from private raw data."""

    requester_id: str
    private_state: dict[str, Any]
    nearby_developers: list[dict[str, Any]]
    requester_tags: list[str]
    candidates: list[dict[str, Any]]
    recommendation: dict[str, Any]


def proximity_node(state: ClauderState) -> ClauderState:
    private_state = state.setdefault("private_state", {})
    result = find_nearby_developers(state["requester_id"], private_state)
    return {
        **state,
        "nearby_developers": result["nearby_developers"],
        "private_state": private_state,
    }


def profile_scope_node(state: ClauderState) -> ClauderState:
    private_state = state.setdefault("private_state", {})
    requester_profile = read_profile_tags(state["requester_id"], private_state)
    candidates = []
    for nearby in state.get("nearby_developers", []):
        profile = read_profile_tags(nearby["developer_id"], private_state)
        candidates.append({**profile, "proximity": nearby["proximity"]})
    return {
        **state,
        "requester_tags": requester_profile["tags"],
        "candidates": candidates,
        "private_state": private_state,
    }


_RECOMMENDATION_PROMPT = """You are a developer matchmaker. Given scored candidates for a developer, write a one-sentence rationale and collaboration suggestions for each candidate.

Return ONLY a JSON array. No extra text. Each element:

{{
  "developer_id": "<id>",
  "rationale": "<one sentence grounded in shared_interests>",
  "collaboration": {{
    "github": "<concrete suggestion for async collaboration>",
    "in_person": "<concrete suggestion for in-person pairing>"
  }}
}}

If shared_interests is empty, suggest a discovery conversation instead of inventing overlap.

Input:
{input_json}

Output:"""


def _gemini_rationales(ranked_matches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Call Gemini to generate rationales and collaboration suggestions."""
    try:
        from clauder_product.llm import create_gemini_chat

        llm = create_gemini_chat()
        if llm is None:
            return []
    except Exception:
        return []

    try:
        input_json = json.dumps(ranked_matches, indent=2)
        response = llm.invoke(_RECOMMENDATION_PROMPT.format(input_json=input_json))
        text = response.content if hasattr(response, "content") else str(response)
        # Strip markdown code fences if present.
        text = re.sub(r"^```(?:json)?\s*", "", text.strip())
        text = re.sub(r"\s*```$", "", text)
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return parsed
    except Exception:
        pass
    return []


def _merge_llm_rationales(
    ranked_matches: list[dict[str, Any]], llm_matches: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Merge LLM-generated rationales into ranked matches. Falls back to templates."""
    llm_by_id = {m["developer_id"]: m for m in llm_matches}
    merged = []
    for match in ranked_matches:
        llm_entry = llm_by_id.get(match["developer_id"])
        shared = match.get("shared_interests", [])
        if llm_entry and llm_entry.get("rationale"):
            rationale = llm_entry["rationale"]
            collaboration = llm_entry.get("collaboration", {})
        else:
            rationale = (
                f"The strongest overlap is around {', '.join(shared)} work."
                if shared
                else "There is limited direct skill overlap, so start with a short discovery conversation."
            )
            collaboration = {
                "github": "Open a shared issue or PR review around the overlapping technical area.",
                "in_person": "Use the coarse proximity bucket for a short consent-based pairing session.",
            }
        merged.append(
            {
                **match,
                "rationale": rationale,
                "collaboration": collaboration,
            }
        )
    return merged


def recommendation_node(state: ClauderState) -> ClauderState:
    ranked = rank_candidates(
        state.get("requester_tags", []),
        state.get("candidates", []),
    )
    llm_matches = _gemini_rationales(ranked)
    matches = _merge_llm_rationales(ranked, llm_matches)
    recommendation = {
        "query_developer": state["requester_id"],
        "matches": matches,
        "reveal_on_consent": ["contact_handle", "desk_location"],
    }
    return {**state, "recommendation": recommendation}


def create_clauder_graph():
    workflow = StateGraph(ClauderState)
    workflow.add_node("proximity", proximity_node)
    workflow.add_node("profile_scope", profile_scope_node)
    workflow.add_node("recommendation", recommendation_node)
    workflow.set_entry_point("proximity")
    workflow.add_edge("proximity", "profile_scope")
    workflow.add_edge("profile_scope", "recommendation")
    workflow.add_edge("recommendation", END)
    return workflow.compile()


def recommend_collaborators(requester_id: str) -> dict[str, Any]:
    """Invoke the graph and return only the validated safe recommendation."""
    result = create_clauder_graph().invoke(
        {"requester_id": requester_id, "private_state": {}}
    )
    return result["recommendation"]
