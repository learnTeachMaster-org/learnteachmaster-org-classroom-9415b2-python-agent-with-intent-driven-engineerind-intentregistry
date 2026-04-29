from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class StatusEnum(str, Enum):
    draft = "draft"
    reviewed = "reviewed"
    production_tested = "production_tested"
    deprecated = "deprecated"


class MaturityLevelEnum(str, Enum):
    discovery = "discovery"
    structured = "structured"
    compiled = "compiled"
    engineered = "engineered"


class ApplicationTypeEnum(str, Enum):
    ios_app = "ios_app"
    android_app = "android_app"
    react_frontend = "react_frontend"
    rest_api = "rest_api"
    batch_job = "batch_job"
    console_app = "console_app"
    microservice = "microservice"
    event_driven_service = "event_driven_service"
    data_pipeline = "data_pipeline"
    starter_project = "starter_project"
    reference_architecture = "reference_architecture"


class SourceControlInfo(BaseModel):
    repo_url: Optional[str] = None
    branch: Optional[str] = None
    commit_hash: Optional[str] = None
    file_path: Optional[str] = None


class UsageGuidanceInfo(BaseModel):
    when_to_use: Optional[str] = None
    when_not_to_use: Optional[str] = None
    prerequisites: List[str] = Field(default_factory=list)
    expected_outputs: List[str] = Field(default_factory=list)


class QualityInfo(BaseModel):
    has_tests: bool = False
    has_success_criteria: bool = False
    has_execution_boundaries: bool = False
    confidence_score: Optional[float] = None


class CreateIntentRegistryItemRequest(BaseModel):
    intent_id: str
    name: str
    description: str
    intent_version: str
    status: StatusEnum
    maturity_level: MaturityLevelEnum
    application_type: ApplicationTypeEnum
    domain: str
    owner_team: str
    created_by: str
    intent_file_payload: Dict[str, Any]
    stack: List[str] = Field(min_length=1)
    languages: List[str] = Field(min_length=1)
    constraints: List[str] = Field(min_length=1)
    platforms: List[str] = Field(default_factory=list)
    architecture_pattern: List[str] = Field(default_factory=list)
    capability: Optional[str] = None
    starter_project: bool = False
    tags: List[str] = Field(default_factory=list)
    source_control: Optional[SourceControlInfo] = None
    usage_guidance: Optional[UsageGuidanceInfo] = None
    quality: Optional[QualityInfo] = None
    last_validated_at: Optional[datetime] = None
    deprecated_at: Optional[datetime] = None

    model_config = {"json_schema_extra": {
        "example": {
            "intent_id": "ios-weather-app-starter",
            "name": "iOS Weather App Starter",
            "description": "Starter intent for generating a SwiftUI weather application. Scaffolds a production-style iOS app with location services, a network layer, and a SwiftUI view hierarchy. Suitable for teams starting a new consumer weather feature on iOS 17+.",
            "intent_version": "2.0.0",
            "status": "draft",
            "maturity_level": "structured",
            "application_type": "ios_app",
            "domain": "weather",
            "owner_team": "architecture-team",
            "created_by": "tj.jones",
            "stack": ["ios", "swift", "swiftui"],
            "languages": ["swift"],
            "platforms": ["ios"],
            "constraints": ["ios17_plus", "location_services_required"],
            "tags": ["starter", "ios", "swiftui", "weather", "mobile"],
            "intent_file_payload": {
                "intent_version": "2.0.0",
                "goal": {"summary": "Build an iOS weather app using SwiftUI"}
            }
        }
    }}


class IntentRegistryItem(BaseModel):
    registry_id: str
    intent_id: str
    name: str
    description: str
    intent_version: str
    status: StatusEnum
    maturity_level: MaturityLevelEnum
    application_type: ApplicationTypeEnum
    domain: str
    owner_team: str
    created_by: str
    intent_file_payload: Dict[str, Any]
    stack: List[str]
    languages: List[str]
    constraints: List[str]
    platforms: List[str] = Field(default_factory=list)
    architecture_pattern: List[str] = Field(default_factory=list)
    capability: Optional[str] = None
    starter_project: bool = False
    tags: List[str] = Field(default_factory=list)
    source_control: Optional[SourceControlInfo] = None
    usage_guidance: Optional[UsageGuidanceInfo] = None
    quality: Optional[QualityInfo] = None
    created_at: datetime
    updated_at: datetime
    last_validated_at: Optional[datetime] = None
    deprecated_at: Optional[datetime] = None


IntentRegistryItemResponse = IntentRegistryItem


class IntentRegistrySearchResponse(BaseModel):
    items: List[IntentRegistryItem]
    total: int


class SearchFilters(BaseModel):
    stack: Optional[str] = None
    language: Optional[str] = None
    platform: Optional[str] = None
    application_type: Optional[str] = None
    pattern: Optional[str] = None
    domain: Optional[str] = None
    capability: Optional[str] = None
    maturity_level: Optional[str] = None
    constraints: Optional[str] = None
    owner_team: Optional[str] = None
    tags: Optional[str] = None
    created_by: Optional[str] = None
    status: Optional[str] = None
