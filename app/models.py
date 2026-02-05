from pydantic import BaseModel


class ResearchRequest(BaseModel):
    linkedin_url: str
    prospect_name: str


class FollowUpRequest(BaseModel):
    prospect_name: str
    question: str


class ResearchResponse(BaseModel):
    prospect: str
    brief: str


class FollowUpResponse(BaseModel):
    question: str
    answer: str


class EmailResponse(BaseModel):
    prospect: str
    email: str
