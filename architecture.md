# Clauder Architecture

## Goal

Clauder recommends nearby developer collaborators without exposing raw profile text or raw location data to the language model. The project is a hackathon proof of concept that demonstrates how Neuro SAN can coordinate multiple specialized agents and deterministic coded tools.

## User Flow

1. A user enters a prompt such as: `I'm dev001, who should I collaborate with nearby?`
2. The frontman agent extracts the requester ID.
3. The frontman calls the proximity routing agent first.
4. The proximity routing agent calls a coded tool that returns only nearby developer IDs and coarse proximity buckets.
5. The frontman calls the profile scoping agent only for the requester and the nearby candidates.
6. The profile scoping agent calls a coded tool that reads mock `global.md` profiles and returns only derived tags.
7. The frontman calls the compatibility recommendation agent.
8. The compatibility agent calls a deterministic scoring tool and returns strict JSON with ranked matches.

## Agent Network

```text
clauder_frontman
  |
  +-- proximity_routing_agent
  |     |
  |     +-- ProximityTool
  |
  +-- profile_scoping_agent
  |     |
  |     +-- ProfileReaderTool
  |
  +-- compatibility_recommendation_agent
        |
        +-- CompatibilityScoringTool
```

## Neuro SAN Features Used

- Declarative HOCON agent network in `registries/clauder.hocon`.
- AAOSA-style frontman and down-chain agents.
- CodedTools for deterministic operations that should not be left to an LLM.
- `sly_data` for carrying raw profile and location records outside the visible model response path.
- NSFlow metadata and sample queries for a one-click demo experience.
- Strict final JSON contract for reliable downstream rendering or validation.

## Privacy-Preserving Design

Clauder is built around data minimization:

- Proximity is resolved before profile reading.
- Developers outside the nearby candidate set are not loaded for matching.
- Raw profile markdown is written into `sly_data` by `ProfileReaderTool`.
- Raw location records are written into `sly_data` by `ProximityTool`.
- Tool outputs contain only derived fields: developer IDs, skill tags, proximity buckets, compatibility scores, and shared interests.
- The final JSON includes `reveal_on_consent` as a consent-gated placeholder instead of exposing contact handles or exact location details.

## Coded Tools

### ProximityTool

Reads `mock_data/locations.json`, stores raw location data in `sly_data`, and returns only:

```json
{
  "requester_id": "dev001",
  "nearby_developers": [
    { "developer_id": "dev002", "proximity": "same_floor" }
  ]
}
```

### ProfileReaderTool

Reads mock `global.md` profile files, stores raw markdown in `sly_data`, and returns only extracted tags.

### CompatibilityScoringTool

Computes deterministic Jaccard overlap and returns:

```json
{
  "compatibility_score": 25,
  "shared_interests": ["graphql", "typescript"]
}
```

## Output Contract

The recommendation agent returns only JSON:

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

The PoC uses mock data for demo safety. In production, the same architecture can be extended by replacing:

- `locations.json` with badge, Wi-Fi access point, calendar-room, or office presence signals.
- Keyword tag extraction with embeddings or an internal skill graph.
- Mock profile files with user-owned profile context stores.
- Consent-gated placeholders with a real approval flow before contact/location disclosure.
