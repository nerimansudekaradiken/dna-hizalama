"""Arayüz dosyalarının sunulması ve API ile uyumu."""

import re

import pytest
from fastapi.testclient import TestClient

from src.main import WEB_DIR, app

client = TestClient(app)


def test_home_page_is_served():
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<title>DNA Dizi Analiz ve Hizalama Aracı</title>" in response.text


def test_files_used_by_home_page_exist():
    html = client.get("/").text
    files = re.findall(r'(?:href|src)="([^"#]+)"', html)

    assert "app.js" in files
    for name in files:
        assert client.get(f"/{name}").status_code == 200, name


@pytest.mark.parametrize("path", ["/health", "/api/history"])
def test_web_does_not_hide_other_endpoints(path):
    assert client.get(path).headers["content-type"] == "application/json"


@pytest.mark.parametrize("path", ["/", "/style.css"])
def test_browser_checks_for_new_version(path):
    assert client.get(path).headers["cache-control"] == "no-cache"


def test_unknown_page_returns_404():
    assert client.get("/yok").status_code == 404


def test_all_elements_used_by_script_exist():
    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    script = (WEB_DIR / "app.js").read_text(encoding="utf-8")
    ids = set(re.findall(r'byId\("([^"]+)"\)', script))

    assert ids
    assert ids <= set(re.findall(r'id="([^"]+)"', html))
