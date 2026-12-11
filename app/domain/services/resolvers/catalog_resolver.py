from collections.abc import Awaitable, Callable

from app.domain.models.plan_lifecycle import PlanLifecycleRequest
from app.domain.models.validation_context import PurchaseValidationContext
from app.domain.models.validation_result import ValidationResult
from app.domain.services.registries.plan_actions import ACTION_REGISTRY
from infrastructure.test_db import (
    device_db,
    package_db,
    sku_db,
)

__all__ = ["resolveFn"]


async def resolve(
        ctx: PurchaseValidationContext,
        data: PlanLifecycleRequest
) -> ValidationResult | None:
    """

    :param ctx:
    :param data:
    :return:
    """
    if device_profile := device_db.get(data.device_id):
        ctx.customer_id = device_profile.customer_id
        ctx.region = device_profile.region
        ctx.segment = device_profile.segment
        ctx.operator_id = device_profile.operator_id

        if packages_metadata := device_profile.packages:
            ctx.current_packages = {package.package_id for package in packages_metadata}

    if offer := sku_db.get(data.sku):
        ctx.target_packages = ACTION_REGISTRY[data.action](
            ctx.current_packages, {offer.package_id}
        )

    if ctx.current_packages == ctx.target_packages:
        return ValidationResult(approved=False, message="ALREADY EXISTS - DUPLICATE")

    for package_id in ctx.target_packages:
        gid = package_db[package_id].metadata.group_id
        ctx.participating_groups.add(gid)
    return None

resolveFn: Callable[[PurchaseValidationContext, PlanLifecycleRequest], Awaitable[ValidationResult | None]] = resolve