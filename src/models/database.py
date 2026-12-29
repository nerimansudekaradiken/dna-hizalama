"""Veritabanı bağlantısı. Adres yalnızca `DATABASE_URL` ortam değişkeninden okunur."""

import os
from functools import lru_cache
from threading import Lock

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

CONNECT_TIMEOUT_SECONDS = 5
_create_tables_lock = Lock()


class Base(DeclarativeBase):
    """Bütün tabloların ortak temel sınıfı."""


class DatabaseUnavailableError(RuntimeError):
    """Veritabanı tanımlı değilse veya ulaşılamıyorsa fırlatılır."""


def normalize_url(url: str) -> str:
    """Render'ın verdiği `postgres://` adresini SQLAlchemy'nin beklediği biçime çevirir."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    """Bağlantıyı kurar ve eksik tabloları oluşturur.

    Başarılı sonuç saklanır. Hata saklanmadığı için veritabanı sonradan
    açılırsa bir sonraki istekte yeniden denenir.
    """
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise DatabaseUnavailableError("DATABASE_URL tanımlı değil.")

    url = normalize_url(url)
    is_postgres = url.startswith("postgresql")
    engine = create_engine(
        url,
        # Uykudan uyanan veritabanında kopmuş bağlantıların kullanılmasını önler.
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS} if is_postgres else {},
    )
    # Aynı anda gelen ilk isteklerin aynı tabloyu iki kez oluşturmasını önler.
    with _create_tables_lock:
        Base.metadata.create_all(engine)
    return sessionmaker(engine)
