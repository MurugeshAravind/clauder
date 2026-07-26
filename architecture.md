# Clauder Architecture

## Goal

Clauder recommends nearby developer collaborators without exposing raw profile text or raw location data to the language model. The implementation uses LangGraph for orchestration, FastAPI for the HTTP API, and Gemini (via langchain-google-genai) as the LLM provider.

## User Flow

1. A user sends a POST request to `/recommendations` with `{"requester_id":"dev001"}`.
2. The API calls the LangGraph state graph.
3. The proximity node finds nearby developers using mock location data — only coarse proximity buckets (`same_floor` / `same_building`) leave the node.
4. The profile scope node reads mock profile files only for the requester and nearby candidates, returning only extracted skill/interest tags.
5. The recommendation node scores candidates deterministically (Jaccard similarity), then calls Gemini to generate human-readable rationales and collaboration suggestions.
6. The API returns strict JSON with ranked matches — no raw profile text or coordinates.

## Graph Structure

```text
StateGraph(ClauderState)
  |
  +-- proximity_node
  |     calls find_nearby_developers() from services.py
  |     raw locations → private_state, safe buckets → state
  |
  +-- profile_scope_node
  |     calls read_profile_tags() for requester + each nearby dev
  |     raw markdown → private_state, tags → state
  |
  +-- recommendation_node
        calls rank_candidates() for deterministic Jaccard scoring
        calls Gemini to generate rationales + collaboration suggestions
        falls back to template text if Gemini is unavailable
```

## Service Layer

`clauder_product/services.py` contains all deterministic, framework-neutral business logic:

| Function | Role |
|---|---|
| `find_nearby_developers()` | Load locations, filter by building/floor, return proximity buckets |
| `read_profile_tags()` | Read mock profiles, extract tags via keyword taxonomy, keep raw text in private_state |
| `score_compatibility()` | Jaccard similarity over tag sets — returns score (0–100) and shared interests |
| `rank_candidates()` | Score all candidates, sort by compatibility then proximity |
| `build_recommendation()` | Fallback: build final JSON with template rationales (no LLM needed) |

## Privacy-Preserving Design

- Proximity is resolved first — only nearby developers proceed to profile reading.
- Raw profile markdown is written into `private_state` by `read_profile_tags()`.
- Raw location records are written into `private_state` by `find_nearby_developers()`.
- The graph's `recommendation_node` reads from `private_state` but returns only the `recommendation` key — raw data never reaches the API response.
- The final JSON includes `reveal_on_consent` as a consent-gated placeholder instead of exposing contact handles or exact location details.

## LLM Integration

The recommendation node calls Gemini to generate per-candidate rationales and collaboration suggestions. The LLM receives only scored/ranked candidate data (developer IDs, proximity buckets, compatibility scores, shared interests) — never raw profile text or coordinates.

If Gemini is unavailable (no `GOOGLE_API_KEY` set, network error, etc.), the node falls back to deterministic template text. This means the system is fully functional for demo/testing without any LLM.

## Output Contract

The API returns only JSON:

```json
{
  "query_developer": "dev001",
  "matches": [
    {
      "developer_id": "dev002",
      "proximity": "same_floor",
      "compatibility_score": 25,
      "shared_interests": ["graphql", "typescript"],
      "rationale": "The strongest overlap is around graphql and typescript work.",
      "collaboration": {
        "github": "Open a shared issue or PR review around the GraphQL API migration.",
        "in_person": "Use the same-floor proximity for a short pairing session."
      }
    }
  ],
  "reveal_on_consent": ["contact_handle", "desk_location"]
}
```

## Production Extensions

The PoC uses mock data for demo safety. In production:

- Replace `locations.json` with badge, Wi-Fi access point, calendar-room, or office presence signals.
- Replace keyword tag extraction with embeddings or an internal skill graph.
- Replace mock profile files with user-owned profile context stores.
- Replace consent-gated placeholders with a real approval flow before contact/location disclosure.
