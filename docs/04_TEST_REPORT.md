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

## Çalıştırma Komutları
```bash
pip install -r requirements-dev.txt
ruff check .
pytest -v
```

## Test Sonuçları

| Dosya | Test | Geçen |
|---|---|---|
| `tests/test_health.py` | 1 | 1 |
| `tests/test_alignment.py` | 13 | 13 |
| `tests/test_sequence.py` | 21 | 21 |
| API ve veritabanı testleri | DOLDURUN | DOLDURUN |
| **Toplam** | DOLDURUN | DOLDURUN |

Ruff hata bulmadı. Son yeşil CI koşusu: DOLDURUN

## Bilinen Kısıtlar
- Birden fazla eşit skorlu hizalama varsa yalnızca biri gösterilir.
- Proteine çeviri yalnızca ilk okuma çerçevesini kullanır ve başlangıç kodonu (`ATG`) aramaz.
- `N` gibi belirsiz baz kodları desteklenmez.
- Diziler en fazla 1000 baz olabilir.
