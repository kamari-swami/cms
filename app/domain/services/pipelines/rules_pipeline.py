from collections.abc import Awaitable, Callable

from app.domain.models.rule import RuleLifecycleRequest
from app.domain.models.validation_context import RuleValidationContext
from app.domain.models.validation_result import ValidationResult


class RuleValidationPipeline:

    def __init__(self,
                 target_resolver: Callable[
                     [RuleValidationContext, RuleLifecycleRequest],
                     Awaitable[ValidationResult | None]],
                 rule_discovery: Callable[
                     [RuleValidationContext],
                     Awaitable[None]],
                 conflict_manager: Callable[
                     [RuleValidationContext],
                     Awaitable[ValidationResult]],
                 ) -> None:
        self.target_resolver = target_resolver
        self.rule_discovery = rule_discovery
        self.conflict_manager = conflict_manager

    async def execute(self, ctx: RuleValidationContext, data: RuleLifecycleRequest) -> ValidationResult:

        if result := await self.target_resolver(ctx, data):
            return result
        await self.rule_discovery(ctx)
        return await self.conflict_manager(ctx)
