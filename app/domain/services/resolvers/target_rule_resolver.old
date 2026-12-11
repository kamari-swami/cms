from collections.abc import Awaitable, Callable, Sequence

from app.domain.models.rule import (
    EffectiveRule,
    RuleLifecycleRequest,
    RuleScope,
    RuleType,
)
from app.domain.models.validation_context import (
    RuleValidationContext,
)
from app.domain.models.validation_result import ValidationResult
from infrastructure.test_db import groups_db, operator_db, package_db, rule_db

__all__ = ["targetRuleResolverFn"]

RuleKey = tuple[RuleType, RuleScope, str] # (RuleType, ScopeType, ScopeId)


def get_groups(data: RuleLifecycleRequest) -> set[str]:
    if data.target_scope == RuleScope.PACKAGE_GROUP:
        return {data.target_scope_id}
    if data.target_scope == RuleScope.PACKAGE:
        return package_db[data.target_scope_id].metadata.parent_groups

    return set()


def effective_rules_to_keys(
    effective_rules: Sequence[EffectiveRule],
) -> set[RuleKey]:
    rules_keys: set[RuleKey] = set()
    for effective_rule in effective_rules:
        rule = rule_db[effective_rule.rule_id]
        rules_keys.add((rule.rule_type, rule.scope_type, rule.scope_id))
    return rules_keys


async def get_rules(data: RuleLifecycleRequest) -> set[RuleKey]:
    rules: set[RuleKey] = set()

    # Operator Level rules
    rules.update(
        effective_rules_to_keys(operator_db[data.operator_id].effective_rules)
    )

    # Group Level rules
    if data.target_scope in [RuleScope.PACKAGE_GROUP, RuleScope.PACKAGE]:
        for group_id in get_groups(data):
            rules.update(
                effective_rules_to_keys(groups_db[group_id].effective_rules)
            )

    # Package level rules
    if data.target_scope == RuleScope.PACKAGE:
        rules.update(
            effective_rules_to_keys(
                package_db[data.target_scope_id].effective_rules
            )
        )

    return rules


async def resolve(
        ctx: RuleValidationContext, data: RuleLifecycleRequest
    ) -> ValidationResult | None:

    ctx.discovered_rules = await get_rules(data)
    new_rule :RuleKey = (data.rule_type, data.rule_scope, data.rule_scope_id)

    if  new_rule in ctx.discovered_rules:
        return ValidationResult(approved=False, message="DUPLICATE", rule_id=",".join(new_rule))

    ctx.participating_groups = get_groups(data)
    return None

targetRuleResolverFn: Callable[[RuleValidationContext, RuleLifecycleRequest], Awaitable[ValidationResult|None]] = resolve
