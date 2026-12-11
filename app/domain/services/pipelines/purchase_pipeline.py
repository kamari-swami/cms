from collections.abc import Awaitable, Callable

from app.domain.models.plan_lifecycle import PlanLifecycleRequest
from app.domain.models.validation_context import PurchaseValidationContext
from app.domain.models.validation_result import ValidationResult


class PurchaseValidationPipeline:
    """Coordinate context resolution, rule discovery, and rule evaluation.
    Implements Pipeline protocol
    --> Resolves resolvers data into ``ctx``
    --> Discovers applicable rules (Group or Package and Operator level)
    --> Runs rule engine to evaluate context and return SUCCESS or FAILURE (PlanLifeCycleResponse)"""

    def __init__(self,
                 catalog_resolver: Callable[
                     [PurchaseValidationContext, PlanLifecycleRequest],
                     Awaitable[ValidationResult | None]],
                 rule_discovery: Callable[
                     [PurchaseValidationContext],
                     Awaitable[ValidationResult | None]],
                 rule_engine: Callable[
                     [PurchaseValidationContext],
                     Awaitable[ValidationResult]],
                 ) -> None:
        self.catalog_resolver = catalog_resolver
        self.rule_discovery = rule_discovery
        self.rule_engine = rule_engine

    async def execute(self, ctx: PurchaseValidationContext, data: PlanLifecycleRequest) -> ValidationResult:
        """Prepare and evaluate the discovery context.

        Resolves resolvers data into ``ctx``, discovers applicable rules and
        stores them on ``ctx.discovered_rules``, then evaluates the context.

        Args:
            ctx: Validation context to enrich and evaluate.

        Returns:
            The result returned by the rule engine.
            :param ctx:
            :param data:
        """
        if result := await self.catalog_resolver(ctx, data):
            return result
        if result := await self.rule_discovery(ctx):
            return result
        return await self.rule_engine(ctx)
