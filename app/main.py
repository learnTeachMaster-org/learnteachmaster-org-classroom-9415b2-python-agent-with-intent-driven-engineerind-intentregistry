from fastapi import FastAPI

from app.api.v1.intent_registry_router import router
from app.core.errors import register_exception_handlers

app = FastAPI(
    title="Intent Registry API",
    description="""
## Enterprise Intent Registry

Register, discover, and search reusable intent-driven engineering assets across stacks,
patterns, domains, and project types.

---

### Trust Lifecycle

Entries move through a four-stage trust lifecycle that signals consumer confidence:

| Status | Meaning |
|---|---|
| `draft` | Work in progress — treat with caution |
| `reviewed` | Architect approved — requires `quality.has_success_criteria=true` |
| `production_tested` | Team shipped it — requires success criteria, execution boundaries, and `last_validated_at` |
| `deprecated` | No longer recommended |

---

### Quick Start

1. **POST** `/api/v1/intent-registry/items` — register an intent file
2. **GET** `/api/v1/intent-registry/items/{registry_id}` — retrieve by ID
3. **GET** `/api/v1/intent-registry/items?domain=payments&status=production_tested` — search

> **Tip:** Use the **Try it out** button on any endpoint below to interact directly.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "Intent Registry",
            "description": "Register and discover reusable intent files.",
        },
        {
            "name": "Health",
            "description": "Service health check.",
        },
    ],
)

register_exception_handlers(app)
app.include_router(router, prefix="/api/v1/intent-registry", tags=["Intent Registry"])


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}
