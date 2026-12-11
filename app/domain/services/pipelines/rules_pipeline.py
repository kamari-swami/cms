from collections.abc import Awaitable, Callable

from app.domain.models.rule import RuleLifecycleRequest
from app.domain.models.validation_context import RuleValidationContext
from app.domain.models.validation_result import ValidationResult


class RuleValidationPipeline:

    def __init__(self,
                 rule_discovery: Callable[
                     [RuleValidationContext],
                     Awaitable[ValidationResult | None]],
                 conflict_manager: Callable[
                     [RuleValidationContext],
                     Awaitable[ValidationResult]],
                 ) -> None:
        self.rule_discovery = rule_discovery
        self.conflict_manager = conflict_manager

    async def execute(self, ctx: RuleValidationContext, data: RuleLifecycleRequest) -> ValidationResult:

        if result := await self.rule_discovery(ctx):
            return result
        return await self.conflict_manager(ctx)
