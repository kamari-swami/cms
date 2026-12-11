from app.domain.models.rule import (
    RuleType,
)
from app.domain.rule_engine.evaluators.at_least_one import (
    AtLeastOneEvaluator,
)
from app.domain.rule_engine.evaluators.exactly_one import (
    ExactlyOneEvaluator,
)

RULE_REGISTRY = {
    RuleType.EXACTLY_ONE:   ExactlyOneEvaluator(),
    RuleType.AT_LEAST_ONE:  AtLeastOneEvaluator(),
}