from dataclasses import dataclass, field
from enum import Enum

from app.domain.models.base import LifecycleRequest


class PlanAction(str, Enum):
    BUY     = "BUY"
    CANCEL  = "CANCEL"


@dataclass(slots=True)
class PlanLifecycleRequest(LifecycleRequest):
    device_id:      str
    sku:            str
    action:         PlanAction = field(default=PlanAction.BUY)




