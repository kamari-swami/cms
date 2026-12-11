from app.domain.models.plan_lifecycle import (
    PlanLifecycleRequest,
)
from app.domain.models.validation_context import PurchaseValidationContext
from app.domain.models.validation_result import ValidationResult
from app.domain.protocols.ports import Pipeline


class PurchaseService:
    """Implenment of Plan Lifecycle Request Service. Inherits Service protocol by implemnenting run method.
    Prepares ValidationContext, populate it with available data required by pipeline."""
    def __init__(self, pipeline: Pipeline):
        self.pipeline = pipeline

    async def run(self, data: PlanLifecycleRequest) -> ValidationResult:
        """
        each sku is mapped with to package/offer
        pack == offer = package
        :param data:
        :return:
        """

        ctx = PurchaseValidationContext(
            action=data.action,
            device_id=data.device_id,
            sku_id=data.sku
        )
        return await self.pipeline.execute(ctx, data)
