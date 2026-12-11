from shared.exceptions.base import CmsException


# Devices
class MissingDeviceId(CmsException):
    ...
class DeviceNotActive(CmsException):
    ...
class DeviceDiabled(CmsException):
    ...