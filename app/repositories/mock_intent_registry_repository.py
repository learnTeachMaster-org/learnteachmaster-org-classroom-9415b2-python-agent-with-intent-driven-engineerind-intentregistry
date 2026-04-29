from typing import Dict, List, Optional

from app.models.intent_registry_models import IntentRegistryItem, SearchFilters
from app.repositories.intent_registry_repository import IntentRegistryRepository


class MockIntentRegistryRepository(IntentRegistryRepository):
    def __init__(self):
        self._store: Dict[str, IntentRegistryItem] = {}

    async def save(self, item: IntentRegistryItem) -> IntentRegistryItem:
        self._store[item.registry_id] = item
        return item

    async def get_by_id(self, registry_id: str) -> Optional[IntentRegistryItem]:
        return self._store.get(registry_id)

    async def exists_by_intent_version(self, intent_id: str, intent_version: str) -> bool:
        return any(
            item.intent_id == intent_id and item.intent_version == intent_version
            for item in self._store.values()
        )

    async def search(self, filters: SearchFilters) -> List[IntentRegistryItem]:
        results = list(self._store.values())

        if filters.stack:
            val = filters.stack.lower()
            results = [r for r in results if val in r.stack]
        if filters.language:
            val = filters.language.lower()
            results = [r for r in results if val in r.languages]
        if filters.platform:
            val = filters.platform.lower()
            results = [r for r in results if val in r.platforms]
        if filters.application_type:
            val = filters.application_type.lower()
            results = [r for r in results if r.application_type.value == val]
        if filters.pattern:
            val = filters.pattern.lower()
            results = [r for r in results if val in r.architecture_pattern]
        if filters.domain:
            val = filters.domain.lower()
            results = [r for r in results if r.domain == val]
        if filters.capability:
            val = filters.capability.lower()
            results = [r for r in results if r.capability == val]
        if filters.maturity_level:
            val = filters.maturity_level.lower()
            results = [r for r in results if r.maturity_level.value == val]
        if filters.constraints:
            val = filters.constraints.lower()
            results = [r for r in results if val in r.constraints]
        if filters.owner_team:
            val = filters.owner_team.lower()
            results = [r for r in results if r.owner_team == val]
        if filters.tags:
            val = filters.tags.lower()
            results = [r for r in results if val in r.tags]
        if filters.created_by:
            val = filters.created_by.lower()
            results = [r for r in results if r.created_by == val]
        if filters.status:
            val = filters.status.lower()
            results = [r for r in results if r.status.value == val]

        return results
