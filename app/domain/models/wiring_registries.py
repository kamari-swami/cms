from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from app.domain.models.plan_lifecycle import PlanLifecycleRequest
from app.domain.models.validation_context import PurchaseValidationContext
from app.domain.models.validation_result import ValidationResult
from app.domain.protocols.ports import Pipeline, Service


@dataclass(
    frozen=True,
    slots=True,
)
class ServiceRegistry:
    catalog_resolver: Callable[
        [PurchaseValidationContext, PlanLifecycleRequest],
        Awaitable[ValidationResult | None]
    ]
    rule_discovery: Callable[
        [PurchaseValidationContext],
        Awaitable[None]
    ]
    rule_engine: Callable[
        [PurchaseValidationContext],
        Awaitable[ValidationResult]]
    validation_pipeline: Pipeline
    purchase_service: Service