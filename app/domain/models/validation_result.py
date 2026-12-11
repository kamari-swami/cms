from dataclasses import dataclass, field


@dataclass(slots=True)
class ValidationResult:
    approved:   bool
    message:    str         = field(default="SUCCESS")
    rule_id:    str | None  = None
