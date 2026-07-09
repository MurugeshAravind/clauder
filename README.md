# Clauder

Clauder helps developers discover nearby teammates with overlapping skills, without exposing private profile details or precise location data.

Built with Neuro SAN Studio, Clauder coordinates specialized agents for proximity filtering, profile scoping, and compatibility recommendation. Raw profile text and exact location records stay outside the model-visible response path; the assistant only works with derived skill tags, coarse proximity buckets, and deterministic compatibility scores.

## Why It Exists

In large organizations, developers often work near teammates with overlapping skills or related project interests without realizing it. Traditional people search tools rely on static profiles, while naive AI matching can expose too much personal context or location detail.

Clauder explores a safer collaboration-discovery pattern: use proximity first, read only the profiles needed for nearby candidates, convert raw context into derived skill tags, and return a recommendation without revealing names, contact handles, exact desks, raw profile text, or coordinates.

## What Makes It Different

- Proximity is resolved before profile reading, so developers outside the nearby candidate set are never loaded for matching.
- Raw profile text and exact location records are kept out of the model-visible response path.
- Coded tools perform deterministic profile scoping, proximity filtering, and compatibility scoring.
- The final response is strict JSON, making the recommendation easier to test, inspect, and integrate.

## Demo Flow

1. The user asks for a collaborator by developer ID, for example `dev001`.
2. Clauder finds nearby developers using coarse proximity buckets only.
3. Clauder reads profile context only for the requester and nearby candidates.
4. Raw profile text is converted into derived skill and interest tags.
5. Nearby candidates are scored and ranked with a deterministic compatibility tool.
6. The assistant returns a privacy-preserving JSON recommendation.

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
registries/
  manifest.hocon
  clauder.hocon
config/
  llm_config.hocon
coded_tools/
  clauder/
    profile_reader_tool.py
    proximity_tool.py
    compatibility_scoring_tool.py
mock_data/
  locations.json
  profiles/
docs/
  output_schema.md
tests/
  coded_tools/clauder/test_clauder_contracts.py
architecture.md
summary.md
requirements.txt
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

`neuro-san` and `nsflow` are installed through `neuro-san-studio` so their versions stay compatible with the Studio release being installed.

The project installs cleanly from PyPI using:

```text
neuro-san-studio==0.3.7
pyhocon==0.3.61
```

Configure at least one supported LLM provider key before running the app. You can use either a local `.env` file or shell environment variables.

`.env` example:

```env
ANTHROPIC_API_KEY=your-key
```

If your local runner does not pick up `.env`, set the same key in your shell before running `ns run`.

Shell environment examples:

Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "your-key"
# or
$env:ANTHROPIC_API_KEY = "your-key"
# or
$env:GOOGLE_API_KEY = "your-key"
```

macOS / Linux:

```bash
export OPENAI_API_KEY="your-key"
# or
export ANTHROPIC_API_KEY="your-key"
# or
export GOOGLE_API_KEY="your-key"
```

## Run

Run from the project root:

Windows PowerShell:

```powershell
$env:PYTHONPATH = (Get-Location).Path
$env:AGENT_TOOL_PATH = "coded_tools"
$env:AGENT_MANIFEST_FILE = "registries/manifest.hocon"

ns run
```

macOS / Linux:

```bash
export PYTHONPATH="$PWD"
export AGENT_TOOL_PATH="coded_tools"
export AGENT_MANIFEST_FILE="registries/manifest.hocon"

ns run
```

This uses the default Neuro SAN server port `8080` and NSFlow port `4173`.

Open:

```text
http://127.0.0.1:4173
```

Select the `clauder` network and try:

```text
I'm dev001, who should I collaborate with nearby?
```

## Demo Queries

```text
I'm dev001, who should I collaborate with nearby?
```

```text
Find a local collaborator for dev002 and explain the match as JSON.
```

```text
I'm dev004, show me the best nearby developer match without exposing private profile text.
```

```text
For dev001, rank all nearby collaborators and include compatibility scores.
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
python -m unittest tests.coded_tools.clauder.test_clauder_contracts
```

The tests verify privacy boundaries, coded tool contracts, HOCON class paths, sample query metadata, scoring, and mock data consistency.
