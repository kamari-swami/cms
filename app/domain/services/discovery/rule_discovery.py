from collections.abc import Awaitable, Callable

from app.domain.models.validation_context import PurchaseValidationContext
from infrastructure.test_db import groups_db, operator_db, package_db

__all__ = ["discoverFn"]

extract_rules = lambda db, _ids: [rule.rule_id for _id in _ids for rule in db[_id].rules]

async def discover(ctx: PurchaseValidationContext) -> None:
    # TBD insert check for start/end dates
    # Operator Level rules
    if ctx.operator_id in operator_db:
        ctx.discovered_rules.update(extract_rules(operator_db, [ctx.operator_id]))

    # Group level rules
    if g_ids := ctx.participating_groups:
        ctx.discovered_rules.update(extract_rules(groups_db, g_ids))

    # Package level rules
    if p_ids := ctx.target_packages:
        ctx.discovered_rules.update(extract_rules(package_db, p_ids))

discoverFn: Callable[[PurchaseValidationContext], Awaitable[None]] = discover