
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.approval_service import HumanApprovalService


router = APIRouter(
    prefix="/api/v1/approvals",
    tags=["Human Approval"]
)

approval_service = HumanApprovalService()


# Request model for submitting a response
class ApprovalSubmission(BaseModel):
    ticket_id: str
    draft_response: str = Field(min_length=1)
    requires_human_approval: bool = True


# Request model for reviewing a response
class ApprovalReview(BaseModel):
    decision: str
    reviewer: str = Field(min_length=1)
    comment: str | None = None


@router.post("/submit")
def submit_for_approval(request: ApprovalSubmission):

    try:
        result = approval_service.submit_for_approval(
            request.model_dump()
        )

        return {
            "message": "Response submitted for human approval.",
            "approval": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/pending")
def get_pending_approvals():

    return {
        "total_pending": len(
            approval_service.get_pending_approvals()
        ),
        "approvals": approval_service.get_pending_approvals()
    }


@router.get("/{ticket_id}")
def get_approval(ticket_id: str):

    result = approval_service.get_approval(ticket_id)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Approval record not found."
        )

    return result


@router.post("/{ticket_id}/review")
def review_approval(
    ticket_id: str,
    request: ApprovalReview
):

    try:
        result = approval_service.review_response(
            ticket_id=ticket_id,
            decision=request.decision,
            reviewer=request.reviewer,
            comment=request.comment
        )

        return {
            "message": "Approval review completed.",
            "approval": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
