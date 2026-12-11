from shared.exceptions.base import CmsException


# Rules
class RuleExpired(CmsException):
    ...
class InvalidRuleAttachment(CmsException):
    ...


# Management
class InvalidEndDate(CmsException):
    ...
class InvalidStartDate(CmsException):
    ...
