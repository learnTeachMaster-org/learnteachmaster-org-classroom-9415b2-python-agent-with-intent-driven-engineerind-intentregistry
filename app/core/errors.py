from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class IntentRegistryError(Exception):
    def __init__(self, code: str, message: str, http_status: int):
        self.code = code
        self.message = message
        self.http_status = http_status
        super().__init__(message)


class IntentValidationError(IntentRegistryError):
    def __init__(self, message: str):
        super().__init__("INTENT_VALIDATION_FAILED", message, 422)


class IntentDuplicateError(IntentRegistryError):
    def __init__(self, intent_id: str, intent_version: str):
        super().__init__(
            "INTENT_DUPLICATE",
            f"Intent '{intent_id}' version '{intent_version}' is already registered.",
            409,
        )


class IntentNotFoundError(IntentRegistryError):
    def __init__(self, registry_id: str):
        super().__init__(
            "INTENT_NOT_FOUND",
            f"Registry item '{registry_id}' not found.",
            404,
        )


class IntentStorageError(IntentRegistryError):
    def __init__(self, message: str):
        super().__init__("INTENT_REGISTRY_STORAGE_ERROR", message, 500)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(IntentRegistryError)
    async def intent_registry_error_handler(request: Request, exc: IntentRegistryError):
        return JSONResponse(
            status_code=exc.http_status,
            content={"error": {"code": exc.code, "message": exc.message}},
        )
