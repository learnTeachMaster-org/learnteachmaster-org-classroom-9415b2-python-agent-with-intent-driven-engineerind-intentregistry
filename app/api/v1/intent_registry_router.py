from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.core.config import get_repository
from app.models.intent_registry_models import (
    CreateIntentRegistryItemRequest,
    IntentRegistryItem,
    IntentRegistrySearchResponse,
    SearchFilters,
)
from app.services.intent_registry_service import IntentRegistryService

router = APIRouter()


def get_service() -> IntentRegistryService:
    return IntentRegistryService(get_repository())


@router.post(
    "/items",
    response_model=IntentRegistryItem,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new intent file",
    operation_id="register_intent_file",
)
async def register_intent_file(
    request: CreateIntentRegistryItemRequest,
    service: IntentRegistryService = Depends(get_service),
):
    return await service.register(request)


@router.get(
    "/items/{registry_id}",
    response_model=IntentRegistryItem,
    summary="Retrieve an intent by registry ID",
    operation_id="get_intent_registry_item",
)
async def get_intent_registry_item(
    registry_id: str,
    service: IntentRegistryService = Depends(get_service),
):
    return await service.get(registry_id)


@router.get(
    "/items",
    response_model=IntentRegistrySearchResponse,
    summary="Search intent registry items",
    operation_id="search_intent_registry_items",
)
async def search_intent_registry_items(
    stack: Optional[str] = Query(None, description="Filter by stack value (e.g. 'python', 'ios')"),
    language: Optional[str] = Query(None, description="Filter by language (e.g. 'swift', 'typescript')"),
    platform: Optional[str] = Query(None, description="Filter by platform (e.g. 'ios', 'kubernetes')"),
    application_type: Optional[str] = Query(None, description="Filter by application type"),
    pattern: Optional[str] = Query(None, description="Filter by architecture pattern"),
    domain: Optional[str] = Query(None, description="Filter by domain (e.g. 'payments', 'retail')"),
    capability: Optional[str] = Query(None, description="Filter by capability (e.g. 'scaffolding')"),
    maturity_level: Optional[str] = Query(None, description="Filter by maturity level"),
    constraints: Optional[str] = Query(None, description="Filter by constraint value"),
    owner_team: Optional[str] = Query(None, description="Filter by owning team"),
    tags: Optional[str] = Query(None, description="Filter by tag value"),
    created_by: Optional[str] = Query(None, description="Filter by creator"),
    item_status: Optional[str] = Query(None, alias="status", description="Filter by trust lifecycle status"),
    service: IntentRegistryService = Depends(get_service),
):
    filters = SearchFilters(
        stack=stack,
        language=language,
        platform=platform,
        application_type=application_type,
        pattern=pattern,
        domain=domain,
        capability=capability,
        maturity_level=maturity_level,
        constraints=constraints,
        owner_team=owner_team,
        tags=tags,
        created_by=created_by,
        status=item_status,
    )
    items = await service.search(filters)
    return IntentRegistrySearchResponse(items=items, total=len(items))
