"""`/api` altındaki uç noktalar."""

import logging
from typing import Any

from fastapi import APIRouter

from src.api.schemas import (
    AlignRequest,
    AlignResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    HistoryItem,
)
from src.core.alignment import AlignmentResult, needleman_wunsch
from src.core.sequence import InvalidSequenceError, analyze_sequence, validate_sequence
from src.models.analysis import Analysis, list_analyses, save_analysis
from src.models.database import DatabaseUnavailableError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> dict[str, int | float | str]:
    """Tek bir dizinin GC oranını, ters tümleyenini ve protein karşılığını döner."""
    sequence = validate_sequence(request.sequence)
    result = analyze_sequence(sequence)
    _save_to_history("analyze", {"sequence": sequence}, result)
    return result


@router.post("/align", response_model=AlignResponse)
def align(request: AlignRequest) -> AlignmentResult:
    """İki diziyi Needleman-Wunsch ile hizalar; skor matrisini ve izlenen yolu da döner."""
    seq1 = _validate_named("1. dizi", request.seq1)
    seq2 = _validate_named("2. dizi", request.seq2)
    scores = {"match": request.match, "mismatch": request.mismatch, "gap": request.gap}

    result = needleman_wunsch(seq1, seq2, **scores)

    # Matris ve yol saklanmaz: büyüktür ve girdiden yeniden hesaplanabilir.
    _save_to_history(
        "align",
        {"seq1": seq1, "seq2": seq2, **scores},
        {
            "score": result.score,
            "aligned1": result.aligned1,
            "aligned2": result.aligned2,
            "identity_percent": result.identity_percent,
        },
    )
    return result


@router.get("/history", response_model=list[HistoryItem])
def history() -> list[Analysis]:
    """Son analizleri yeniden eskiye doğru döner."""
    return list_analyses()


def _validate_named(name: str, raw: str) -> str:
    """Hata mesajına hangi dizinin hatalı olduğunu ekler."""
    try:
        return validate_sequence(raw)
    except InvalidSequenceError as error:
        raise InvalidSequenceError(f"{name}: {error}") from error


def _save_to_history(kind: str, input_data: dict[str, Any], result: dict[str, Any]) -> None:
    """Kayıt başarısız olsa da kullanıcı hesaplanan sonucu alır; hata loglanır."""
    try:
        save_analysis(kind, input_data, result)
    except DatabaseUnavailableError:
        logger.exception("Analiz geçmişe kaydedilemedi")
