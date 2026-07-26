"""Privacy-preserving Clauder service functions.

Framework-neutral service layer used by LangGraph nodes, FastAPI handlers,
and tests. Raw profile and location data stays in private_state — never
exposed to LLM-facing outputs.
"""

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROFILES_DIR = ROOT / "mock_data" / "profiles"
LOCATIONS_PATH = ROOT / "mock_data" / "locations.json"

SKILL_TAXONOMY = [
    "react",
    "typescript",
    "graphql",
    "node.js",
    "postgresql",
    "python",
    "pytorch",
    "nlp",
    "airflow",
    "dbt",
    "accessibility",
    "design systems",
    "mlops",
    "vector search",
    "data pipelines",
    "api design",
]

PROXIMITY_RANK = {"same_floor": 0, "same_building": 1}


def load_locations() -> dict[str, Any]:
    """Load mock locations for the current demo fixture set."""
    data = json.loads(LOCATIONS_PATH.read_text(encoding="utf-8"))
    data.pop("_comment", None)
    return data


def proximity_bucket(requester_loc: dict[str, Any], other_loc: dict[str, Any]) -> str | None:
    """Return a safe proximity bucket without exposing exact location fields."""
    if requester_loc["building"] != other_loc["building"]:
        return None
    if requester_loc["floor"] == other_loc["floor"]:
        return "same_floor"
    return "same_building"


def find_nearby_developers(requester_id: str, private_state: dict[str, Any]) -> dict[str, Any]:
    """Find nearby developers and keep raw locations in private state only."""
    locations = load_locations()
    private_state["locations"] = locations
    requester_loc = locations.get(requester_id)
    if requester_loc is None:
        return {"requester_id": requester_id, "nearby_developers": []}

    nearby = []
    for developer_id, location in locations.items():
        if developer_id == requester_id:
            continue
        bucket = proximity_bucket(requester_loc, location)
        if bucket is not None:
            nearby.append({"developer_id": developer_id, "proximity": bucket})
    return {"requester_id": requester_id, "nearby_developers": nearby}


def load_profile(developer_id: str) -> str:
    """Load one mock profile, returning an empty profile when absent."""
    path = PROFILES_DIR / f"{developer_id}_global.md"
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def extract_tags(raw_text: str) -> list[str]:
    """Extract allowed skill tags from raw profile text."""
    lowered = raw_text.lower()
    return [skill for skill in SKILL_TAXONOMY if re.search(re.escape(skill), lowered)]


def read_profile_tags(developer_id: str, private_state: dict[str, Any]) -> dict[str, Any]:
    """Read a profile but return only derived tags."""
    raw_text = load_profile(developer_id)
    private_state.setdefault("raw_profiles", {})[developer_id] = raw_text
    return {"developer_id": developer_id, "tags": extract_tags(raw_text)}


def score_compatibility(profile_a_tags: list[str], profile_b_tags: list[str]) -> dict[str, Any]:
    """Compute deterministic Jaccard compatibility."""
    set_a = {tag.lower() for tag in profile_a_tags}
    set_b = {tag.lower() for tag in profile_b_tags}
    shared = sorted(set_a & set_b)
    union = set_a | set_b
    score = round((len(shared) / len(union)) * 100) if union else 0
    return {"compatibility_score": score, "shared_interests": shared}


def rank_candidates(
    requester_tags: list[str], candidates: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Score and rank candidates by compatibility, then proximity.

    Returns sorted list of {developer_id, proximity, compatibility_score,
    shared_interests} — no LLM-generated text yet.
    """
    matches = []
    for candidate in candidates:
        score = score_compatibility(requester_tags, candidate["tags"])
        matches.append(
            {
                "developer_id": candidate["developer_id"],
                "proximity": candidate["proximity"],
                "compatibility_score": score["compatibility_score"],
                "shared_interests": score["shared_interests"],
            }
        )
    matches.sort(
        key=lambda item: (-item["compatibility_score"], PROXIMITY_RANK[item["proximity"]])
    )
    return matches


def build_recommendation(requester_id: str, requester_tags: list[str], candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Build the final safe JSON recommendation without raw data."""
    matches = []
    for candidate in candidates:
        score = score_compatibility(requester_tags, candidate["tags"])
        shared = score["shared_interests"]
        rationale = (
            f"The strongest overlap is around {', '.join(shared)} work."
            if shared
            else "There is limited direct skill overlap, so start with a short discovery conversation."
        )
        matches.append(
            {
                "developer_id": candidate["developer_id"],
                "proximity": candidate["proximity"],
                "compatibility_score": score["compatibility_score"],
                "shared_interests": shared,
                "rationale": rationale,
                "collaboration": {
                    "github": "Open a shared issue or PR review around the overlapping technical area.",
                    "in_person": "Use the coarse proximity bucket for a short consent-based pairing session.",
                },
            }
        )
    matches.sort(key=lambda item: (-item["compatibility_score"], PROXIMITY_RANK[item["proximity"]]))
    return {"query_developer": requester_id, "matches": matches, "reveal_on_consent": ["contact_handle", "desk_location"]}
