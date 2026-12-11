from shared.exceptions.base import CmsException


# Sku
class MissingSkuID(CmsException):
    ...
class PackageMappingNotFound(CmsException):
    ...