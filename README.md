# handoff-sync

[![CI](https://github.com/OfficialJCastillo/handoff-sync/actions/workflows/ci.yml/badge.svg)](https://github.com/OfficialJCastillo/handoff-sync/actions/workflows/ci.yml)

A deterministic routing service for handing structured operational work to the right downstream queue, issue tracker, or notification channel.

## Overview

`handoff-sync` is a narrow, integration-oriented portfolio project focused on the moment after triage and planning. Instead of deciding what work is or how to execute it, this repo decides where structured work should go next:

- accept a normalized handoff item
- apply deterministic routing rules
- select a downstream destination and adapter
- generate a normalized payload for that destination
- surface routing rationale and warnings
- support dry-run preview before simulated dispatch

This repo is intentionally local-first and adapter-driven so its integration logic stays inspectable without depending on live external APIs.

## Demo Snapshot

Tiny browser demo preview:

![handoff-sync demo snapshot](docs/handoff-sync-demo-snapshot.svg)

## V1 Scope

- Local FastAPI service
- Deterministic routing with no hosted dependencies
- Preview and simulated dispatch flows
- Adapter-style destinations for GitHub issues, queue records, tickets, Slack-style notifications, and email messages
- Rules listing endpoint for delivery modes, adapter contracts, required fields, and routing signals
- Decision metadata with matched rule ID, adapter behavior, required fields, missing fields, and routing rationale
- Tiny browser demo at `GET /`
- Smoke tests and GitHub Actions CI

## Architecture

```text
handoff-sync/
├── app/
│   ├── api/
│   ├── schemas/
│   └── services/
├── tests/
├── README.md
├── requirements.txt
└── main.py
```

## Example Workflow

1. Submit a structured work item with category, priority, owner, and optional tags.
2. The service selects a destination such as an incident channel, GitHub issue queue, or operations inbox.
3. It returns the matched rule ID, routing rationale, missing fields, warnings, and the normalized payload that would be sent.
4. A caller can preview the handoff or simulate the dispatch path before enabling real adapters.

## How To Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open the tiny browser demo after starting the server:

```text
http://127.0.0.1:8000/
```

## API Endpoints

- `GET /` (tiny demo UI)
- `GET /health`
- `GET /handoff/rules`
- `POST /handoff/preview`
- `POST /handoff/route`

## Example Response

```json
{
  "destination": "engineering-issue-intake",
  "adapter": "github_issue",
  "target": "engineering/triage",
  "matched_rule_id": "bug-report-github",
  "rationale": "Route this bug report item to engineering-issue-intake using the github_issue adapter so the receiving team gets a normalized handoff.",
  "routing_rationale": [
    "Matched rule bug-report-github because of category=bug_report.",
    "Selected github_issue to generate a payload for engineering/triage."
  ],
  "adapter_behavior": "Builds an issue-style title, body, labels, and routing fields without calling GitHub.",
  "required_fields": [
    "title",
    "details",
    "owner",
    "reproduction details",
    "affected system"
  ],
  "missing_fields": [],
  "warnings": [
    "High-priority items should be acknowledged before async handoff delays accumulate."
  ],
  "payload": {
    "subject": "[HIGH] Regression in billing export",
    "body": "Category: bug_report\nOwner: support_lead\nTarget: engineering/triage\n\nNeed engineering triage for a billing export defect.",
    "labels": [
      "bug_report",
      "high",
      "engineering-issue-intake"
    ],
    "fields": {
      "owner": "support_lead",
      "category": "bug_report",
      "priority": "high",
      "target": "engineering/triage"
    }
  },
  "delivery_mode": "preview"
}
```

## Tiny Demo UI

The root page provides a one-screen interface for:

- title
- details
- category
- priority
- owner
- tags
- optional destination hint

It then previews or simulates the handoff decision without requiring a separate API client. The page also loads `GET /handoff/rules` so reviewers can inspect active routing rules, adapter contracts, required fields, and dry-run delivery modes.

## Design Notes

- The routing logic is intentionally deterministic so every handoff decision is explainable.
- `GET /handoff/rules` exposes the active policy instead of hiding routing rules inside implementation details.
- Preview and simulated dispatch modes generate payloads locally and never call live downstream systems.
- This project complements `ops-intake-hub` by taking normalized work and deciding where it should be sent.
- It complements `workflow-copilot` by focusing on downstream delivery rather than planning quality.
- It complements `rag-eval-lab` by demonstrating adapter-oriented backend integration design instead of evaluation infrastructure.

## GitHub Setup Notes

Suggested repo description:

`Deterministic routing service for handing structured operational work to the right downstream queue, issue tracker, or notification channel.`

Suggested topics:

- `integrations`
- `routing`
- `workflow`
- `fastapi`
- `python`
- `operations`
- `handoff`
- `api`

## Roadmap

- add real GitHub issue adapter support
- add Slack webhook and email adapter examples
- add configurable rules from YAML or JSON
- add audit log storage for simulated and real dispatches
