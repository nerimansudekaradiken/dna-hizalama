"""Geçmiş analizlerin saklandığı tablo ve bu tabloya erişen fonksiyonlar."""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, DateTime, String, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Mapped, mapped_column

from src.models.database import Base, DatabaseUnavailableError, get_session_factory

HISTORY_LIMIT = 20


class Analysis(Base):
    """Tek bir analiz veya hizalama kaydı."""

    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(10))
    input: Mapped[dict[str, Any]] = mapped_column(JSON)
    result: Mapped[dict[str, Any]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )


def save_analysis(kind: str, input_data: dict[str, Any], result: dict[str, Any]) -> None:
    """Analizi geçmişe ekler."""
    try:
        with get_session_factory().begin() as session:
            session.add(Analysis(kind=kind, input=input_data, result=result))
    except SQLAlchemyError as error:
        raise DatabaseUnavailableError("Analiz kaydedilemedi.") from error


def list_analyses() -> list[Analysis]:
    """Son analizleri yeniden eskiye doğru döner."""
    query = select(Analysis).order_by(Analysis.id.desc()).limit(HISTORY_LIMIT)
    try:
        with get_session_factory()() as session:
            return list(session.scalars(query))
    except SQLAlchemyError as error:
        raise DatabaseUnavailableError("Geçmiş okunamadı.") from error
