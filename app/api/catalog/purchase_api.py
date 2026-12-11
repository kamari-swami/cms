"""Module for lifecycle API"""
# pylint: disable=import-error
# pylint: disable=broad-except

import logging

from litestar import Request, Response, put
from litestar.datastructures import ResponseHeader

from app.domain.models.plan_lifecycle import PlanLifecycleRequest
from app.domain.models.validation_result import ValidationResult
from app.domain.protocols.ports import Service

logs = logging.getLogger(__name__)



@put("/buy",
     tags=["Catalog API"]
     )
async def handle(
        request: Request,
        data: PlanLifecycleRequest,
) -> Response[ValidationResult]:
    """
    Purchase Service
    """
    purchase_service:   Service             = request.app.state.services.purchase_service
    purchase_result:    ValidationResult    = await purchase_service.run(data)

    return Response(
        content     =   purchase_result,
        status_code =   200 if purchase_result.approved else 400,
        headers     =   [
            ResponseHeader(
                name="X-Request-ID",
                value=str(request.state.req_id)
            ),
        ],
    )

