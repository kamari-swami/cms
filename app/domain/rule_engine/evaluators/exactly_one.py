from app.domain.models.rule import Rule
from app.domain.models.validation_context import ValidationContext
from infrastructure.test_db import package_db


class ExactlyOneEvaluator:

    async def evaluate(
        self,
        rule: Rule,
        ctx: ValidationContext,
    ) -> bool:

        rule_group = rule.scope_id
        count = sum(
            1
            for package
            in ctx.target_packages
            if package_db[package].metadata.group_id == rule_group
        )

        return count == 1