# Clauder Project Summary

Clauder is a privacy-preserving, proximity-aware developer matchmaker built on LangGraph and Gemini. It helps a developer discover nearby colleagues who are good collaboration candidates based on skill and interest overlap, while deliberately minimizing exposure of raw personal profile and location data.

## Problem

In large organizations, developers often work near people who could help them with code reviews, API migrations, architecture questions, design systems, data pipelines, or machine learning tooling. The problem is not just finding someone with the right skill; the most useful collaborator is often someone with relevant expertise who is also physically reachable for a quick pairing session or informal discussion.

At the same time, a collaboration assistant can become uncomfortable if it exposes raw profile text, desk locations, exact coordinates, or contact details too freely. Clauder addresses both sides: it recommends useful collaborators and demonstrates a privacy-oriented architecture.

## Solution

Clauder uses a LangGraph state graph with three nodes:

- A proximity node finds nearby developers through deterministic service functions.
- A profile scope node extracts skill and interest tags without exposing raw profile text.
- A recommendation node scores candidates with deterministic Jaccard similarity, then calls Gemini to generate grounded collaboration suggestions.

The execution order is intentional. Clauder resolves proximity first, then reads profiles only for the requester and nearby candidates. This avoids loading profile data for people who are not viable nearby collaborators.

## Demo Scenario

The bundled mock data contains four fake developer profiles:

- `dev001`: frontend, React, TypeScript, GraphQL, accessibility, design systems.
- `dev002`: platform APIs, TypeScript, GraphQL, Node.js, PostgreSQL, API design.
- `dev003`: applied ML, Python, PyTorch, NLP, vector search.
- `dev004`: data platform, Python, Airflow, dbt, MLOps, data pipelines.

For a `POST /recommendations` with `{"requester_id":"dev001"}`:

Clauder identifies `dev002` as the strongest nearby match because `dev001` and `dev002` share `graphql` and `typescript`. `dev004` is also nearby but has weaker skill overlap. `dev003` is excluded before profile scoring because the mock location data places that developer in another building.

## Why LangGraph + Gemini

- LangGraph provides explicit state management and a clean node graph — each node has a single responsibility.
- The service layer (`clauder_product/services.py`) is framework-neutral — scoring, proximity, and tag extraction work without any orchestration framework.
- Gemini (via langchain-google-genai) provides LLM-powered rationales with a simple API key setup.
- The graph gracefully degrades: if Gemini is unavailable, deterministic template text fills in.
- FastAPI makes the system deployable as a standard REST API without proprietary runtimes.

## Privacy Story

Clauder's headline is privacy preservation. Raw profile markdown and raw location JSON are read by service functions but stored only in `private_state` — a dictionary that lives within the graph state but is never returned in the API response. The LLM receives only derived signals: developer IDs, proximity buckets, compatibility scores, and shared interests.

The final answer avoids names, exact coordinates, contact handles, raw desk data, and raw profile text. It includes a `reveal_on_consent` field to show how a future production system could reveal sensitive details only after both parties consent.

## Code Quality

The project keeps the implementation intentionally small:

- One LangGraph state graph (3 nodes).
- One service module with deterministic business logic.
- One FastAPI entry point (2 endpoints).
- Four mock profiles and one mock location file.
- Focused contract test.

The tests validate privacy boundaries, deterministic scoring, mock data consistency, and that raw data never leaks into the recommendation output.

## Limitations

This is a hackathon proof of concept, not a production people-discovery system. The profile parser uses a simple keyword taxonomy rather than embeddings. Location is mocked through static JSON. Contact reveal is represented as an output contract rather than a real consent workflow.

These limitations are deliberate. The PoC focuses on showing the graph architecture, privacy boundary, and collaboration recommendation flow clearly within the hackathon scope.

## Demo Plan

A five-minute demo can cover:

1. The problem: finding nearby relevant collaborators without exposing raw data.
2. The architecture: proximity → profile scope → recommendation with Gemini.
3. The privacy mechanism: raw profile/location data stays in `private_state`.
4. The live API call: `POST /recommendations {"requester_id":"dev001"}`.
5. The result: `dev002` is recommended because of GraphQL and TypeScript overlap.
