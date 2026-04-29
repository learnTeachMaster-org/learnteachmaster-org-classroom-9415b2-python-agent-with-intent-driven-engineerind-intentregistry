import pytest
from fastapi.testclient import TestClient

from app.api.v1.intent_registry_router import get_service
from app.main import app
from app.repositories.mock_intent_registry_repository import MockIntentRegistryRepository
from app.services.intent_registry_service import IntentRegistryService


def make_service():
    return IntentRegistryService(MockIntentRegistryRepository())


@pytest.fixture
def client():
    service = make_service()
    app.dependency_overrides[get_service] = lambda: service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


VALID_PAYLOAD = {
    "intent_id": "ios-weather-app-starter",
    "name": "iOS Weather App Starter",
    "description": (
        "Starter intent for generating a SwiftUI weather application. "
        "Scaffolds a production-style iOS app with location services, a network layer, "
        "and a SwiftUI view hierarchy. Suitable for teams starting a new consumer "
        "weather feature on iOS 17+."
    ),
    "intent_version": "1.0.0",
    "status": "draft",
    "maturity_level": "structured",
    "application_type": "ios_app",
    "domain": "weather",
    "owner_team": "architecture-team",
    "created_by": "mark.kendall",
    "stack": ["ios", "swift", "swiftui"],
    "languages": ["swift"],
    "constraints": ["ios17_plus", "location_services_required"],
    "platforms": ["ios"],
    "tags": ["starter", "ios", "swiftui"],
    "intent_file_payload": {
        "intent_version": "1.0.0",
        "goal": {"summary": "Build an iOS weather app using SwiftUI"},
    },
}


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_intent_success(client):
    resp = client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    assert resp.status_code == 201
    data = resp.json()
    assert data["registry_id"].startswith("intentreg_")
    assert data["intent_id"] == "ios-weather-app-starter"
    assert data["stack"] == ["ios", "swift", "swiftui"]
    assert data["domain"] == "weather"
    assert "created_at" in data
    assert "updated_at" in data


def test_register_intent_normalizes_fields(client):
    payload = {**VALID_PAYLOAD, "stack": ["IOS", "Swift"], "domain": "Weather"}
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["stack"] == ["ios", "swift"]
    assert data["domain"] == "weather"


def test_register_intent_duplicate(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "INTENT_DUPLICATE"


def test_register_intent_missing_required_field(client):
    payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "intent_id"}
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 422


def test_register_intent_empty_stack(client):
    payload = {**VALID_PAYLOAD, "stack": []}
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 422


def test_register_intent_empty_languages(client):
    payload = {**VALID_PAYLOAD, "languages": []}
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 422


def test_register_intent_empty_constraints(client):
    payload = {**VALID_PAYLOAD, "constraints": []}
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 422


def test_register_reviewed_without_success_criteria(client):
    payload = {
        **VALID_PAYLOAD,
        "status": "reviewed",
        "quality": {"has_success_criteria": False},
    }
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "INTENT_VALIDATION_FAILED"


def test_register_reviewed_with_success_criteria(client):
    payload = {
        **VALID_PAYLOAD,
        "status": "reviewed",
        "quality": {"has_success_criteria": True},
    }
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 201


def test_register_production_tested_without_last_validated_at(client):
    payload = {
        **VALID_PAYLOAD,
        "status": "production_tested",
        "quality": {"has_success_criteria": True, "has_execution_boundaries": True},
    }
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "INTENT_VALIDATION_FAILED"


def test_register_production_tested_valid(client):
    payload = {
        **VALID_PAYLOAD,
        "status": "production_tested",
        "quality": {"has_success_criteria": True, "has_execution_boundaries": True},
        "last_validated_at": "2026-01-15T10:00:00Z",
    }
    resp = client.post("/api/v1/intent-registry/items", json=payload)
    assert resp.status_code == 201
    assert resp.json()["last_validated_at"] is not None


def test_get_intent_by_id(client):
    post_resp = client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    registry_id = post_resp.json()["registry_id"]

    get_resp = client.get(f"/api/v1/intent-registry/items/{registry_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["registry_id"] == registry_id


def test_get_intent_not_found(client):
    resp = client.get("/api/v1/intent-registry/items/intentreg_doesnotexist")
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "INTENT_NOT_FOUND"


def test_search_all_items(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.get("/api/v1/intent-registry/items")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1


def test_search_by_stack(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.get("/api/v1/intent-registry/items?stack=swift")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1

    resp = client.get("/api/v1/intent-registry/items?stack=python")
    assert resp.json()["total"] == 0


def test_search_by_domain(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.get("/api/v1/intent-registry/items?domain=weather")
    assert resp.json()["total"] == 1

    resp = client.get("/api/v1/intent-registry/items?domain=payments")
    assert resp.json()["total"] == 0


def test_search_by_status(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.get("/api/v1/intent-registry/items?status=draft")
    assert resp.json()["total"] == 1

    resp = client.get("/api/v1/intent-registry/items?status=reviewed")
    assert resp.json()["total"] == 0


def test_search_by_language(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.get("/api/v1/intent-registry/items?language=swift")
    assert resp.json()["total"] == 1


def test_search_by_maturity_level(client):
    client.post("/api/v1/intent-registry/items", json=VALID_PAYLOAD)
    resp = client.get("/api/v1/intent-registry/items?maturity_level=structured")
    assert resp.json()["total"] == 1

    resp = client.get("/api/v1/intent-registry/items?maturity_level=engineered")
    assert resp.json()["total"] == 0
