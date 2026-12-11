from app.domain.models.db_datasets import (
    CustomerProfile,
    DeviceProfile,
    DrmEntitlement,
    Offer,
    Operator,
    Package,
    PackageGroup,
    PackageMetadata,
)
from app.domain.models.rule import (
    EffectiveRule,
    Rule,
    RuleAttachment,
    RuleMetadata,
    RuleScope,
    RuleType,
)

"""
+--------------------+

|    customer_db     |
| (PK: customer_id)  |
+--------------------+
          |
          | 1:N (customer_id)
          v
+--------------------+    1:N (device_id)    +--------------------+

|     device_db      | --------------------> |  entitlements_db   |
|  (PK: device_id)   |                       | (PK: device_id,    |
+--------------------+                       |      package_id)   |
          |                                  +--------------------+
          | M:N (operator_id)
          v
+--------------------+    1:1 (offer_id)     +--------------------+

|     offers_db      | --------------------> | drm_entitlements_db|
| (PK: sku, offer_id)|                       |  (PK: offer_id)    |
+--------------------+                       +--------------------+
"""


customer_db = {
    "customer_id-1": CustomerProfile(
        device_ids={"device_1", "device_2", "device_3"},
        operator_id="op-1",
        rmn="mobile-1",
        email="email_1",
        first_name="name",
        last_name="last_name",
        age="age",
        gender="gender",
        address="address",
        pincode="pincode",
        state="state",
        country="country",
    )
}

device_db = {
    "device_id-1": DeviceProfile(
        region="region-1",
        segment="segment-1",
        customer_id="customer_id-1",
        operator_id="op-1",
        packages=[
            PackageMetadata(
                start_date="",
                end_date="",
                parent_groups={"BASEPACKS"},
                package_id="base_pack-1",
                operator_id="op-1",
            ),
        ],
    ),
    "device_id-2": DeviceProfile(
        region="region-2",
        segment="segment-2",
        customer_id="customer_id-1",
        operator_id="op-2",
        packages=[
            PackageMetadata(
                start_date="",
                end_date="",
                parent_groups={"BASEPACKS"},
                package_id="base_pack-1",
                operator_id="op-1",
            ),
        ],
    ),
    "device_id-3": DeviceProfile(
        region="region-3",
        segment="segment-3",
        customer_id="customer_id-1",
        operator_id="op-3",
        packages=[
            PackageMetadata(
                start_date="",
                end_date="",
                parent_groups={"SPORTSPACK"},
                package_id="sport_pack-1",
                operator_id="op-1",
            )
        ],
    ),
}

package_db = {
    "base_pack-1": Package(
        metadata=PackageMetadata(
            start_date="",
            end_date="",
            parent_groups={"BASEPACKS"},
            package_id="base_pack-1",
            operator_id="op-1"
        ),
        effective_rules=[],
    ),
    "sport_pack-1": Package(
        metadata=PackageMetadata(
            start_date="",
            end_date="",
            parent_groups={"SPORTSPACK"},
            package_id="sport_pack-1",
            operator_id="op-1"
        ),
        effective_rules=[],
    ),
    "sport_pack-2": Package(
        metadata=PackageMetadata(
            start_date="",
            end_date="",
            parent_groups={"SPORTSPACK"},
            package_id="sport_pack-2",
            operator_id="op-1"
        ),
        effective_rules=[],
    ),
    "sport_pack-3": Package(
        metadata=PackageMetadata(
            start_date="",
            end_date="",
            parent_groups={"SPORTSPACK"},
            package_id="sport_pack-3",
            operator_id="op-1"
        ),
        effective_rules=[],
    ),
}

groups_db = {
    "BASEPACKS": PackageGroup(
        group_id="BASEPACK",
        group_name="BASE PACKAGES",
        operator_id="op-1",
        members={"base_pack-1"},
        effective_rules=[
            EffectiveRule(
                start_date="", end_date="", rule_id="g-r1", attachment_id="attach-123"
            ),
        ],
    ),
    "SPORTSPACK": PackageGroup(
        group_id="SPORTSPACK",
        group_name="SPORT PACKAGES",
        operator_id="op-1",
        members={"sport_pack-1", "sport_pack-2", "sport_pack-3"},
        effective_rules=[
            EffectiveRule(
                start_date="", end_date="", rule_id="g-r2", attachment_id="attach-456"
            ),
        ],
    ),
}

rule_db = {
    "g-r1": Rule(
        metadata=RuleMetadata(
            start_date="",
            end_date="",
            rule_id="g-r1",
            rule_name="ONLY_ONE_BASEPACK_ALLOWED",
            rule_description="Only one base package allowed",
            operator_id="op-1",
        ),
        rule_type=RuleType.EXACTLY_ONE,
        scope_type=RuleScope.PACKAGE_GROUP,
        scope_id="BASEPACKS",
    ),
    "g-r2": Rule(
        metadata=RuleMetadata(
            start_date="",
            end_date="",
            rule_id="g-r2",
            rule_name="SPORTSPACK_NEEDS_ATLEAST_ONE_BASEPACK",
            rule_description="Needs atleast one base package",
            operator_id="op-1",
        ),
        rule_type=RuleType.AT_LEAST_ONE,
        scope_type=RuleScope.PACKAGE_GROUP,
        scope_id="BASEPACKS",
    ),
}

rule_attachments_db = {
    "attach-123": RuleAttachment(
        target_scope=RuleScope.PACKAGE_GROUP,
        target_scope_id="BASEPACKS",
        rule_id="g-r1",
        start_date="",
        end_date="",
        operator_id="op-1",
    ),
    "attach-456": RuleAttachment(
        target_scope=RuleScope.PACKAGE_GROUP,
        target_scope_id="SPORTSPACK",
        rule_id="g-r2",
        start_date="",
        end_date="",
        operator_id="op-1",
    ),
}

sku_db = {
    "sku-1": Offer(start_date="",end_date="", package_id="base_pack-1", operator_id="op-1"),
    "sku-2": Offer(start_date="",end_date="", package_id="sport_pack-1", operator_id="op-1"),
    "sku-3": Offer(start_date="",end_date="",package_id="sport_pack-2", operator_id="op-1"),
}

operator_db = {
    "op-1": Operator(
        operator_id="op-1",
        operator_name="Operator",
        operator_type="OperatorType",
        effective_rules=[]
    ),
}

drm_entitlements_db = {
    "base_pack-1": DrmEntitlement(
    start_date="",
    end_date="",
    vcas_entitlement_id="drm_entitlement_id-1",
    )
}
