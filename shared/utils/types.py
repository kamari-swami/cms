from logging import FileHandler
from typing import TypeVar
#from shared.logs_module.logger import MyLogger


LoggerTypesT = TypeVar("LoggerTypesT", bound=FileHandler)
MyLoggerT = TypeVar("MyLoggerT", bound="MyLogger")

