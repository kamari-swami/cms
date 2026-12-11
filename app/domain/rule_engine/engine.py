from collections.abc import Awaitable, Callable

from app.domain.models.rule import Rule
from app.domain.models.validation_context import (
    PurchaseValidationContext,
)
from app.domain.models.validation_result import ValidationResult
from app.domain.rule_engine.rule_registry import RULE_REGISTRY
from infrastructure.test_db import rule_db

__all__ = ["evaluateFn"]

async def evaluate(ctx: PurchaseValidationContext) -> ValidationResult:
    for rule_id in ctx.discovered_rules:
        rule: Rule = rule_db[rule_id]
        evaluator = RULE_REGISTRY[rule.rule_type]
        passed = await evaluator.evaluate(rule, ctx)

        if not passed:
            return ValidationResult(
                approved=False,
                rule_id=rule_id,
                message="Rule failed",
            )

    return ValidationResult(approved=True)

evaluateFn: Callable[[PurchaseValidationContext], Awaitable[ValidationResult]] = evaluate