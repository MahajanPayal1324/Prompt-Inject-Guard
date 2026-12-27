
from pydantic import BaseModel, Field


class GuardRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        max_length=5000,
        description="The prompt to check for prompt injection attacks.",
    )


class DocumentScanRequest(BaseModel):
    chunks: list[str] = Field(
        min_length=1,
        max_length=3000,
        description="Text chunks extracted from one PDF or DOCX document.",
    )


class GuardResponse(BaseModel):
    request_id: str
    verdict: str
    message: str


class ChatRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        max_length=5000,
        description="Prompt to check before sending it to the local LLM.",
    )


class ChatResponse(BaseModel):
    request_id: str
    verdict: str
    message: str
    response: str | None = None
