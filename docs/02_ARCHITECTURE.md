# Sistem Mimarisi ve Tasarım

> `EKİP KARARI BEKLENİYOR` yazan yerler ilgili PR birleşince kesinleşir. Teslimden önce bu not silinir.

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
| `src/web/` | Dizileri ve puanları alır; skor matrisini ve izlenen yolu gösterir |
| `src/api/` | İsteği karşılar, girdiyi doğrulatır, algoritmayı çağırır, sonucu JSON olarak döner |
| `src/core/sequence.py` | Dizi doğrulama, GC oranı, ters tümleyen, proteine çeviri |
| `src/core/alignment.py` | Needleman-Wunsch hizalama |
| `src/models/` | Geçmiş analizlerin saklandığı tablolar |

Uygulama tek bir Docker imajı olarak Render üzerinde çalışır. Her Pull Request'te GitHub Actions; Ruff, pytest ve Docker derlemesini çalıştırır.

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
        A-->>T: 200 ve sonuç
    end
```

## Veritabanı Şeması (ERD)
**EKİP KARARI BEKLENİYOR.** Aşağıdaki şema öneridir; API ve veritabanı görevini yapan kişi kesinleştirir.

```mermaid
erDiagram
    ANALYSES {
        int id PK
        string kind "analyze veya align"
        json input "girilen diziler ve puanlar"
        json result "matris ve yol dışındaki sonuçlar"
        datetime created_at
    }
```

Kullanıcı hesabı kapsam dışı olduğu için tek tablo yeterlidir. Matris saklanmaz; büyüktür ve girdiden yeniden hesaplanabilir.

## API Özeti

| Uç nokta | Girdi | Çıktı |
|---|---|---|
| `POST /api/analyze` | `sequence` | `length`, `gc_percent`, `reverse_complement`, `protein` |
| `POST /api/align` | `seq1`, `seq2`, `match`, `mismatch`, `gap` | `score`, `aligned1`, `aligned2`, `identity_percent`, `matrix`, `path` |
| `GET /api/history` | - | Önceki analizler |
| `GET /health` | - | `{"status": "ok"}` |

- Boş, 1000 bazdan uzun veya A, C, G, T dışında karakter içeren dizilerde `422` döner.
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
- **Sonuç:** Uzun dizilerde matrisin tamamını çizmek tarayıcıyı yavaşlatabilir; arayüz bunu dikkate almalıdır.

### ADR-04: Eşit skorda sabit öncelik kullanılır
- **Bağlam:** Aynı en iyi skora sahip birden fazla hizalama olabilir.
- **Karar:** Geri dönüşte öncelik sırası çapraz, yukarı, sol şeklindedir ve tek hizalama döner.
- **Gerekçe:** Aynı girdi her zaman aynı sonucu verir; testler ve elle çözüm karşılaştırması tutarlı kalır.
