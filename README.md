[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/o0oUmbIH)
[![Open in Visual Studio Code](https://classroom.github.com/assets/open-in-vscode-2e0aaae1b6195c2367325f4f02e2d04e9abb55f0b24a779b69b11b9e10269abc.svg)](https://classroom.github.com/online_ide?assignment_repo_id=23774706&assignment_repo_type=AssignmentRepo)
# Intent Registry API — v1.0.0

An enterprise registry for reusable intent files — enabling engineering teams to register, discover, and standardize intent-driven engineering assets across stacks, domains, and project types.

## What This Is

The Intent Registry API is a FastAPI service that acts as a central catalog for intent files. An intent file is a structured specification that drives code generation and project scaffolding. This registry gives teams a searchable, versioned, governed store of those assets.

## Goals

- Let teams **register** intent files with rich, searchable metadata
- Let teams **discover** existing intent files before building from scratch
- Enforce **governance** through validation, versioning, and a trust lifecycle
- Support **MongoDB** persistence behind a repository abstraction (initially backed by an in-memory mock)

---

## Quick Start

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn app.main:app --reload --port 9000

# 4. Open Swagger UI
open http://localhost:9000/docs
```

## Run Tests

```bash
source .venv/bin/activate
pytest tests/ -v
```

---

## API

Base path: `/api/v1/intent-registry`

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/items` | Register a new intent file |
| `GET` | `/items/{registry_id}` | Retrieve by registry ID |
| `GET` | `/items` | Search with metadata filters |

### Swagger UI

Interactive docs: `http://localhost:9000/docs`
ReDoc: `http://localhost:9000/redoc`

---

### Register an intent file

```bash
curl -X POST http://localhost:9000/api/v1/intent-registry/items \
  -H "Content-Type: application/json" \
  -d '{
    "intent_id": "ios-weather-app-starter",
    "name": "iOS Weather App Starter",
    "description": "Starter intent for generating a SwiftUI weather application. Scaffolds a production-style iOS app with location services, a network layer, and a SwiftUI view hierarchy. Suitable for teams starting a new consumer weather feature on iOS 17+.",
    "intent_version": "1.0.0",
    "status": "draft",
    "maturity_level": "structured",
    "application_type": "ios_app",
    "domain": "weather",
    "owner_team": "architecture-team",
    "created_by": "mark.kendall",
    "stack": ["ios", "swift", "swiftui"],
    "languages": ["swift"],
    "platforms": ["ios"],
    "constraints": ["ios17_plus", "location_services_required"],
    "tags": ["starter", "ios", "swiftui", "weather", "mobile"],
    "intent_file_payload": {
      "intent_version": "1.0.0",
      "goal": { "summary": "Build an iOS weather app using SwiftUI" }
    }
  }'
```

### Get a registered item

```bash
curl http://localhost:9000/api/v1/intent-registry/items/{registry_id}
```

### Search the registry

```bash
curl "http://localhost:9000/api/v1/intent-registry/items?stack=swift&domain=weather&status=draft"
```

Supported filters: `stack`, `language`, `platform`, `application_type`, `pattern`, `domain`, `capability`, `maturity_level`, `constraints`, `owner_team`, `tags`, `created_by`, `status`

---

## Status Lifecycle

The `status` field signals how much trust a consumer can place in an entry:

| Status | Meaning |
|--------|---------|
| `draft` | Written but not yet reviewed. Useful starting point, not a trusted standard. |
| `reviewed` | Approved by an architect or senior engineer. Requires `quality.has_success_criteria=true`. |
| `production_tested` | Implemented and deployed by at least one team. Gold standard for reuse. |
| `deprecated` | Outdated. Not suitable for new builds. |

---

## Data Model

| Field | Required | Description |
|-------|----------|-------------|
| `registry_id` | auto | Generated unique ID (e.g. `intentreg_067194c969d1`) |
| `intent_id` | yes | Stable logical ID from the intent file |
| `intent_version` | yes | Semantic version of the intent file |
| `name` | yes | Human-readable name |
| `description` | yes | 2–4 sentence outcome statement for an unfamiliar engineer |
| `status` | yes | Trust lifecycle: `draft` · `reviewed` · `production_tested` · `deprecated` |
| `maturity_level` | yes | `discovery` · `structured` · `compiled` · `engineered` |
| `application_type` | yes | e.g. `ios_app`, `rest_api`, `microservice` |
| `domain` | yes | e.g. `payments`, `weather`, `platform_engineering` |
| `stack` | yes (≥1) | e.g. `["ios", "swift", "swiftui"]` |
| `languages` | yes (≥1) | e.g. `["swift"]` |
| `constraints` | yes (≥1) | Conditions this intent was designed for |
| `owner_team` | yes | Owning team |
| `created_by` | yes | Creator identifier |
| `intent_file_payload` | yes | The full raw intent file content |
| `platforms` | no | e.g. `["ios", "kubernetes"]` |
| `architecture_pattern` | no | e.g. `["clean_architecture"]` |
| `capability` | no | e.g. `scaffolding`, `code_generation` |
| `tags` | no | Free-form tags for discovery |
| `quality` | no | `has_tests`, `has_success_criteria`, `has_execution_boundaries`, `confidence_score` |
| `last_validated_at` | conditional | Required when `status=production_tested` |
| `source_control` | no | `repo_url`, `branch`, `commit_hash`, `file_path` |
| `usage_guidance` | no | `when_to_use`, `when_not_to_use`, `prerequisites`, `expected_outputs` |

---

## Validation Rules

- `intent_id`, `name`, `description`, `intent_version`, `application_type`, `domain`, `owner_team`, `created_by`, and `intent_file_payload` are required
- At least one `stack`, one `language`, and one `constraints` value is required
- `status` must be one of `draft`, `reviewed`, `production_tested`, `deprecated`
- `maturity_level` must be one of `discovery`, `structured`, `compiled`, `engineered`
- `status=reviewed` requires `quality.has_success_criteria=true`
- `status=production_tested` requires `quality.has_success_criteria=true`, `quality.has_execution_boundaries=true`, and `last_validated_at` set
- Duplicate `intent_id` + `intent_version` combinations are rejected with HTTP 409

---

## Error Responses

| Code | HTTP Status | Meaning |
|------|-------------|---------|
| `INTENT_VALIDATION_FAILED` | 422 | Missing or invalid fields |
| `INTENT_DUPLICATE` | 409 | Same `intent_id` + `intent_version` already registered |
| `INTENT_NOT_FOUND` | 404 | Registry ID does not exist |
| `INTENT_REGISTRY_STORAGE_ERROR` | 500 | Persistence failure |

---

## Switching to MongoDB

Set environment variables before starting the server:

```bash
export REPOSITORY_TYPE=mongo
export MONGO_URI=mongodb://localhost:27017
export MONGO_DB=intent_registry
uvicorn app.main:app --reload --port 9000
```

No code changes required — only the config changes.

---

## Tech Stack

- **Python 3.11+** + **FastAPI**
- **Pydantic v2** for request/response validation
- **Repository pattern** — in-memory mock by default, MongoDB-ready via motor/pymongo
- **pytest** + **httpx** for testing

## Project Structure

```
app/
  main.py                              # FastAPI entry point + Swagger config
  api/v1/
    intent_registry_router.py          # Route definitions only
  models/
    intent_registry_models.py          # Pydantic request/response models + enums
  services/
    intent_registry_service.py         # Validation, normalization, duplicate checks
  repositories/
    intent_registry_repository.py      # Abstract interface
    mock_intent_registry_repository.py # Default in-memory implementation
    mongo_intent_registry_repository.py# MongoDB stub (motor)
  core/
    config.py                          # Repository selection via env vars
    errors.py                          # Structured error types + exception handlers
tests/
  test_intent_registry_api.py          # 20 tests covering all endpoints and rules
requirements.txt
```

---

## Repository

https://github.com/kendallmark3/intentregistry
