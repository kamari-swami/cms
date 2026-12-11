"""Adaptor Application"""
__author__ = "Kamari Shankaran Swami"

# pylint: disable=import-error
# pylint: disable=broad-except
# pylint: disable=import-outside-toplevel
# pylint: disable=global-statement
# type: ignore[dict-item]
# pylint: disable=no-member

import asyncio
import configparser
import logging
import os
import sys
import time
from collections.abc import Callable
from contextlib import asynccontextmanager
from typing import Any
from urllib.parse import urlparse

import aiomcache
import msgspec
import uvicorn
from litestar import Litestar, Request, Response
from litestar.datastructures import ResponseHeader
from litestar.exceptions import (
    ClientException,
    NotAuthorizedException,
    NotFoundException,
    SerializationException,
    ValidationException,
)
from litestar.status_codes import (
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
    HTTP_404_NOT_FOUND,
)
from litestar.types import HTTPResponseStartEvent, HTTPScope

config: configparser.ConfigParser | None = None
root_logger: logging.Logger | None = None
logs: logging.Logger | None = None



def init_logging_and_ini_reader():
    """
    Initializes the logging system and the configuration reader.

    @return: None
    """
    # Ensure logging is initialized
    from shared.config.config import ConfigManager
    global config
    global logs
    global root_logger
    config = ConfigManager().get_config() # inits logging as well
    root_logger =logging.getLogger()
    logs = logging.getLogger(__name__)
    if not logs:
        sys.exit("Logging not initialized")
    logs.info("cms.ini parsing completed successfully")

def set_env_init_logging_parse_config(**kwargs):
    """
    @param kwargs: Arbitrary keyword arguments that may include 'user_host' and 'user_port'.
    @return: None
    """
    init_logging_and_ini_reader()
    parent_pid = os.getppid()
    child_pid = os.getpid()
    try:
        if not kwargs.get('user_host'):
            kwargs['user_host'] = config.get(
                section="adaptor.general",
                option="ip",
                fallback="127.0.0.1"
            )
        if not kwargs.get('user_port'):
            kwargs['user_port'] = config.get(
                section="adaptor.general",
                option="port",
                fallback='8000'
            )
        os.environ[f"ADAPTOR_HOST_{parent_pid}"] = str(kwargs['user_host'])
        os.environ[f"ADAPTOR_HOST_{child_pid}"] = str(kwargs['user_host'])
        os.environ[f"ADAPTOR_PORT_{parent_pid}"] = str(kwargs['user_port'])
        os.environ[f"ADAPTOR_PORT_{child_pid}"] = str(kwargs['user_port'])

    except Exception as e:
        sys.exit(f"Error setting environment variables: {e}")


def get_host_port_from_env():
    """
    Retrieve the host and port information from environment variables or configuration file.
    The function fetches values for host and port by first checking environment variables
    using the process ID (PID) of the parent process and falling back to configuration
    values if the respective environment variables are not set.
    @return: A tuple containing the host and port values as (host, port)
    """
    obj_cache_config = config.get("adaptor.object_cache", "obj_cache_url")
    obj_cache_ip = urlparse(obj_cache_config).hostname
    obj_cache_port = urlparse(obj_cache_config).port
    p_pid = os.getppid()
    host = os.environ.get(
        f"ADAPTOR_HOST_{p_pid}")
    port = os.environ.get(
        f"ADAPTOR_PORT_{p_pid}") or 8000
    workers = 1 if f"{host}:{port}" == f"{obj_cache_ip}:{obj_cache_port}" else config.get(
        section="adaptor.general",
        option="workers"
    )
    if not all([host, port, workers]):
        sys.exit(f"Could not set IP:PORT from env variables: {host}, {port}, {workers}")
    return str(host), int(port), workers


async def before_send(event: HTTPResponseStartEvent, scope: HTTPScope) -> None:
    """
    @param event: An instance of HTTPResponseStartEvent containing
     information about the HTTP response, such as HTTP status.
    @param scope: HTTPScope that carries details of the HTTP request,
     such as path, method, and headers.
    @return: None
    """
    if event["type"] == "http.response.start":
        api = scope.get("path").split("/")[-1]
        state: dict = scope.get('state', {})
        req_id: int = 0
        if req_id := state.get('req_id'):
            req_id: int = int(req_id) if (isinstance(req_id, str) and req_id.isdigit()) else req_id
        time_taken_ms = (time.time_ns() - req_id) if req_id and req_id > 0 else 0
        msg = f"{api}({req_id}): {event.get('status')}({time_taken_ms}ns)"
        logs.info('%s', msg)


