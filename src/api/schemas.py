"""İstek ve yanıt şemaları. Alan adları `AGENTS.md` içindeki sözleşmeyle aynıdır."""

from datetime import UTC, datetime
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

# Sınır, çok büyük sayılarla matrisin ve yanıtın şişirilmesini önler.
Score = Annotated[int, Field(ge=-100, le=100)]

# SQLite saat dilimini saklamaz; kayıtlar UTC olduğu için eksikse UTC eklenir.
UtcDatetime = Annotated[
    datetime,
    AfterValidator(lambda value: value if value.tzinfo else value.replace(tzinfo=UTC)),
]


class AnalyzeRequest(BaseModel):
    sequence: str


class AnalyzeResponse(BaseModel):
    length: int
    gc_percent: float
    reverse_complement: str
    protein: str


class AlignRequest(BaseModel):
    seq1: str
    seq2: str
    match: Score = 1
    mismatch: Score = -1
    gap: Score = -1


class AlignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    score: int
    aligned1: str
    aligned2: str
    identity_percent: float
    matrix: list[list[int]]
    path: list[tuple[int, int]]


class HistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: Literal["analyze", "align"]
    input: dict[str, Any]
    result: dict[str, Any]
    created_at: UtcDatetime
