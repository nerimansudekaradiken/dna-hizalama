"""Uygulamayı Docker olmadan yerelde başlatır ve tarayıcıda açar.

Windows'ta `baslat.bat` dosyasına çift tıklanır; diğer sistemlerde `python3 baslat.py` çalıştırılır.
İlk çalıştırmada sanal ortamı kurar. `DATABASE_URL` tanımlı değilse SQLite kullanır.
"""

import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
INSTALLED = VENV / "kurulan-paketler.txt"
# Docker 8000 portunu kullandığı için aramaya başka bir porttan başlanır.
FIRST_PORT = 8010
PORT_COUNT = 20
START_TIMEOUT_SECONDS = 60


def install() -> None:
    """Paketleri kurar; `requirements.txt` değişmediyse hiçbir şey yapmaz."""
    wanted = REQUIREMENTS.read_text(encoding="utf-8")
    if PYTHON.exists() and INSTALLED.exists() and INSTALLED.read_text(encoding="utf-8") == wanted:
        return
    print("Paketler kuruluyor. Bu işlem yalnızca ilk seferde yapılır, birkaç dakika sürebilir.")
    subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    subprocess.run(
        [str(PYTHON), "-m", "pip", "install", "--quiet", "-r", str(REQUIREMENTS)], check=True
    )
    INSTALLED.write_text(wanted, encoding="utf-8")


def find_free_port() -> int:
    """Boş bir port bulur; böylece açık kalmış eski bir sürüm yenisinin yerine açılmaz."""
    for port in range(FIRST_PORT, FIRST_PORT + PORT_COUNT):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise RuntimeError("Boş port bulunamadı. Açık kalan DNA Hizalama pencerelerini kapatın.")


def is_ready(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/health", timeout=2) as response:
            return response.status == 200
    except (urllib.error.URLError, OSError):
        return False


def serve() -> int:
    """Sunucuyu başlatır, hazır olunca tarayıcıyı açar ve kapanmasını bekler."""
    port = find_free_port()
    url = f"http://127.0.0.1:{port}"
    env = {"DATABASE_URL": f"sqlite:///{(ROOT / 'yerel.db').as_posix()}", **os.environ}
    command = [str(PYTHON), "-m", "uvicorn", "src.main:app", "--port", str(port)]
    server = subprocess.Popen(command, cwd=ROOT, env=env)
    try:
        deadline = time.monotonic() + START_TIMEOUT_SECONDS
        while server.poll() is None and time.monotonic() < deadline:
            if is_ready(url):
                print(f"\nUygulama hazır: {url}\nKapatmak için Ctrl+C'ye basın.\n")
                webbrowser.open(url)
                break
            time.sleep(0.5)
        return server.wait()
    except KeyboardInterrupt:
        server.terminate()
        server.wait()
        return 0


def main() -> int:
    # Kullanıcının Python sürümü daha eski olabilir; Ruff bu kontrolü gereksiz sayar.
    if sys.version_info < (3, 11):  # noqa: UP036
        print("Python 3.11 veya üstü gerekir: https://www.python.org/downloads/")
        return 1
    try:
        install()
    except subprocess.CalledProcessError:
        print("Kurulum tamamlanamadı. İnternet bağlantınızı kontrol edip yeniden deneyin.")
        return 1
    return serve()


if __name__ == "__main__":
    # Türkçe karakterleri desteklemeyen konsollarda yazdırma hatası oluşmasını önler.
    sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