def _validation_exception_handler(req: Request, exc: Any) -> Response | None:
    if isinstance(exc, NotFoundException):
        return Response(content={"message": "Not found"},status_code=HTTP_404_NOT_FOUND)
    if isinstance(exc, NotAuthorizedException):
        return Response(
            content={"message": "Not authorized"},
            status_code=HTTP_401_UNAUTHORIZED,
            headers=[
                ResponseHeader(name="WWW-Authenticate", value='Basic realm="logviewer"'),
                ResponseHeader(name="Cache-Control", value='no-store'),
                ResponseHeader(name="Pragma", value='no-cache'),
                ResponseHeader(name="Expires", value='0'),
            ] if 'logs' in req.url.path and 'wss' not in req.url.path else None
        )

    detail = getattr(exc, "detail", str(exc))
    extra = getattr(exc, "extra", None)
    req_id = req.state.get('req_id', None)
    api = req.url.path.rsplit("/", 1)[-1]
    body = req._body # pylint: disable=protected-access
    try:
        body = msgspec.json.decode(body) if bool(body) and isinstance(body, bytes) else None
    except msgspec.DecodeError:
        pass
    logs.info("%s(%s): %s %s", api, req_id, req.method, body)
    logs.error("%s(%s): %s", api, req_id, exc.detail)
    return Response(
        content={
            "status": "400",
            "details": detail,
            "extra": extra,
            "message": "Validation Failed"
        },
        status_code=HTTP_400_BAD_REQUEST,
    )


@asynccontextmanager
async def lifespan(_app: Litestar):
    """init memcached client"""
    logs.info(
        "Setting up aiomcache client on application lifespan"
    )
    from shared.utils.cache import set_cache
    memcache_client = aiomcache.Client(
        host=config.get(section="adaptor.mem_cache", option="ip", fallback="127.0.0.1"),
        port=int(config.get(section="adaptor.mem_cache", option="port", fallback=11211))
    )
    set_cache(memcache_client)
    logs.info(
        "Adaptor started successfully. Handlers = %s",
        [f'({handle.name}, {handle.level})' for handle in root_logger.handlers]
    )
    yield

def app_factory():
    """
    @return: An initialized Litestar application instance configured with
     required connections, handlers, and state.
     Initializes logging, signal handlers, and essential services like
     Redis, MySQL, and HTTP connection pools.
     Sets up health checking, application state, and network location.
    """
    if os.name != "nt":
        try:
            import uvloop
            asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
        except ImportError:
            uvloop = None
    if config is None or logs is None:
        init_logging_and_ini_reader()

    host, port, _workers = get_host_port_from_env()
    from app.routers.router import purchase_app
    from shared.logs_module.logger import MyLogger

    ExceptionHandler = Callable[[Request[Any, Any, Any], Any], Response[Any]]

    # 2. Explicitly type the dictionary keys as `int | type[Exception]`
    exception_handlers: dict[int | type[Exception], ExceptionHandler] = {
        ValidationException: _validation_exception_handler,
        ClientException: _validation_exception_handler,
        SerializationException: _validation_exception_handler,
        NotFoundException: _validation_exception_handler,
    }

    cms = Litestar(
        route_handlers=[
            purchase_app,
        ],
        logging_config=MyLogger.set_logging_config(f"{host}:{port}"),
        before_send=[before_send],
        exception_handlers=exception_handlers,
        lifespan=[lifespan],
    )
    from bootstrap.wiring import build_services
    setattr(cms.state, "services", build_services())
    setattr(cms.state, 'host', host)
    setattr(cms.state, 'port', port)
    setattr(cms.state, 'env', config.get(section="adaptor.sms", option="env"))
    from shared.utils.lifecycle import set_app_state
    set_app_state(cms.state)
    return cms


def start_cms(**kwargs):
    """
    Starts the adaptor server using Uvicorn with configurations
     derived from the environment and settings.
    @return: This function does not return a value. It initializes and runs the server.
    """
    set_env_init_logging_parse_config(**kwargs)
    ip, tcp_port, workers = get_host_port_from_env()
    uvicorn.run(
        app='app.cms:app_factory',
        factory=True,
        host=ip,
        port=tcp_port,
        loop="uvloop",
        workers=int(workers),
        interface="asgi3"
    )
