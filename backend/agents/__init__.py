from typing import Literal
from pydantic import BaseModel


class Finding(BaseModel):
    file_path: str
    line_number: int | None = None
    severity: Literal["critical", "warning", "suggestion"]
    title: str
    description: str
    code_suggestion: str | None = None
