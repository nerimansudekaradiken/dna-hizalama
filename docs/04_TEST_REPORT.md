# Test ve Kalite Güvencesi Raporu

> `DOLDURUN` yazan satırlar ilgili PR birleşince tamamlanır. Teslimden önce bu not silinir.

## Test Stratejisi
- **Birim testleri:** Algoritmalar HTTP ve veritabanından bağımsız sınanır. Beklenen değerler koddan kopyalanmaz, elle hesaplanır.
- **Entegrasyon testleri:** Uç noktalar gerçek HTTP istekleriyle sınanır; başarılı ve hatalı istekler ayrı ayrı denenir.
- **Statik kontrol:** Ruff her push ve PR'da CI üzerinde çalışır.

Hizalama testlerinin (`tests/test_alignment.py`) kapsamı:

| Konu | Ne doğrulanıyor? |
|---|---|
| Elle hesaplanan örnek | `ACGT` / `AGT` için matrisin tamamı, skor, hizalama ve izlenen yol |
| Sınır durumları | Aynı, tamamen farklı ve boş diziler; eşit skorda çapraz yönün seçilmesi |
| Biopython karşılaştırması | 5 farklı puanlamada 40'ar rastgele dizi çiftinde skorlar aynıdır |
| En uzun girdi | 1000 bazlık iki dizi doğru hizalanır |

Dizi analizi testlerinin (`tests/test_sequence.py`) kapsamı:

| Konu | Ne doğrulanıyor? |
|---|---|
| Girdi kontrolü | Boşluk ve küçük harf düzeltilir; boş dizi, `X`, `U`, `-` ve 1001 baz reddedilir; 1000 baz kabul edilir |
| GC oranı | %0, %50, %100 ve yuvarlama gerektiren %33,33 |
| Ters tümleyen | Elle hesaplanan örnek; işlem iki kez yapılınca ilk dizi elde edilir |
| Kodon tablosu | 64 kodonun tamamı vardır, yalnızca `TAA`, `TAG`, `TGA` dur kodonudur |
| Proteine çeviri | İlk dur kodonunda biter, sonda kalan 1-2 baz atlanır |
| Biopython karşılaştırması | 200 rastgele dizide çeviri ve ters tümleyen aynıdır |
| API sözleşmesi | Dönen alan adları `AGENTS.md` ile aynıdır |

API ve veritabanı testlerinin (`tests/test_api.py`) kapsamı:

| Konu | Ne doğrulanıyor? |
|---|---|
| Başarılı istekler | PRD'deki iki örnek; yanıtın tamamı, matris ve yol dahil |
| Hatalı istekler | Geçersiz dizi, eksik alan, sınır dışı puan, bozuk JSON ve bozuk Unicode `422` döner; mesaj hatalı diziyi veya alanı belirtir |
| Geçmiş | Yeniden eskiye sıralanır, en fazla 20 kayıt döner, matrisi içermez; hatalı istek kaydedilmez |
| Veritabanı kesintisi | Analiz ve hizalama çalışmaya devam eder, geçmiş `503` döner; veritabanı açılınca geçmiş düzelir |
| Eşzamanlılık | Boş veritabanına aynı anda gelen 8 istek de `200` alır |

Arayüz testlerinin (`tests/test_web.py`, `tests/web/matrix.test.mjs`) kapsamı:

| Konu | Ne doğrulanıyor? |
|---|---|
| Sayfanın sunulması | Ana sayfa ve kullandığı dosyalar açılır; `/health` ve `/api` çalışmaya devam eder; olmayan adres `404` döner; tarayıcı güncel dosyaları kullanır |
| Hücre açıklaması | Çapraz, yukarı ve sol seçenekleri elle hesaplananla aynıdır; kenar hücrelerde yalnızca geçerli yönler vardır |
| Renklendirme | Renk yönü skorun işaretine, koyuluğu uç değere göre belirlenir |
| Büyük matris | Yalnızca görünen aralık seçilir ve matrisin dışına taşmaz |

Arayüz ayrıca gerçek tarayıcıda (Chromium) ve PostgreSQL ile denendi: hizalama, hücre seçme, hatalı dizi, 1000 bazlık diziler, dizi analizi, geçmişten yeniden hizalama ve 375 piksel genişliğinde telefon görünümü. Bu deneme CI'da çalışmaz.

Her test boş bir veritabanıyla başlar. Testler varsayılan olarak SQLite kullanır; `TEST_DATABASE_URL` verilirse PostgreSQL üzerinde çalışır. Test sonunda bu adresteki `analyses` tablosu silinir, bu yüzden canlı veritabanının adresi verilmemelidir.

## Çalıştırma Komutları
```bash
pip install -r requirements-dev.txt
ruff check .
pytest -v

# Arayüz hesapları (Node.js 22 veya üstü)
node --test tests/web/*.test.mjs

# İsteğe bağlı: testleri PostgreSQL üzerinde çalıştırma
TEST_DATABASE_URL=postgresql://user:password@localhost:5432/testdb pytest -v
```

## Test Sonuçları

| Dosya | Test | Geçen |
|---|---|---|
| `tests/test_health.py` | 1 | 1 |
| `tests/test_alignment.py` | 13 | 13 |
| `tests/test_sequence.py` | 21 | 21 |
| `tests/test_api.py` | 26 | 26 |
| `tests/test_web.py` | 8 | 8 |
| `tests/web/matrix.test.mjs` | 8 | 8 |
| **Toplam** | **77** | **77** |

69 pytest testi hem SQLite hem PostgreSQL 16 ile, 8 arayüz testi Node.js 22 ile geçti. Ruff hata bulmadı. Son yeşil CI koşusu: DOLDURUN

## Bilinen Kısıtlar
- Birden fazla eşit skorlu hizalama varsa yalnızca biri gösterilir.
- Proteine çeviri yalnızca ilk okuma çerçevesini kullanır ve başlangıç kodonu (`ATG`) aramaz.
- `N` gibi belirsiz baz kodları desteklenmez.
- Diziler en fazla 1000 baz olabilir.
- Tarayıcı denemesi otomatik değildir; ileride Playwright ile CI'a eklenebilir.
- Kullanıcı hesabı olmadığı için geçmiş herkese ortaktır.
