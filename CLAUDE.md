# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Python FastAPI Intent Registry API** — an enterprise registry for reusable intent files that enables teams to discover, register, and search intent-driven engineering assets.

The full project specification lives in [registry.md](registry.md). The code has not been generated yet; use the spec to drive implementation.

## Commands

Once the project is scaffolded, the standard commands will be:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
uvicorn app.main:app --reload

# Run tests
pytest tests/

# Run a single test
pytest tests/test_intent_registry_api.py::test_name -v
```

## Architecture

The project uses a strict layered architecture:

```
app/
  main.py                              # FastAPI app entrypoint
  api/v1/intent_registry_router.py     # Route definitions only
  models/intent_registry_models.py     # Pydantic request/response models
  services/intent_registry_service.py  # Business logic, validation, duplicate checks
  repositories/
    intent_registry_repository.py       # Abstract base interface
    mock_intent_registry_repository.py  # In-memory implementation (default)
    mongo_intent_registry_repository.py # MongoDB stub via motor/pymongo
  core/
    config.py  # App configuration (controls which repository is active)
    errors.py  # Structured error types
tests/
  test_intent_registry_api.py
```

**Key architectural rule**: FastAPI routes must never couple directly to MongoDB or any persistence layer — all storage goes through the repository interface. Swapping mock → Mongo must require only a config change.

## API Contract

Base path: `/api/v1/intent-registry`

| Method | Path | Description |
|--------|------|-------------|
| POST | `/items` | Register a new intent file |
| GET | `/items/{registry_id}` | Retrieve by registry ID |
| GET | `/items` | Search with query filters |

Search filters: `stack`, `language`, `platform`, `application_type`, `pattern`, `domain`, `capability`, `maturity_level`, `owner_team`, `tags`, `created_by`, `status`

## Error Codes

| Code | HTTP Status |
|------|-------------|
| `INTENT_VALIDATION_FAILED` | 422 |
| `INTENT_DUPLICATE` | 409 |
| `INTENT_NOT_FOUND` | 404 |
| `INTENT_REGISTRY_STORAGE_ERROR` | 500 |

## Key Implementation Rules

**Validation** (enforced in the service layer, not just Pydantic):
- `intent_id`, `name`, `description`, `intent_version`, `application_type`, `domain`, `owner_team`, `created_by`, and `intent_file_payload` are required
- At least one `stack`, one `language`, and one `constraints` value required
- `status` must be one of: `draft`, `reviewed`, `production_tested`, `deprecated`
- `maturity_level` must be one of: `discovery`, `structured`, `compiled`, `engineered`
- `status=reviewed` requires `quality.has_success_criteria=true`
- `status=production_tested` requires `quality.has_success_criteria=true`, `quality.has_execution_boundaries=true`, and `last_validated_at` set

**Status lifecycle** signals consumer trust: `draft` → `reviewed` → `production_tested` → `deprecated`. Never collapse `reviewed` and `production_tested` — the distinction between "architect approved" and "team shipped it" is the point.

**Duplicate detection**: reject duplicate `intent_id` + `intent_version` combinations with `INTENT_DUPLICATE` (409).

**Normalization**: lowercase searchable metadata fields (stack, language, platform, constraints, tags, etc.) before persistence.

**No authentication in v1.**
