__author__ = """Kamari S. Swami"""
__doc__ = """Module for validating and loading of cms.ini file"""

import configparser
import ipaddress
import os
import sys
from pathlib import Path
from urllib.parse import urlparse
# pylint: disable=import-error
from shared.logs_module.logger import MyLogger

ini_schema = {
    "DEFAULT": [],
    "adaptor.database": [
        "host",  # ip format discovery
        "port",  # int discovery
        "pools",  # int discovery
        "password",  # length (>0) discovery
        "user",  # length (>0) discovery
        "name",  # length (>0) discovery
    ],
    "adaptor.cache": [
        "host",  # ip discovery
        "port",  # int discovery
        "age",  # int discovery
        "pools",  # int discovery
        "wait_timeout",  # int discovery
        "max_connections",  # int discovery
        "hard_refresh",  # bool discovery
        "password",
    ],
    "adaptor.general": [
        "ip",  # ip discovery
        "port",  # int discovery
        "workers", # int discovery
        "id", # int discovery
    ],
    "adaptor.logging": [
        "log_directory",  # path discovery
        "logging_level",  # path discovery
    ],
    "adaptor.sms": [
        "env",  # enum discovery
        "url_prod",  # url discovery
        "url_preprod",  # url discovery
        "url_test",  # url discovery
        "proxy_url",
    ],
    "adaptor.jiopay.ack": [
        "env",  # enum discovery
        "url_preprod",  # url discovery
        "url_prod",  # url discovery
        "url_test",  # url discovery
        "proxy_url",
    ],
    "adaptor.jiopay.token": [
        "env",  # enum discovery
        "url_prod",  # url discovery
        "url_preprod",  # url discovery
        "url_test",  # url discovery
        "proxy_url",
    ],
    "adaptor.http_conn": [
        "num_pools",  # int discovery
        "keepalive",  # int discovery
        "timeout",  # int discovery
        "retries",  # int discovery
    ],
    "adaptor.async_http_pool": [
        "max_connections",  # int discovery
        "max_keepalive_connections",  # int discovery
        "keepalive_expiry",  # int discovery
        "failure_threshold",
        "failure_window", # int discovery
        "pool_recycing", # enum discovery
    ],
    "adaptor.mem_cache": [
        "timeout",  # int discovery
        "ip",
        "port"
    ],
    "adaptor.object_cache": [
        "obj_cache_url",  # url discovery
        "allowed_ips",  # ip discovery
        "proxy_url",  # url discovery
    ],
}


