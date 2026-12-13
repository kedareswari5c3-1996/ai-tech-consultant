
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import httpx

from app.scope_generator import generate_scope, compare_scopes

app = FastAPI(
    title="AI Tech Consultant - Meeting to Scope of Work",
    description="Convert meeting transcripts into structured project proposals.",
    version="1.0.0",
)

KNOWLEDGE_BRAIN_URL = "http://127.0.0.1:8000/ask"

latest_proposal = None


class ScopeRequest(BaseModel):
    client_name: str
    project_name: str
    transcript: str = Field(min_length=20)


class FollowUpRequest(BaseModel):
    previous_scope: dict
    follow_up_transcript: str = Field(min_length=20)


@app.get("/")
def home():
    return {
        "message": "Meeting to Scope of Work API is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy", "service": "Meeting to Scope of Work"}


@app.post("/generate-sow")
async def generate_sow(request: ScopeRequest):
    global latest_proposal

    knowledge_context = "Knowledge Brain unavailable. Manual review required."

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                KNOWLEDGE_BRAIN_URL,
                params={"question": request.transcript},
            )
            response.raise_for_status()
            result = response.json()
            knowledge_context = result.get("answer", str(result))
    except (httpx.HTTPError, ValueError):
        pass

    latest_proposal = generate_scope(
        client_name=request.client_name,
        project_name=request.project_name,
        transcript=request.transcript,
        knowledge_context=knowledge_context,
    )

    return latest_proposal


@app.post("/compare-follow-up")
def compare_follow_up(request: FollowUpRequest):
    previous_scope = request.previous_scope

    new_scope = generate_scope(
        client_name=previous_scope.get("client_name", "Unknown Client"),
        project_name=previous_scope.get("project_name", "Updated Project"),
        transcript=request.follow_up_transcript,
        knowledge_context=previous_scope.get("product_capabilities", ""),
    )

    comparison = compare_scopes(previous_scope, new_scope)

    return {
        **comparison,
        "updated_scope": new_scope,
    }


@app.post("/approve-proposal")
def approve_proposal(approved: bool = False):
    global latest_proposal

    if not approved:
        raise HTTPException(
            status_code=400,
            detail="Human approval is required before approving the proposal.",
        )

    if latest_proposal is None:
        raise HTTPException(
            status_code=404,
            detail="No proposal has been generated yet.",
        )

    latest_proposal["approved"] = True
    latest_proposal["requires_human_approval"] = False

    # Approval does not automatically send an email.
    latest_proposal["proposal_sent"] = False

    return {
        "message": "Proposal approved successfully.",
        "approved": True,
        "proposal_sent": False,
    }
