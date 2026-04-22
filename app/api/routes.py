from app.api.demo_ui import render_demo_ui
from app.schemas.models import HandoffDecision
from app.schemas.models import HandoffDispatchResult
from app.schemas.models import HandoffRequest
from app.schemas.models import HandoffRulesResponse
from app.services.router import HandoffRouter
from fastapi import APIRouter


router = APIRouter()
handoff_router = HandoffRouter()


@router.get("/", include_in_schema=False)
def demo_ui():
    return render_demo_ui()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/handoff/rules", response_model=HandoffRulesResponse)
def list_rules() -> HandoffRulesResponse:
    return handoff_router.rules()


@router.post("/handoff/preview", response_model=HandoffDecision)
def preview_handoff(request: HandoffRequest) -> HandoffDecision:
    return handoff_router.preview(request)


@router.post("/handoff/route", response_model=HandoffDispatchResult)
def route_handoff(request: HandoffRequest) -> HandoffDispatchResult:
    return handoff_router.route(request)
