# Clauder Project Summary

Clauder is a privacy-preserving, proximity-aware developer matchmaker built on Neuro SAN Studio. It helps a developer discover nearby colleagues who are good collaboration candidates based on skill and interest overlap, while deliberately minimizing exposure of raw personal profile and location data.

## Problem

In large organizations, developers often work near people who could help them with code reviews, API migrations, architecture questions, design systems, data pipelines, or machine learning tooling. The problem is not just finding someone with the right skill; the most useful collaborator is often someone with relevant expertise who is also physically reachable for a quick pairing session or informal discussion.

At the same time, a collaboration assistant can become uncomfortable if it exposes raw profile text, desk locations, exact coordinates, or contact details too freely. Clauder addresses both sides: it recommends useful collaborators and demonstrates a privacy-oriented architecture.

## Solution

Clauder uses a small multi-agent network:

- A frontman coordinator receives the user request and orchestrates the workflow.
- A proximity routing agent finds nearby developers through a deterministic coded tool.
- A profile scoping agent extracts skill and interest tags through a coded tool.
- A compatibility recommendation agent scores candidates and returns grounded collaboration suggestions.

The execution order is intentional. Clauder resolves proximity first, then reads profiles only for the requester and nearby candidates. This avoids loading profile data for people who are not viable nearby collaborators.

## Demo Scenario

The bundled mock data contains four fake developer profiles:

- `dev001`: frontend, React, TypeScript, GraphQL, accessibility, design systems.
- `dev002`: platform APIs, TypeScript, GraphQL, Node.js, PostgreSQL, API design.
- `dev003`: applied ML, Python, PyTorch, NLP, vector search.
- `dev004`: data platform, Python, Airflow, dbt, MLOps, data pipelines.

For the prompt:

```text
I'm dev001, who should I collaborate with nearby?
```

Clauder should identify `dev002` as the strongest nearby match because `dev001` and `dev002` share `graphql` and `typescript`. `dev004` is also nearby but has weaker skill overlap. `dev003` is excluded before profile scoring because the mock location data places that developer in another building.

## Why Neuro SAN

The project uses Neuro SAN's strengths directly:

- HOCON configuration makes the agent topology inspectable and easy to modify.
- The frontman delegates work to specialized agents instead of using one large prompt.
- CodedTools handle deterministic lookup and scoring.
- `sly_data` keeps raw profile text and raw location records outside the model-visible response path.
- NSFlow provides an interactive demo surface with sample queries.

This is not a generic chatbot over documents. It is a coordinated agent network where each part owns a clear responsibility.

## Privacy Story

Clauder's headline is privacy preservation. In the PoC, raw profile markdown and raw location JSON are read by coded tools but are not returned to the LLM-facing outputs. The LLM receives only derived signals such as tags, proximity buckets, compatibility scores, and shared interests.

The final answer avoids names, exact coordinates, contact handles, raw desk data, and raw profile text. It includes a `reveal_on_consent` field to show how a future production system could reveal sensitive details only after both parties consent.

## Code Quality

The project keeps the implementation intentionally small:

- One HOCON network.
- Three coded tools.
- Four mock profiles.
- One mock location file.
- Focused contract tests.

The tests validate privacy boundaries, HOCON coded tool class paths, argument schema consistency, bounded scoring, sample query metadata, and mock data consistency.

## Limitations

This is a hackathon proof of concept, not a production people-discovery system. The profile parser uses a simple keyword taxonomy rather than embeddings. Location is mocked through static JSON. Contact reveal is represented as an output contract rather than a real consent workflow.

These limitations are deliberate. The PoC focuses on showing the agentic architecture, privacy boundary, and collaboration recommendation flow clearly within the hackathon scope.

## Demo Video Plan

A five-minute demo can cover:

1. The problem: finding nearby relevant collaborators without exposing raw data.
2. The architecture: frontman, proximity routing, profile scoping, compatibility recommendation.
3. The privacy mechanism: raw profile/location data stays in `sly_data`.
4. The live prompt: `I'm dev001, who should I collaborate with nearby?`
5. The result: `dev002` is recommended because of GraphQL and TypeScript overlap.
