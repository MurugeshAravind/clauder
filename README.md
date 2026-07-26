# Clauder

Clauder helps developers discover nearby teammates with overlapping skills, without exposing private profile details or precise location data.

Built with LangGraph and Gemini, Clauder orchestrates a three-node graph for proximity filtering, profile scoping, and compatibility recommendation. Raw profile text and exact location records stay in `private_state` and never reach the API response; the assistant only works with derived skill tags, coarse proximity buckets, and deterministic compatibility scores.

## Why It Exists

In large organizations, developers often work near teammates with overlapping skills or related project interests without realizing it. Traditional people search tools rely on static profiles, while naive AI matching can expose too much personal context or location detail.

Clauder explores a safer collaboration-discovery pattern: use proximity first, read only the profiles needed for nearby candidates, convert raw context into derived skill tags, and return a recommendation without revealing names, contact handles, exact desks, raw profile text, or coordinates.

## What Makes It Different

- Proximity is resolved before profile reading, so developers outside the nearby candidate set are never loaded for matching.
- Raw profile text and exact location records are kept in `private_state` — never returned in the API response.
- Deterministic service functions handle proximity filtering, tag extraction, and compatibility scoring.
- Gemini generates human-readable rationales and collaboration suggestions (falls back to template text if unavailable).
- The final response is strict JSON, making the recommendation easy to test, inspect, and integrate.

## Demo Flow

1. Send a POST to `/recommendations` with a developer ID, for example `{"requester_id":"dev001"}`.
2. Clauder finds nearby developers using coarse proximity buckets only.
3. Clauder reads profile context only for the requester and nearby candidates.
4. Raw profile text is converted into derived skill and interest tags.
5. Nearby candidates are scored and ranked with deterministic Jaccard similarity.
6. Gemini generates grounded rationales and collaboration suggestions.
7. The API returns a privacy-preserving JSON recommendation.

Example output shape:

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

## What Is Included

```text
clauder_product/
  api.py              FastAPI entry point
  graph.py            LangGraph state graph (3 nodes)
  services.py         Deterministic business logic
  llm.py              Gemini chat model setup
mock_data/
  locations.json      Mock developer locations
  profiles/           Mock profile markdown files (4 developers)
tests/
  clauder_product/
    test_services.py  Contract tests
architecture.md       Architecture documentation
summary.md            Project summary
requirements.txt      Python dependencies
```

## Setup

Use Python 3.10 or newer.

Create a virtual environment and install dependencies from the project root.

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The project depends on:

```text
langgraph>=0.2.0
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
pydantic>=2.8.0
langchain-google-genai>=2.0.0
```

Set your Gemini API key. The system works without it (falls back to template text), but rationales will be richer with Gemini.

`.env` example:

```env
GOOGLE_API_KEY=your-gemini-api-key
```

Shell environment:

Windows PowerShell:

```powershell
$env:GOOGLE_API_KEY = "your-gemini-api-key"
```

macOS / Linux:

```bash
export GOOGLE_API_KEY="your-gemini-api-key"
```

## Run

Start the API server from the project root:

```bash
uvicorn clauder_product.api:app --reload
```

Then post to `http://127.0.0.1:8000/recommendations`:

```bash
curl -X POST http://127.0.0.1:8000/recommendations \
  -H "Content-Type: application/json" \
  -d '{"requester_id":"dev001"}'
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

## Demo Queries

```text
POST /recommendations {"requester_id":"dev001"}
```

```text
POST /recommendations {"requester_id":"dev002"}
```

```text
POST /recommendations {"requester_id":"dev004"}
```

## Expected Demo Behavior

- `dev001` should rank `dev002` highest.
- `dev002` shares `graphql` and `typescript` with `dev001`.
- `dev004` is nearby but has weak skill overlap.
- `dev003` is in a different building and is filtered out before profile scoring.
- The final answer should not expose raw profile text, names, contact handles, exact desk/floor values, or raw coordinates.

## Test

Quick regression check:

```bash
python -m unittest tests.clauder_product.test_services
```

The tests verify privacy boundaries, deterministic scoring, mock data consistency, and that raw data never leaks into the recommendation output.
