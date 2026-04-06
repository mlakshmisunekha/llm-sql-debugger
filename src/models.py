"""models.py — Request/response schemas."""

from pydantic import BaseModel
from typing import Literal

DIALECTS = Literal["snowflake", "postgresql", "mysql", "sqlserver", "bigquery", "generic"]


class DebugRequest(BaseModel):
    query: str
    error_message: str
    dialect: DIALECTS = "generic"


class DebugResponse(BaseModel):
    explanation: str
    original_query: str
    fixed_query: str
    changes: str
    diff: list[dict] = []  # populated by diff_utils
