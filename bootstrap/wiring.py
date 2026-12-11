
from app.domain.models.wiring_registries import ServiceRegistry
from app.domain.rule_engine.engine import evaluateFn
from app.domain.services.discovery.rule_discovery import discoverFn
from app.domain.services.lifecycle.plan_lifecycle import (
    PurchaseService,
)
from app.domain.services.pipelines.purchase_pipeline import (
    PurchaseValidationPipeline,
)
from app.domain.services.resolvers.catalog_resolver import resolveFn


def build_services() -> ServiceRegistry:
    resolver = resolveFn
    discovery = discoverFn
    engine = evaluateFn
    pipeline = PurchaseValidationPipeline(
        catalog_resolver=resolver,
        rule_discovery=discovery,
        rule_engine=engine,
    )
    purchase = PurchaseService(
        pipeline=pipeline,
    )
    return ServiceRegistry(
        catalog_resolver=resolver,
        rule_discovery=discovery,
        rule_engine=engine,
        validation_pipeline=pipeline,
        purchase_service=purchase,
    )