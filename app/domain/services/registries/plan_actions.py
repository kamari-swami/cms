import operator
from collections.abc import Callable

from app.domain.models.plan_lifecycle import PlanAction

ACTION_REGISTRY: dict[PlanAction, Callable[[set[str], set[str]], set[str]]] = {
    PlanAction.BUY: operator.or_,
    PlanAction.CANCEL: operator.sub,
}