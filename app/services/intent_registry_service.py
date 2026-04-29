import uuid
from datetime import datetime, timezone
from typing import List

from app.core.errors import IntentDuplicateError, IntentNotFoundError, IntentValidationError
from app.models.intent_registry_models import (
    CreateIntentRegistryItemRequest,
    IntentRegistryItem,
    SearchFilters,
)
from app.repositories.intent_registry_repository import IntentRegistryRepository


def _generate_registry_id() -> str:
    return f"intentreg_{uuid.uuid4().hex[:12]}"


def _normalize(values: List[str]) -> List[str]:
    return [v.lower().strip() for v in values]


class IntentRegistryService:
    def __init__(self, repository: IntentRegistryRepository):
        self._repo = repository

    async def register(self, request: CreateIntentRegistryItemRequest) -> IntentRegistryItem:
        self._validate_status_rules(request)

        if await self._repo.exists_by_intent_version(request.intent_id, request.intent_version):
            raise IntentDuplicateError(request.intent_id, request.intent_version)

        now = datetime.now(timezone.utc)
        item = IntentRegistryItem(
            registry_id=_generate_registry_id(),
            intent_id=request.intent_id,
            name=request.name,
            description=request.description,
            intent_version=request.intent_version,
            status=request.status,
            maturity_level=request.maturity_level,
            application_type=request.application_type,
            domain=request.domain.lower().strip(),
            owner_team=request.owner_team.lower().strip(),
            created_by=request.created_by.lower().strip(),
            intent_file_payload=request.intent_file_payload,
            stack=_normalize(request.stack),
            languages=_normalize(request.languages),
            constraints=_normalize(request.constraints),
            platforms=_normalize(request.platforms),
            architecture_pattern=_normalize(request.architecture_pattern),
            capability=request.capability.lower().strip() if request.capability else None,
            starter_project=request.starter_project,
            tags=_normalize(request.tags),
            source_control=request.source_control,
            usage_guidance=request.usage_guidance,
            quality=request.quality,
            created_at=now,
            updated_at=now,
            last_validated_at=request.last_validated_at,
            deprecated_at=request.deprecated_at,
        )
        return await self._repo.save(item)

    async def get(self, registry_id: str) -> IntentRegistryItem:
        item = await self._repo.get_by_id(registry_id)
        if item is None:
            raise IntentNotFoundError(registry_id)
        return item

    async def search(self, filters: SearchFilters) -> List[IntentRegistryItem]:
        return await self._repo.search(filters)

    def _validate_status_rules(self, request: CreateIntentRegistryItemRequest) -> None:
        quality = request.quality

        if request.status.value == "reviewed":
            if not quality or not quality.has_success_criteria:
                raise IntentValidationError(
                    "status=reviewed requires quality.has_success_criteria=true"
                )

        if request.status.value == "production_tested":
            if not quality or not quality.has_success_criteria:
                raise IntentValidationError(
                    "status=production_tested requires quality.has_success_criteria=true"
                )
            if not quality.has_execution_boundaries:
                raise IntentValidationError(
                    "status=production_tested requires quality.has_execution_boundaries=true"
                )
            if not request.last_validated_at:
                raise IntentValidationError(
                    "status=production_tested requires last_validated_at to be set"
                )
