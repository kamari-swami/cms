from app.domain.models.rule import RuleLifecycleRequest
from app.domain.models.validation_context import RuleValidationContext
from app.domain.models.validation_result import ValidationResult
from app.domain.protocols.ports import Pipeline


class RuleValidationService:
    """Implenment of Plan Lifecycle Request Service. Inherits Service protocol by implemnenting run method.
    Prepares ValidationContext, populate it with available data required by pipeline."""
    def __init__(self, pipeline: Pipeline):
        self.pipeline = pipeline

    async def run(self, data: RuleLifecycleRequest) -> ValidationResult:
        """
        each sku is mapped with to package/offer
        pack == offer = package
        :param data:
        :return:
        """

        ctx = RuleValidationContext(
            rule_type=data.rule_type,
            rule_scope=data.rule_scope,
            rule_scope_id=data.rule_scope_id,
            target_scope=data.target_scope,
            target_scope_id=data.target_scope_id,
            operator_id=data.operator_id,
        )
        return await self.pipeline.execute(ctx, data)
