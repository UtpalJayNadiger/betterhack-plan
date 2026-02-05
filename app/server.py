"""FastAPI server - always-on sales intelligence agent."""

from fastapi import FastAPI, HTTPException

from .models import (
    ResearchRequest,
    ResearchResponse,
    FollowUpRequest,
    FollowUpResponse,
    EmailResponse,
)
from .agent import research_prospect, follow_up, draft_outreach_email

app = FastAPI(
    title="Sales Intelligence Agent",
    description="Always-on AI agent that researches prospects and assists the sales team.",
    version="0.1.0",
)

# In-memory store of research per prospect (swap for SQLite/Postgres in prod)
research_store: dict[str, str] = {}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/research", response_model=ResearchResponse)
async def api_research(req: ResearchRequest):
    """Research a prospect given their LinkedIn URL and name."""
    brief = await research_prospect(req.linkedin_url, req.prospect_name)
    research_store[req.prospect_name] = brief
    return ResearchResponse(prospect=req.prospect_name, brief=brief)


@app.post("/followup", response_model=FollowUpResponse)
async def api_followup(req: FollowUpRequest):
    """Ask a follow-up question about a previously researched prospect."""
    prior = research_store.get(req.prospect_name)
    if not prior:
        raise HTTPException(
            status_code=404,
            detail=f"No prior research for '{req.prospect_name}'. Run /research first.",
        )

    answer = await follow_up(req.prospect_name, prior, req.question)
    return FollowUpResponse(question=req.question, answer=answer)


@app.post("/draft-email", response_model=EmailResponse)
async def api_draft_email(req: FollowUpRequest):
    """Generate a personalized outreach email for a researched prospect."""
    prior = research_store.get(req.prospect_name)
    if not prior:
        raise HTTPException(
            status_code=404,
            detail=f"No prior research for '{req.prospect_name}'. Run /research first.",
        )

    email = await draft_outreach_email(req.prospect_name, prior)
    return EmailResponse(prospect=req.prospect_name, email=email)
