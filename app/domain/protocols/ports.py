from typing import Protocol, TypeVar, runtime_checkable

from app.domain.models.plan_lifecycle import LifecycleRequest
from app.domain.models.validation_context import ValidationContext
from app.domain.models.validation_result import ValidationResult

CtxT = TypeVar(  # noqa: PLC0105
    "CtxT",
    bound=ValidationContext,
    contravariant=True
)

ReqT = TypeVar(  # noqa: PLC0105
    "ReqT",
    bound=LifecycleRequest,
    contravariant=True
)


@runtime_checkable
class Service(Protocol[ReqT]):
    """Service interface. Any class implementing this interface must implement the run methods.
    Easy for injecting (in future) any other service even for testing"""

    async def run(self, data: ReqT) -> ValidationResult:
        ...


@runtime_checkable
class Pipeline(Protocol[CtxT, ReqT]):
    async def execute(self, ctx: CtxT, data: ReqT) -> ValidationResult:
        ...

