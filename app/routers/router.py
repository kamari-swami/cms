"""Defines different routers for adaptor application"""
__author__ = "Kamari S. Swami"

import os.path

# pylint: disable=import-error
# pylint: disable=broad-except
import time

from litestar import Request, Router
from litestar.di import Provide

from app.api.catalog import purchase_api
from app.domain.services.plan_lifecycle.plan_lifecycle_service import PurchaseService
from app.domain.services.validation.validation_pipeline import ValidationPipeline
from shared.config.config import ConfigManager

__all__ = [
    "purchase_app",
]

_config = ConfigManager.get_config()
_SERVER_ID = _config.get(section='adaptor.general', option='id')


# --------------------------------------------
# before_requests callback
# --------------------------------------------

async def external_api_before_request(request: Request) -> None:
    """
    @param request: The incoming HTTP request object.
    @return: None
    """
    request.state.req_id = time.time_ns()


purchase_app = Router(
    path            =   "/livetv/cms/v1/resolvers",
    route_handlers  =   [purchase_api.handle],
    before_request  =   external_api_before_request,
)