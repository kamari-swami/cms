from dataclasses import dataclass, field

from app.domain.models.base import ValidationContext
from app.domain.models.rule import RuleScope, RuleType


@dataclass(slots=True)
class PurchaseValidationContext(ValidationContext):
    action:                 str
    device_id:              str
    sku_id: str
    customer_id:            str | None = None
    operator_id:            str | None  = None
    region:                 str | None  = None
    segment:                str | None  = None
    current_packages:       set[str]    = field(default_factory=set)
    target_packages:        set[str]    = field(default_factory=set)
    participating_groups:   set[str]    = field(default_factory=set)
    discovered_rules:       set[tuple[RuleType, RuleScope, str]]  = field(default_factory=set)


@dataclass(slots=True)
class RuleValidationContext(ValidationContext):
    rule_type: RuleType
    rule_scope: RuleScope
    rule_scope_id: str
    target_scope: RuleScope
    target_scope_id: str
    operator_id: str
    discovered_rules: set[tuple[RuleType, RuleScope, str]] = field(default_factory=set)
    participating_groups: set[str] = field(default_factory=set)
    target_rules: set[str] = field(default_factory=set)