class ConfigManager:
    """Loads cms.ini file, checks for valid fields, and initialized adaptor.log file"""

    config: configparser.ConfigParser

    def __init__(self) -> None:
        ConfigManager.config = config = configparser.ConfigParser()
        self.my_logger = None
        self.host = "[::]"
        self.port = "8000"
        self.log_file = ''
        self.net_lock = lambda : f"{self.host}:{self.port}"
        try:
            ini_dir = Path(__file__).parents[2]  # two levels up at root level
            ini_path = Path.joinpath(ini_dir, "cms.ini")
            config.read(ini_path)
            assert set(config.sections()) == set(
                list(ini_schema.keys())[1:]
            ), "Missing section in cms.ini"

            for section in config:
                for option in ini_schema[section]:
                    if section in [
                        "adaptor.database",
                        "adaptor.cache",
                        "adaptor.general",
                        "adaptor.http_conn",
                        "adaptor.async_http_pool",
                        "adaptor.mem_cache",
                    ]:
                        value = config.get(section=section, option=option)
                        if option in ["host", "ip"]:
                            ipaddress.ip_network(value)
                            if section == "adaptor.general" and option == "ip":
                                self.host = value
                        if option in [
                            "port",
                            "workers",
                            "pools",
                            "age",
                            "wait_timeout",
                            "max_connections",
                            "keepalive",
                            "timeout",
                            "retries",
                            "num_pools",
                            "id",
                            "max_connections",
                            "max_keepalive_connections",
                            "keepalive_expiry",
                            "failure_threshold",
                        ]:
                            assert (
                                value.isdigit() and int(value) > 0
                            ), f"Invalid value [{section}].{option}"
                            if section == "adaptor.general" and option == "port":
                                self.port = value
                        if option in ["password", "user", "name"]:
                            assert (
                                value is not None and len(value) > 0
                            ), f"[{section}].{option} can not none/blank"
                        if option in ["hard_refresh"]:
                            assert value.lower() in [
                                "yes",
                                "no",
                                "on",
                                "off",
                                "true",
                                "false",
                                "1",
                                "0",
                            ], (
                                f"Invalid value [{section}].{option}. "
                                f"Valid values (yes/no/on/off/true/false/1/0)"
                            )
                    if section in ["adaptor.logging"]:
                        value = config.get(section=section, option=option)
                        if option in ["log_directory"]:
                            head_tail = os.path.split(value)
                            assert head_tail[1] == "cms.log", (
                                f"Invalid log filename '{head_tail[1]}', "
                                f"valid value 'cms.log'"
                            )
                            if head_tail[0] and not os.path.isdir(head_tail[0]):
                                # directory path provided but don't exist
                                os.makedirs(head_tail[0])
                                assert os.path.isdir(head_tail[0]) is True, (
                                    f"Error while creating "
                                    f"directory: {os.path.isdir(head_tail[0])}"
                                )
                            if not head_tail[0]:
                                value = Path.joinpath(ini_dir, value)

                            with open(value, "a", encoding="utf-8") as __f:
                                # create file in append mode - does not overwrite existing data
                                assert os.path.exists(value), (
                                    f"Exception while creating "
                                    f"log file: {os.path.exists(value)}"
                                )
                                assert os.access(value, os.W_OK), (
                                    f"Exception while creating "
                                    f"log file:: {os.access(value, os.W_OK)}"
                                )
                                assert os.path.isfile(value), (
                                    f"Exception while creating "
                                    f"log file::: {os.path.isfile(value)}"
                                )
                            self.log_file = value
                        if option in ["logging_level"]:
                            assert value in [
                                "INFO",
                                "DEBUG",
                                "ERROR",
                                "CRITICAL",
                                "WARNING",
                                "TRACE",
                            ], (
                                f"[{section}].{option} "
                                f"valid values: "
                                f"INFO, "
                                f"DEBUG, "
                                f"ERROR, "
                                f"CRITICAL, "
                                f"WARNING, "
                                f"TRACE"
                            )
                            assert self.log_file is not None, (
                                "Incorrect sequence of [adaptor.logging] section,"
                                " 'log_directory' should preceed 'log_level'"
                            )
                            self.my_logger = MyLogger(self.net_lock())
                            logger = self.my_logger.init_wf_logger(
                                log_file=self.log_file, level=value
                            )
                            logger.info(
                                "Initialized logging (name=%s, level=(%s, %s), "
                                "type=%s), reading configuration file "
                                "on pid: %s, parent_pid: %s",
                                logger.name, logger.level, value,
                                [handle.get_name() for handle in logger.handlers],
                                os.getpid(), os.getppid()
                            )
                    if section in [
                        "adaptor.sms",
                        "adaptor.jiopay.ack",
                        "adaptor.jiopay.token",
                        "adaptor.object_cache",
                        "adaptor.async_http_pool",
                    ]:
                        value = config.get(section=section, option=option)
                        if option in ["env"]:
                            assert value.lower() in ["prod", "test", "preprod"], (
                                f"Invalid value [{section}].{option}. "
                                f"Valid value: ['prod', 'test', 'preprod']"
                            )
                        elif option in ["pool_recycing"]:
                            assert value.upper() in ["ON", "OFF"], (
                                f"Invalid value [{section}].{option}. "
                                f"Valid value: ['ON', 'OFF']"
                            )
                        elif option in ["proxy_url"]:
                            if value:
                                result = urlparse(value)
                                result = all([result.scheme, result.netloc])
                                assert (
                                    result is True
                                ), f"Invalid url [{section}].{option}"
                        elif option in ["allowed_ips"]:
                            allowed_ips = value.split(",")
                            for ip in allowed_ips:
                                ipaddress.ip_network(ip.strip())
                        elif 'url' in option and option != 'proxy_url':
                            result = urlparse(value)
                            result = all([result.scheme, result.netloc])
                            assert result is True, f"Invalid url [{section}].{option}"

        except AssertionError as ae:
            sys.exit(ae.args[0])
        except configparser.NoOptionError as ne:
            sys.exit(ne.message)
        except ValueError as ve:
            sys.exit(ve.args[0])
        except OSError as oe:
            sys.exit(f"{oe.strerror}, {oe.errno}, {oe.args}")
        else:
            ConfigManager.config = config

    @classmethod
    def get_config(cls) -> configparser.ConfigParser:
        """Returns parsed ConfigParser"""
        return cls.config
