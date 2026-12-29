# Sistem Mimarisi ve Tasarım

## Sistem Mimarisi
```mermaid
graph LR
    Client["Tarayıcı<br/>src/web (HTML/JS)"] -->|HTTP / JSON| API["FastAPI<br/>src/main.py, src/api"]
    API --> Core["Algoritmalar<br/>src/core"]
    API --> Models["Tablolar<br/>src/models"]
    Models --> DB[(PostgreSQL)]
```

| Katman | Görevi |
|---|---|
| `src/web/` | Dizileri ve puanları alır; skor matrisini, izlenen yolu ve geçmişi gösterir |
| `src/api/` | İsteği karşılar, girdiyi doğrulatır, algoritmayı çağırır, sonucu JSON olarak döner |
| `src/core/sequence.py` | Dizi doğrulama, GC oranı, ters tümleyen, proteine çeviri |
| `src/core/alignment.py` | Needleman-Wunsch hizalama |
| `src/models/` | Veritabanı bağlantısı, `analyses` tablosu, geçmişe yazma ve geçmişi okuma |

Arayüz dosyaları:

| Dosya | Görevi |
|---|---|
| `index.html`, `style.css` | Sayfa ve görünümü |
| `app.js` | Formlar, sonuçlar, geçmiş ve bölümler arası geçiş |
| `api.js` | Sunucu istekleri ve hata mesajları |
| `matrix-view.js` | Matrisin çizimi, hücre seçimi ve hücre açıklaması |
| `matrix.js` | DOM kullanmayan hesaplar: renk, görünen aralık, hücre seçenekleri |
| `helix.svg`, `background.svg` | DNA sarmalları: dar ekranda başlığın altında, geniş ekranda sağ kenarda |

Arayüzü de FastAPI sunar; ayrı bir sunucu veya derleme adımı yoktur. Uygulama tek bir Docker imajı olarak Render üzerinde çalışır. Yerelde `docker-compose.yml`, uygulamayı PostgreSQL ile birlikte başlatır. Her Pull Request'te GitHub Actions; Ruff, pytest, arayüz testleri ve Docker derlemesini çalıştırır.

### Bir hizalama isteğinin akışı
```mermaid
sequenceDiagram
    participant T as Tarayıcı
    participant A as src/api
    participant C as src/core
    participant D as PostgreSQL
    T->>A: POST /api/align
    A->>C: validate_sequence(seq1), validate_sequence(seq2)
    alt Dizi geçersiz
        A-->>T: 422 ve açıklama
    else Dizi geçerli
        A->>C: needleman_wunsch(...)
        C-->>A: skor, hizalama, matris, yol
        A->>D: Analizi geçmişe kaydet
        Note over A,D: Kayıt başarısız olursa hata loglanır, sonuç yine döner
        A-->>T: 200 ve sonuç
    end
```

## Veritabanı Şeması (ERD)
```mermaid
erDiagram
    ANALYSES {
        int id PK
        varchar kind "analyze veya align"
        json input "girilen diziler ve puanlar"
        json result "matris ve yol dışındaki sonuçlar"
        timestamptz created_at "UTC"
    }
```

Kullanıcı hesabı kapsam dışı olduğu için tek tablo yeterlidir. Matris ve yol saklanmaz; büyüktür ve girdiden yeniden hesaplanabilir.

`input` ve `result` alanları `kind` değerine göre değişir:

| `kind` | `input` | `result` |
|---|---|---|
| `analyze` | `sequence` | `length`, `gc_percent`, `reverse_complement`, `protein` |
| `align` | `seq1`, `seq2`, `match`, `mismatch`, `gap` | `score`, `aligned1`, `aligned2`, `identity_percent` |

Tablo, veritabanına ilk erişimde otomatik oluşturulur. Bağlantı adresi `DATABASE_URL` ortam değişkeninden okunur.

## API Özeti

