"""
    A class for managing workflow-related loggers and providing
     functionality to initialize, configure, and retrieve loggers.
"""
import io
import typing
# pylint: disable=import-error
# pylint: disable=broad-except
# pylint: disable=import-outside-toplevel
# pylint: disable=global-statement
# type: ignore[dict-item]
# pylint: disable=no-member
from pathlib import PosixPath
import logging
import threading
from logging import Logger, FileHandler
from logging.handlers import WatchedFileHandler
from typing import Optional, Sequence, Union, Any
from litestar.logging import LoggingConfig
from shared.utils.types import LoggerTypesT, MyLoggerT



class MyLogger:
    """
    A class for managing workflow-related loggers and providing
     functionality to initialize, configure, and retrieve loggers.
    @class MyLogger
    @cvar logger: Store root logger instance
    @cvar instance: Singleton instance of the class
    @cvar _lock: threading.Lock for MyLogger class
    @cvar file_handlers: Sequence of FileHandlers (or anyother type)
    @cvar log_level: Logging level as read from cms.ini file
    @cvar logging_config: LoggingConfig for inbuilt async logging in Litestar() instance
    """

    _lock: threading.Lock                       = threading.Lock()
    logging_config: Optional[LoggingConfig]     = None
    instance: typing.ClassVar[typing.Self] = None
    logger: Logger
    log_level: Optional[Union[str, int]]        = None
    log_file: Optional[Union[str, PosixPath]]   = None
    net_loc: Optional[str]                      = ''
    file_handlers: typing.ClassVar[Sequence[LoggerTypesT]] = ()


    def __new__(cls, net_lock: Optional[str]) -> typing.Self:
        if not cls.instance:
            with cls._lock:
                cls.instance = super().__new__(cls)
        if net_lock:
            cls.net_loc = net_lock
        return cls.instance


    @classmethod
    def init_wf_logger(
            cls,
            log_file: Union[str, PosixPath],
            level: str|int,
            net_loc: Optional[str] = None
    ) -> Optional[Logger]:
        """
        @param log_file: Path of the file where logs will be written.
        @param level: Logging level, can be one of CRITICAL, ERROR, WARNING, INFO, DEBUG, or TRACE.
        @param net_loc: Network location (<host>:<port>) of the adaptor
        @return: A tuple containing the initialized logger and its associated file handler.

        """
        cls.log_file = log_file
        cls.log_level = level
        if net_loc:
            cls.net_loc = net_loc
        level_num = 5
        level_name = "TRACE"
        method_name = level_name.lower()

        def log_for_level(self: Logger, message: str, *args: Any, **kwargs: Any) -> None:
            if self.isEnabledFor(level_num):
                self._log(level_num, message, args, **kwargs) # pylint: disable=protected-access

        def log_to_root(message: str, *args: Any, **kwargs: Any) -> None:
            logging.log(level_num, message, *args, **kwargs)

        logging.addLevelName(level_num, level_name)
        setattr(logging, level_name, level_num)
        setattr(logging.getLoggerClass(), method_name, log_for_level)
        setattr(logging, method_name, log_to_root)

        cls.logger = logging.getLogger()
        cls.logger.handlers.clear()
        cls.logger.propagate = False
        logging.raiseExceptions = True

        cls.file_handlers = cls.get_log_handler()
        for file_handler in cls.file_handlers:
            file_handler.setFormatter(cls.get_log_format(cls.net_loc))
            cls.logger.addHandler(file_handler)

        return cls.logger


    @classmethod
    def get_log_format(cls, net_loc: Optional[str] = None) -> logging.Formatter:
        """Returns logging.Formatter instance"""
        return logging.Formatter(
            fmt="%(process)d %(levelname)s %(asctime)s %(net_loc)s %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
            defaults={"net_loc": net_loc if net_loc else cls.net_loc}
        )


    @classmethod
    def get_log_handler(
            cls,
            net_loc: Optional[str] = None
    ) -> list[Union[WatchedFileHandler, FileHandler]]:
        """
        create log handlers - currently, WatchedFileHanlder only
        and return sequence of all created handlers
        :param net_loc: Network location to be used in logging
        :return:
        """
        # WatchedFileHandler(filename=cls.log_file, mode="a")
        log_file_handler = WatchedFileHandler(filename=cls.log_file, mode="a")

        levels = {
            "CIRITCAL": logging.CRITICAL,
            "ERROR":  logging.ERROR,  # 40
            "WARNING": logging.WARNING,
            "DEBUG": logging.DEBUG,
            "TRACE": logging.TRACE, # type: ignore
            "INFO": logging.INFO, # 20
        }
        _level = levels.get(cls.log_level, 'INFO')

        cls.logger.setLevel(_level)  # type: ignore
        log_file_handler.set_name("WFHandler")
        log_file_handler.setLevel(_level)  # type: ignore
        log_file_handler.setFormatter(cls.get_log_format(net_loc))

        return [log_file_handler]


    @classmethod
    def set_logging_level(cls, level: Optional[Union[str, int]] = None):
        """
        Dynamically adjusts logging thresholds globally at runtime.
        """
        if level:
            cls.log_level = level.upper()

        if not cls.log_level:
            cls.log_level = "INFO"
        numeric_level = getattr(logging, cls.log_level.upper(), logging.INFO)
        if cls.logger:
            cls.logger.setLevel(numeric_level)

        # Loops through and safely scales active handlers configured by the listener thread
        if cls.logger and cls.logger.handlers:
            for handler in cls.logger.handlers:
                handler.setLevel(numeric_level)

                # Check if this is Litestar's async QueueListener wrapper
                # and dynamically update the file writer target inside the thread context
                if hasattr(handler, "listener") and hasattr(handler.listener, "handlers"):
                    for sub_handler in handler.listener.handlers:
                        sub_handler.setLevel(numeric_level)
                        # Secure a runtime pointer back to the actual live file handler
                        if isinstance(sub_handler, logging.handlers.WatchedFileHandler):
                            cls.logger_file_handlers = sub_handler


    @classmethod
    def get_wf_logger(cls) -> Optional[Logger]:
        """
        @return: The root logger instance.
        """
        return cls.logger


    @classmethod
    def set_logging_config(cls, net_lock: Optional[str] = None) -> LoggingConfig:
        """Makes LoggingConfig for litestar logging"""
        if net_lock:
            cls.net_loc = net_lock
        # remove existing WatchedFileHandler from root logger so that
        # it can be attached to 'queue_listner' handler
        file_handlers = cls.swap_to_async_queue()

        # create new handlers if handlers are None
        if not all(
                isinstance(f_handler, LoggerTypesT.__bound__)
                for f_handler in file_handlers
        ):
            file_handlers = cls.get_log_handler(net_lock)
        else:
            # refresh the logging format (with netlock) on exiting WatchedFileHandlers
            for f_handler in file_handlers:
                f_handler.setFormatter(cls.get_log_format(net_lock))

        cls.logging_config = LoggingConfig(
            # Route root logs instantly to the memory queue
            root={"level": cls.log_level, "handlers": ["queue_listener"]},
            loggers={
                "litestar": {"level": "ERROR"},  # Discards verbose framework routing noise
            },
            handlers={
                # Litestar handles the Queue Listener background loop automatically
                "queue_listener": {
                    "class": "litestar.logging.standard.QueueListenerHandler",
                    "handlers": file_handlers,
                }
            },
            formatters={
                "standard": {
                    # Timestamp generated at the microsecond the log enters the queue
                    "format": "%(process)d %(levelname)s %(asctime)s %(net_loc)s %(message)s",
                    "datefmt": "%Y-%m-%dT%H:%M:%S",
                    "defaults": {"net_loc": getattr(cls, "net_loc")}
                }
            },
            log_exceptions="always",
        )
        return cls.logging_config

    @classmethod
    def swap_to_async_queue(cls) -> Sequence[LoggerTypesT]:
        """
        When Litestar requests for LoggingConfig, it calls this function. We remove the
        direct file handler from the root logger so Litestar's QueueListenerHandler
        can take ownership of it and process logs asynchronously.
        """
        for handler in cls.file_handlers:
            cls.logger.removeHandler(handler)
        return cls.file_handlers
