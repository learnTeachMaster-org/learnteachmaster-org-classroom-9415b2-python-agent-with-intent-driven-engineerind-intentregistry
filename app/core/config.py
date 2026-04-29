import os

from app.repositories.intent_registry_repository import IntentRegistryRepository

_repository: IntentRegistryRepository | None = None


def get_repository() -> IntentRegistryRepository:
    global _repository
    if _repository is None:
        repo_type = os.getenv("REPOSITORY_TYPE", "mock").lower()
        if repo_type == "mongo":
            from app.repositories.mongo_intent_registry_repository import MongoIntentRegistryRepository
            mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
            mongo_db = os.getenv("MONGO_DB", "intent_registry")
            _repository = MongoIntentRegistryRepository(mongo_uri, mongo_db)
        else:
            from app.repositories.mock_intent_registry_repository import MockIntentRegistryRepository
            _repository = MockIntentRegistryRepository()
    return _repository
