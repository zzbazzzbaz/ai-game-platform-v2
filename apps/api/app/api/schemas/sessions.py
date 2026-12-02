import uuid
from typing import Literal

from pydantic import BaseModel


class PreviewResponse(BaseModel):
    thread_id: uuid.UUID
    mode: Literal["browser", "lite"]
    preview_url: str


class RenewSandboxResponse(BaseModel):
    thread_id: uuid.UUID
    sandbox_id: str | None
    renewed: bool
    timeout_seconds: int
