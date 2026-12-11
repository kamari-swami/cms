from collections.abc import Awaitable, Callable, Sequence

from app.domain.models.plan_lifecycle import PlanLifecycleRequest
from app.domain.models.rule import (
    EffectiveRule,
    RuleLifecycleRequest,
    RuleScope,
    RuleType,
)
from app.domain.models.validation_context import (
    PurchaseValidationContext,
    RuleValidationContext,
)
from app.domain.models.validation_result import ValidationResult
from infrastructure.test_db import groups_db, operator_db, package_db, rule_db

__all__ = ["discoverFn"]

RuleKey = tuple[RuleType, RuleScope, str] # (RuleType, ScopeType, ScopeId)


def get_group_ids(ctx: RuleValidationContext | PurchaseValidationContext) -> set[str]:
    """
    
    :param ctx: ValidationContext
    :return: set[group_id] 
    """
    if isinstance(ctx, RuleValidationContext):
        if ctx.target_scope == RuleScope.PACKAGE_GROUP:
            return {ctx.target_scope_id}
        if ctx.target_scope == RuleScope.PACKAGE:
            return package_db[ctx.target_scope_id].metadata.parent_groups

    return ctx.participating_groups


def get_package_ids(ctx: RuleValidationContext | PurchaseValidationContext) -> set[str]:
    if isinstance(ctx, RuleValidationContext):
        return {ctx.target_scope_id} if ctx.target_scope == RuleScope.PACKAGE else set()
    return ctx.target_packages


def effective_rules_to_keys(effective_rules: Sequence[EffectiveRule]) -> set[RuleKey]:
    rules_keys: set[RuleKey] = set()
    for effective_rule in effective_rules:
        rule = rule_db[effective_rule.rule_id]
        rules_keys.add((rule.rule_type, rule.scope_type, rule.scope_id))
    return rules_keys


async def get_rules(ctx: RuleValidationContext | PurchaseValidationContext) -> set[RuleKey]:
    rules: set[RuleKey] = set()

    # Operator Level rules
    rules.update(
        effective_rules_to_keys(operator_db[ctx.operator_id].effective_rules)
    )

    # Group Level rules
    for group_id in get_group_ids(ctx):
        rules.update(
            effective_rules_to_keys(groups_db[group_id].effective_rules)
        )

    # Package level rules
    for pack_id in get_package_ids(ctx):
        rules.update(
            effective_rules_to_keys(package_db[pack_id].effective_rules)
        )

    return rules


async def discover(
        ctx: PurchaseValidationContext | RuleValidationContext,
) -> ValidationResult | None:
    # TBD insert check for start/end dates
    # Operator Level rules
    ctx.discovered_rules = await get_rules(ctx)

    if isinstance(ctx, RuleValidationContext):
        # check if duplicate rule is being added
        new_rule: RuleKey = (ctx.rule_type, ctx.rule_scope, ctx.rule_scope_id)
        if new_rule in ctx.discovered_rules:
            return ValidationResult(
                approved=False, message="DUPLICATE", rule_id=",".join(new_rule)
            )
        ctx.participating_groups = get_group_ids(ctx)
    return None

discoverFn: Callable[
    [PurchaseValidationContext | RuleValidationContext],
    Awaitable[ValidationResult | None]
] = discover