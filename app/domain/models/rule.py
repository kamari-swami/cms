from dataclasses import dataclass
from enum import Enum

from app.domain.models.base import LifecycleRequest


class RuleType(str, Enum):
    EXACTLY_ONE     = "EXACTLY_ONE"
    AT_LEAST_ONE    = "AT_LEAST_ONE"
    AT_MOST_ONE     = "AT_MOST_ONE"
    HAS_GROUP       = "HAS_GROUP"
    HAS_PACKAGE     = "HAS_PACKAGE"
    EXCLUSION       = "EXCLUSION"
    ELIGIBILITY     = "ELIGIBILITY"


class RuleScope(str, Enum):
    PACKAGE         = "PACKAGE"
    PACKAGE_GROUP   = "PACKAGE_GROUP"
    OPERATOR        = "OPERATOR"


@dataclass
class RuleMetadata:
    start_date: str
    end_date: str
    rule_name:str
    rule_description: str
    rule_id: str
    operator_id: str


@dataclass(slots=True)
class EffectiveRule:
    start_date: str
    end_date: str
    rule_id: str
    attachment_id: str


@dataclass(slots=True)
class Rule:
    metadata: RuleMetadata
    rule_type: RuleType
    scope_type: RuleScope
    scope_id: str


@dataclass(slots=True)
class RuleAttachment:
    target_scope: RuleScope
    target_scope_id: str
    rule_id: str
    start_date: str
    end_date: str
    operator_id: str


@dataclass(slots=True)
class RuleLifecycleRequest(LifecycleRequest):
    rule_type: RuleType
    rule_scope: RuleScope
    rule_scope_id: str
    target_scope: RuleScope
    target_scope_id: str
    operator_id: str