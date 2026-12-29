# Yapay Zeka Kodlama Asistanı Kuralları

1. Tüm kaynak kodlar `src/` altında, tüm testler `tests/` altında yer almalıdır.
2. Her yeni özellik veya endpoint eklendiğinde mutlaka ilgili birim/entegrasyon testi yazılmalıdır.
3. Gizli anahtarlar (API key, DB şifresi) asla koda gömülmemeli, `.env` üzerinden okunmalıdır.
4. Kod değişikliklerinden sonra linter ve test komutları çalıştırılmalıdır.

## Proje
DNA dizilerini analiz eden (GC oranı, ters tümleyen, proteine çeviri) ve iki diziyi
Needleman-Wunsch ile hizalayıp skor matrisini gösteren web uygulaması.

Teknolojiler: Python 3.11, FastAPI, PostgreSQL, düz HTML/JS, pytest, Ruff, Docker.

## Klasör Düzeni
- `src/main.py`: uygulama girişi ve `/health`
- `src/core/`: algoritmalar (`alignment.py`, `sequence.py`); veritabanı veya HTTP kodu içermez
- `src/api/`: uç noktalar
- `src/models/`: veritabanı tabloları
- `src/web/`: arayüz; hesaplar `matrix.js` içindedir ve DOM kullanmaz
- `baslat.py`, `baslat.bat`: yerelde tek tıkla başlatma; uygulama kodu içermez
- `tests/web/`: arayüz hesaplarının testleri

## API Sözleşmesi
Alan adları ekipçe kararlaştırılmadan değiştirilmez.
- `POST /api/analyze`: `sequence` alır; `length`, `gc_percent`, `reverse_complement`, `protein` döner
- `POST /api/align`: `seq1`, `seq2`, `match`, `mismatch`, `gap` alır; `score`, `aligned1`, `aligned2`, `identity_percent`, `matrix`, `path` döner
- `GET /api/history`: önceki analizleri döner
- `GET /health`: sistem durumunu döner

## Proje Kuralları
- Diziler yalnızca A, C, G, T harflerinden oluşur ve en fazla 1000 bazdır; aksi halde `422` döner.
- Needleman-Wunsch elle yazılır; Biopython yalnızca testlerde doğrulama için kullanılır.
- Arayüzde kullanıcıdan veya API'den gelen metin `innerHTML` ile değil `textContent` ile yazılır.
- Arayüz dış adresten dosya yüklemez; yazı tipleri `src/web/fonts/` içindedir.
- Yeni işler `feature/...` dalında yapılır ve Pull Request ile `main` dalına birleştirilir.

## Komutlar
- Lint: `ruff check .`
- Test: `pytest`
- Arayüz testi: `node --test tests/web/*.test.mjs`
