from dataclasses import dataclass, field

from app.domain.models.rule import EffectiveRule


@dataclass(slots=True)
class PackageMetadata:
    package_id: str
    start_date: str
    end_date: str
    operator_id: str
    parent_groups: set[str] = field(default_factory=set)
    package_name: str = field(default_factory=str)

@dataclass(slots=True)
class Package:
    metadata: PackageMetadata
    effective_rules: list[EffectiveRule] = field(default_factory=list)



@dataclass(slots=True)
class PackageGroup:
    group_id: str
    group_name: str
    operator_id: str
    members: set[str] = field(default_factory=set)
    effective_rules: list[EffectiveRule] = field(default_factory=list)

@dataclass(slots=True)
class DrmEntitlement:
    start_date: str
    end_date:   str
    vcas_entitlement_id: str


@dataclass(slots=True)
class Offer:
    start_date: str
    end_date:   str
    package_id: str
    operator_id: str
    package_name: str = field(default_factory=str)
    rules: set = field(default_factory=set)

@dataclass(slots=True)
class DeviceProfile:
    region: str
    segment:   str
    customer_id: str
    operator_id: str
    packages: list[PackageMetadata] = field(default_factory=list)


@dataclass(slots=True)
class CustomerProfile:
    device_ids: set[str]
    operator_id: str
    rmn:str
    email: str
    first_name: str
    last_name: str
    age: str
    gender: str
    address: str
    pincode: str
    state: str
    country: str

@dataclass(slots=True)
class Operator:
    operator_id: str
    operator_type: str
    operator_name:str
    effective_rules: list[EffectiveRule] = field(default_factory=list)