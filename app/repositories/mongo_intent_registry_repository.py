from typing import List, Optional

from app.models.intent_registry_models import IntentRegistryItem, SearchFilters
from app.repositories.intent_registry_repository import IntentRegistryRepository


class MongoIntentRegistryRepository(IntentRegistryRepository):
    """
    MongoDB repository using motor (async).
    Enable by setting REPOSITORY_TYPE=mongo, MONGO_URI, and MONGO_DB env vars.
    """

    def __init__(self, mongo_uri: str, db_name: str):
        try:
            import motor.motor_asyncio
        except ImportError:
            raise RuntimeError("motor is required for MongoDB support: pip install motor")
        client = motor.motor_asyncio.AsyncIOMotorClient(mongo_uri)
        self._collection = client[db_name]["intent_registry_items"]

    async def save(self, item: IntentRegistryItem) -> IntentRegistryItem:
        doc = item.model_dump(mode="json")
        await self._collection.replace_one(
            {"registry_id": item.registry_id}, doc, upsert=True
        )
        return item

    async def get_by_id(self, registry_id: str) -> Optional[IntentRegistryItem]:
        doc = await self._collection.find_one({"registry_id": registry_id}, {"_id": 0})
        if not doc:
            return None
        return IntentRegistryItem(**doc)

    async def exists_by_intent_version(self, intent_id: str, intent_version: str) -> bool:
        doc = await self._collection.find_one(
            {"intent_id": intent_id, "intent_version": intent_version}
        )
        return doc is not None

    async def search(self, filters: SearchFilters) -> List[IntentRegistryItem]:
        query: dict = {}
        if filters.stack:
            query["stack"] = filters.stack.lower()
        if filters.language:
            query["languages"] = filters.language.lower()
        if filters.platform:
            query["platforms"] = filters.platform.lower()
        if filters.application_type:
            query["application_type"] = filters.application_type.lower()
        if filters.pattern:
            query["architecture_pattern"] = filters.pattern.lower()
        if filters.domain:
            query["domain"] = filters.domain.lower()
        if filters.capability:
            query["capability"] = filters.capability.lower()
        if filters.maturity_level:
            query["maturity_level"] = filters.maturity_level.lower()
        if filters.constraints:
            query["constraints"] = filters.constraints.lower()
        if filters.owner_team:
            query["owner_team"] = filters.owner_team.lower()
        if filters.tags:
            query["tags"] = filters.tags.lower()
        if filters.created_by:
            query["created_by"] = filters.created_by.lower()
        if filters.status:
            query["status"] = filters.status.lower()

        cursor = self._collection.find(query, {"_id": 0})
        docs = await cursor.to_list(length=1000)
        return [IntentRegistryItem(**doc) for doc in docs]
