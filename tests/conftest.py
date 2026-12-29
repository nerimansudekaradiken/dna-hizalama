import os

import pytest

from src.models.database import Base, get_session_factory


@pytest.fixture(autouse=True)
def database(monkeypatch, tmp_path):
    """Her test boş bir veritabanıyla başlar; gerçek `DATABASE_URL` hiç kullanılmaz.

    `TEST_DATABASE_URL` verilirse testler PostgreSQL üzerinde, verilmezse SQLite ile çalışır.
    DİKKAT: Test sonunda `TEST_DATABASE_URL` içindeki tablolar silinir.
    """
    url = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("DATABASE_URL", url)
    get_session_factory.cache_clear()
    yield
    if get_session_factory.cache_info().currsize:
        engine = get_session_factory().kw["bind"]
        Base.metadata.drop_all(engine)
        engine.dispose()
    get_session_factory.cache_clear()
