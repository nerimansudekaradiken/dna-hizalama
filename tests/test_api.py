"""Uç noktaların gerçek HTTP istekleri ve gerçek bir veritabanıyla sınanması."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models.analysis import HISTORY_LIMIT
from src.models.database import get_session_factory, normalize_url

client = TestClient(app)


@pytest.fixture
def broken_database(monkeypatch, tmp_path):
    """Var olmayan bir klasörü gösterdiği için bağlantı kurulamayan veritabanı."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'yok' / 'test.db'}")
    get_session_factory.cache_clear()


def test_analyze_prd_example():
    response = client.post("/api/analyze", json={"sequence": "atggcctaa"})

    assert response.status_code == 200
    assert response.json() == {
        "length": 9,
        "gc_percent": 44.44,
        "reverse_complement": "TTAGGCCAT",
        "protein": "MA*",
    }


def test_align_prd_example():
    body = {"seq1": "GAT", "seq2": "GCAT", "match": 1, "mismatch": -1, "gap": -2}

    response = client.post("/api/align", json=body)

    assert response.status_code == 200
    assert response.json() == {
        "score": 1,
        "aligned1": "G-AT",
        "aligned2": "GCAT",
        "identity_percent": 75.0,
        "matrix": [
            [0, -2, -4, -6, -8],
            [-2, 1, -1, -3, -5],
            [-4, -1, 0, 0, -2],
            [-6, -3, -2, -1, 1],
        ],
        "path": [[0, 0], [1, 1], [1, 2], [2, 3], [3, 4]],
    }


def test_align_default_scores():
    response = client.post("/api/align", json={"seq1": "A", "seq2": "AC"})

    # Eşleşme +1, boşluk -1.
    assert response.json()["score"] == 0


@pytest.mark.parametrize(
    ("sequence", "message"),
    [("", "boş"), ("ATXG", "Geçersiz karakter: X"), ("A" * 1001, "1000")],
)
def test_analyze_rejects_invalid_sequence(sequence, message):
    response = client.post("/api/analyze", json={"sequence": sequence})

    assert response.status_code == 422
    assert message in response.json()["detail"]


@pytest.mark.parametrize(
    ("seq1", "seq2", "name"), [("AUG", "ATG", "1. dizi"), ("ATG", "", "2. dizi")]
)
def test_align_names_the_invalid_sequence(seq1, seq2, name):
    response = client.post("/api/align", json={"seq1": seq1, "seq2": seq2})

    assert response.status_code == 422
    assert response.json()["detail"].startswith(name)


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"seq1": "A"}, "seq2"),
        ({"seq1": "A", "seq2": "A", "gap": "x"}, "gap"),
        ({"seq1": "A", "seq2": "A", "match": 101}, "match"),
        ({"seq1": "A", "seq2": "A", "mismatch": -101}, "mismatch"),
    ],
)
def test_align_names_the_invalid_field(body, field):
    response = client.post("/api/align", json=body)

    assert response.status_code == 422
    assert response.json() == {"detail": f"Eksik veya geçersiz alan: {field}."}


def test_malformed_json_returns_422():
    response = client.post(
        "/api/analyze", content="{bozuk", headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Geçersiz istek."}


def test_history_is_empty_at_first():
    response = client.get("/api/history")

    assert response.status_code == 200
    assert response.json() == []


def test_history_lists_newest_first_without_matrix():
    client.post("/api/analyze", json={"sequence": " atg\n"})
    client.post("/api/align", json={"seq1": "GAT", "seq2": "GCAT", "gap": -2})

    align, analyze = client.get("/api/history").json()

    assert align["kind"] == "align"
    assert align["input"] == {
        "seq1": "GAT", "seq2": "GCAT", "match": 1, "mismatch": -1, "gap": -2
    }
    assert align["result"] == {
        "score": 1, "aligned1": "G-AT", "aligned2": "GCAT", "identity_percent": 75.0
    }
    assert analyze["kind"] == "analyze"
    assert analyze["input"] == {"sequence": "ATG"}
    assert analyze["result"]["protein"] == "M"
    assert align["id"] > analyze["id"]
    # Saat dilimi olmazsa tarayıcı saati yerel sanır ve yanlış gösterir.
    assert datetime.fromisoformat(align["created_at"]).tzinfo


def test_invalid_request_is_not_saved():
    client.post("/api/analyze", json={"sequence": "ATXG"})

    assert client.get("/api/history").json() == []


def test_history_returns_only_the_latest_items():
    for length in range(1, HISTORY_LIMIT + 2):
        client.post("/api/analyze", json={"sequence": "A" * length})

    items = client.get("/api/history").json()

    assert len(items) == HISTORY_LIMIT
    assert items[0]["result"]["length"] == HISTORY_LIMIT + 1
    assert items[-1]["result"]["length"] == 2


def test_results_are_returned_when_database_is_down(broken_database):
    analyze = client.post("/api/analyze", json={"sequence": "ATG"})
    align = client.post("/api/align", json={"seq1": "A", "seq2": "A"})

    assert (analyze.status_code, analyze.json()["protein"]) == (200, "M")
    assert (align.status_code, align.json()["score"]) == (200, 1)


def test_history_returns_503_when_database_is_down(broken_database):
    response = client.get("/api/history")

    assert response.status_code == 503
    assert "detail" in response.json()


def test_history_returns_503_without_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL")
    get_session_factory.cache_clear()

    assert client.get("/api/history").status_code == 503


def test_history_works_after_database_comes_back(broken_database, tmp_path):
    assert client.get("/api/history").status_code == 503

    (tmp_path / "yok").mkdir()

    assert client.get("/api/history").status_code == 200


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("postgres://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
        ("postgresql://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
        ("sqlite:///test.db", "sqlite:///test.db"),
    ],
)
def test_normalize_url(url, expected):
    assert normalize_url(url) == expected


def test_simultaneous_first_requests_create_tables_once():
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda _: client.get("/api/history"), range(8)))

    assert [response.status_code for response in responses] == [200] * 8


def test_broken_unicode_character_returns_422():
    response = client.post(
        "/api/analyze",
        content=r'{"sequence": "AT\ud800"}',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
