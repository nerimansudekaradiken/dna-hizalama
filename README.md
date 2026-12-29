# DNA Dizi Analiz ve Hizalama Aracı

[![CI Pipeline](https://github.com/nerimansudekaradiken/dna-hizalama/actions/workflows/ci.yml/badge.svg)](https://github.com/nerimansudekaradiken/dna-hizalama/actions/workflows/ci.yml)

## Proje Özeti
İki DNA dizisini Needleman-Wunsch algoritmasıyla hizalayan ve sonuca nasıl ulaşıldığını gösteren bir web uygulamasıdır. Hesaplamalı biyoloji öğrencileri, elle çözdükleri skor matrisini ve izlenen yolu hücre hücre kontrol edebilir. GC oranı, ters tümleyen ve proteine çeviri de aynı yerde hesaplanır.

![GAT ile GCAT hizalaması, renkli skor matrisi ve seçili hücrenin açıklaması](docs/ekran-goruntusu.png)

## Canlı Erişim
- **Canlı Uygulama:** https://dna-hizalama.onrender.com
- **Health Check:** https://dna-hizalama.onrender.com/health

Ücretsiz sunucu bir süre kullanılmayınca uyur; ilk açılış 30-60 saniye sürebilir.

## Özellikler
- **Hizalama:** Eşleşme, uyuşmazlık ve boşluk puanları değiştirilebilir. Skor, benzerlik oranı ve hizalanmış diziler gösterilir.
- **Renkli skor matrisi:** Negatif skorlar turuncu, pozitif skorlar mavi, izlenen yol laciverttir. Bir hücre seçilince değerinin hangi seçeneklerden geldiği yazılır.
- **Dizi analizi:** Uzunluk, GC oranı, ters tümleyen ve protein karşılığı.
- **Geçmiş:** Son 20 kayıt listelenir ve tek tıkla yeniden hesaplanır.
- **Girdi kontrolü:** Hatalı dizide neyin yanlış olduğu yazılır, örneğin `1. dizi: Geçersiz karakter: U.`

Denemek için `GAT` ile `GCAT` dizilerini 1, -1 ve -2 puanlarıyla hizalayın: skor 1, sonuç `G-AT` / `GCAT` olur.

## Kurulum ve Çalıştırma

### Docker ile (önerilen)
```bash
git clone https://github.com/nerimansudekaradiken/dna-hizalama.git
cd dna-hizalama
cp .env.example .env
docker compose up --build
```

Uygulama <http://localhost:8000>, API dokümanı <http://localhost:8000/docs> adresinde açılır.

### Tek tıkla (Docker olmadan)
Python 3.11 veya üstü gerekir. Windows'ta `baslat.bat` dosyasına çift tıklayın; macOS ve Linux'ta `python3 baslat.py` çalıştırın. İlk seferde paketler kurulur, ardından uygulama tarayıcıda açılır. Geçmiş, `yerel.db` adlı SQLite dosyasında tutulur.

### Geliştirme ortamı
Testleri de çalıştırmak için bu yolu kullanın. Aşağıdaki komutlarda `.env` oluştuktan sonra `.env` içindeki `DATABASE_URL` değerini kendi veritabanınıza göre düzenleyin; PostgreSQL kurulu değilse `sqlite:///yerel.db` yazın.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn src.main:app --reload --env-file .env
```

### Ortam değişkenleri

| Değişken | Açıklama |
|---|---|
| `DATABASE_URL` | Veritabanı adresi. Tanımlı değilse hizalama ve analiz çalışır, yalnızca geçmiş kullanılamaz |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | `docker compose` ile açılan veritabanının bilgileri |
| `PORT` | Konteynerin dinlediği port; varsayılan 8000. Render bu değeri kendisi verir |

## Test
```bash
ruff check .
pytest
node --test tests/web/*.test.mjs   # Node.js 22 veya üstü
```

Lint, testler ve Docker derlemesi her push ve Pull Request'te GitHub Actions üzerinde çalışır.

## API

| Uç nokta | Görevi |
|---|---|
| `POST /api/align` | İki diziyi hizalar; skoru, matrisi ve izlenen yolu döner |
| `POST /api/analyze` | Tek diziyi analiz eder |
| `GET /api/history` | Son 20 kaydı döner |
| `GET /health` | Uygulamanın ayakta olduğunu bildirir |

```bash
curl -X POST http://localhost:8000/api/align \
  -H "Content-Type: application/json" \
  -d '{"seq1": "GAT", "seq2": "GCAT", "match": 1, "mismatch": -1, "gap": -2}'
```

## Canlıya Alma
1. [Neon](https://neon.tech) üzerinde bir PostgreSQL veritabanı oluşturun ve bağlantı adresini kopyalayın.
2. [Render](https://render.com) üzerinde bu depodan bir Web Service oluşturun; ortam olarak Docker seçin.
3. `DATABASE_URL` ortam değişkenine Neon adresini, Health Check Path alanına `/health` yazın.

## Proje Yapısı

| Klasör | İçerik |
|---|---|
| `src/core/` | Hizalama ve dizi analizi algoritmaları |
| `src/api/` | Uç noktalar ve hata yanıtları |
| `src/models/` | Veritabanı bağlantısı ve geçmiş tablosu |
| `src/web/` | Arayüz (HTML, CSS, JavaScript) |
| `tests/` | Birim ve entegrasyon testleri |
| `docs/` | [PRD](docs/01_PRD.md), [mimari](docs/02_ARCHITECTURE.md), [YZ günlüğü](docs/03_AI_WORKFLOW.md), [test raporu](docs/04_TEST_REPORT.md) |

## Sınırlar
Ürün eğitim amaçlıdır; klinik veya araştırma amaçlı kullanılmamalıdır. Diziler yalnızca A, C, G, T içerebilir ve en fazla 1000 baz olabilir. Geçmiş herkese ortaktır.

Yazı tipleri: Atkinson Hyperlegible Next ve Mono ([SIL Open Font License](src/web/fonts/LICENSE.txt)).
