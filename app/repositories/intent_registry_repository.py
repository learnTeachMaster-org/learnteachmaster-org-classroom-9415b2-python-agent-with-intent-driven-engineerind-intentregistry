from abc import ABC, abstractmethod
from typing import List, Optional

from app.models.intent_registry_models import IntentRegistryItem, SearchFilters


class IntentRegistryRepository(ABC):
    @abstractmethod
    async def save(self, item: IntentRegistryItem) -> IntentRegistryItem: ...

    @abstractmethod
    async def get_by_id(self, registry_id: str) -> Optional[IntentRegistryItem]: ...

    @abstractmethod
    async def exists_by_intent_version(self, intent_id: str, intent_version: str) -> bool: ...

    @abstractmethod
    async def search(self, filters: SearchFilters) -> List[IntentRegistryItem]: ...