| Uç nokta | Girdi | Çıktı |
|---|---|---|
| `POST /api/analyze` | `sequence` | `length`, `gc_percent`, `reverse_complement`, `protein` |
| `POST /api/align` | `seq1`, `seq2`, `match`, `mismatch`, `gap` | `score`, `aligned1`, `aligned2`, `identity_percent`, `matrix`, `path` |
| `GET /api/history` | - | Son 20 analiz, yeniden eskiye: `id`, `kind`, `input`, `result`, `created_at` |
| `GET /health` | - | `{"status": "ok"}` |
| `GET /` | - | Arayüz |

- Boş, 1000 bazdan uzun veya A, C, G, T dışında karakter içeren dizilerde `422` döner.
- Hizalamada hata mesajı hangi dizinin hatalı olduğunu belirtir: `1. dizi: Geçersiz karakter: U. ...`
- Eksik alan, yanlış tür veya sınır dışı puanda da `422` döner. Veritabanına ulaşılamazsa `GET /api/history` `503` döner.
- Bu hata yanıtlarının biçimi aynıdır: `{"detail": "<açıklama>"}`.
- `match`, `mismatch` ve `gap` isteğe bağlıdır; varsayılanları 1, -1 ve -1'dir. Her biri -100 ile 100 arasında bir tam sayı olmalıdır.
- `gap` skora doğrudan eklenir; ceza için negatif gönderilir.
- `path`, matrisin `(0, 0)` hücresinden sağ alt köşesine giden `[i, j]` listesidir. `i` seq1'i (satır), `j` seq2'yi (sütun) gösterir.
- `identity_percent`, aynı harfe sahip sütunların boşluklar dahil hizalama uzunluğuna oranıdır.

## Hizalama Algoritması
Matrisin `F(i, j)` hücresi, ilk dizinin ilk `i` harfi ile ikinci dizinin ilk `j` harfinin en iyi skorudur:

```text
F(i, 0) = i * gap
F(0, j) = j * gap
F(i, j) = en büyüğü:
    F(i-1, j-1) + (harfler aynıysa match, değilse mismatch)   çapraz
    F(i-1, j)   + gap                                         yukarı
    F(i, j-1)   + gap                                         sol
```

Örnek: `GAT` ile `GCAT`, match = 1, mismatch = -1, gap = -2. İzlenen yol kalın yazılmıştır.

| | - | G | C | A | T |
|---|---|---|---|---|---|
| **-** | **0** | -2 | -4 | -6 | -8 |
| **G** | -2 | **1** | **-1** | -3 | -5 |
| **A** | -4 | -1 | 0 | **0** | -2 |
| **T** | -6 | -3 | -2 | -1 | **1** |

Sağ alt köşeden başa dönülerek `G-AT` / `GCAT` hizalaması bulunur. Skor 1, benzerlik %75'tir.

`n` ve `m` dizi uzunlukları olmak üzere zaman ve bellek karmaşıklığı `O(n * m)`'dir.

## Mimari Kararlar (ADR)

### ADR-01: Needleman-Wunsch elle yazılır
- **Bağlam:** Ürünün amacı yalnızca sonucu değil, skor matrisini ve izlenen yolu da göstermektir.
- **Karar:** Algoritma `src/core/alignment.py` içinde elle yazılır. Biopython yalnızca testlerde doğrulama için kullanılır.
- **Gerekçe:** Matris ve yol doğrudan elde edilir, her adım derste açıklanabilir. Biopython geliştirme bağımlılığı olarak kaldığı için canlı imaja girmez.

### ADR-02: Algoritmalar HTTP ve veritabanından ayrıdır
- **Bağlam:** Ekip üyeleri algoritma, API, veritabanı ve arayüz üzerinde aynı anda çalışır.
- **Karar:** `src/core/` içinde HTTP veya veritabanı kodu bulunmaz. Hatalı dizide `InvalidSequenceError` fırlatılır; bunu `422` yanıtına API katmanı çevirir.
- **Gerekçe:** Algoritmalar sunucu ve veritabanı olmadan hızlıca test edilir. Bir katmandaki değişiklik diğerlerini etkilemez.

### ADR-03: Matrisin tamamı döndürülür, diziler 1000 bazla sınırlıdır
- **Bağlam:** Arayüz matrisi göstermek zorundadır, ancak matris dizi uzunluklarının çarpımı kadar büyür.
- **Karar:** API matrisin tamamını döner; diziler en fazla 1000 baz olabilir.
- **Gerekçe:** Üst sınırda hesaplama geliştirme bilgisayarında yaklaşık 0,15 saniye sürdü, matrisi içeren yanıt yaklaşık 4 MB oldu. Sınır olmasaydı süre ve yanıt boyutu hızla artardı.
- **Sonuç:** Uzun dizilerde matrisin tamamını çizmek tarayıcıyı yavaşlatabilir; çözümü ADR-07'dedir.

### ADR-04: Eşit skorda sabit öncelik kullanılır
- **Bağlam:** Aynı en iyi skora sahip birden fazla hizalama olabilir.
- **Karar:** Geri dönüşte öncelik sırası çapraz, yukarı, sol şeklindedir ve tek hizalama döner.
- **Gerekçe:** Aynı girdi her zaman aynı sonucu verir; testler ve elle çözüm karşılaştırması tutarlı kalır.

### ADR-05: Geçmiş, PostgreSQL'de tek tabloda JSON alanlarıyla tutulur
- **Bağlam:** Canlı ortamda konteyner yeniden başladığında içindeki dosyalar kaybolur. Analiz ve hizalama kayıtlarının alanları birbirinden farklıdır.
- **Karar:** Veritabanı olarak PostgreSQL kullanılır; SQLite dosyası canlıda kullanılmaz. Girdi ve sonuç, tek tabloda JSON olarak saklanır. Erişim SQLAlchemy ile yapılır.
- **Gerekçe:** Veritabanı uygulamadan ayrı çalıştığı için yeni sürüm yayınlanınca geçmiş silinmez. Kayıtlar yalnızca listelendiği, alanlarına göre aranmadığı için iki ayrı tabloya gerek yoktur. SQLAlchemy sayesinde testler kurulum gerektirmeden SQLite ile, istenirse PostgreSQL ile çalışır.

### ADR-06: Veritabanı hatası analizi engellemez
- **Bağlam:** Analiz ve hizalama veritabanına ihtiyaç duymaz; yalnızca geçmiş duyar. Ücretsiz veritabanı hizmetleri kesintiye uğrayabilir.
- **Karar:** Kayıt başarısız olursa hata loglanır ve sonuç yine `200` ile döner. Yalnızca `GET /api/history` `503` verir. Bağlantı sonraki istekte yeniden denenir.
- **Gerekçe:** Ürünün ana işlevi, yardımcı bir özelliğin arızasından etkilenmez.
- **Sonuç:** Kesinti sırasında yapılan analizler geçmişte görünmez.

### ADR-07: Matrisin yalnızca görünen hücreleri çizilir
- **Bağlam:** En uzun dizilerde matris yaklaşık 1 milyon hücredir. Her hücre için bir HTML öğesi oluşturmak tarayıcıyı kilitler.
- **Karar:** Kaydırılabilir alanda yalnızca görünen hücreler ve birkaç komşusu oluşturulur; kaydırdıkça yenilenir. Kısa ve uzun dizilerde aynı kod çalışır.
- **Gerekçe:** 1000 x 1000 bazlık denemede sayfada aynı anda yaklaşık 300 hücre bulundu; istek ve çizim birlikte 1 saniyeden kısa sürdü. Bütün hücrelere kaydırarak ulaşılabilir.
- **Sonuç:** Tarayıcının sayfada arama özelliği yalnızca görünen hücreleri bulur.

### ADR-08: Arayüzde framework kullanılmaz
- **Bağlam:** Arayüz üç bölümden oluşur. Ekipte arayüz üzerinde tek kişi çalışır.
- **Karar:** Düz HTML, CSS ve JavaScript modülleri kullanılır; dosyaları FastAPI sunar.
- **Gerekçe:** Derleme adımı ve ek bağımlılık gerekmez. Arayüz ile API aynı adreste olduğu için CORS ayarına da gerek kalmaz.
