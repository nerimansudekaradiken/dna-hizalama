# Yapay Zeka Kullanım ve Hata Günlüğü

## Kullanılan YZ Araçları

| Görev | Araç | Kullanım amacı |
|---|---|---|
| Konu seçimi | Claude | Proje fikirlerini karşılaştırma, ilk taslak |
| 1. Hizalama algoritması | Cursor (Grok Build) | `src/core/alignment.py`, testleri ve mimari doküman |
| 2. Dizi analizi | Claude | `src/core/sequence.py`, testleri, PRD, bu doküman ve test raporu |
| 3. API ve veritabanı | Claude | `src/api/`, `src/models/`, testleri, mimari dokümanın veritabanı ve API bölümleri |
| 4. Arayüz | Claude | `src/web/`, arayüz testleri, `README.md`, `docker-compose.yml`, mimari doküman ve test raporunun arayüz bölümleri |
| 5. CI, Docker, canlıya alma | Claude | Depo kurulumu, `AGENTS.md`, `Dockerfile`, `ci.yml`, `/health` ve testi, Render ile Neon kurulum adımları, ekip PR'larının incelenmesi |

## Başarılı Prompt Örnekleri

### Örnek 1: Konu seçimi
- **Prompt:** "Aynı zamanda bu projeyi final sınavında anlatmamız gerekiyor, o tarzda kağıtta da anlatabileceğimiz bir şey olması lazım"
- **Sonuç:** YZ, Needleman-Wunsch algoritmasını `GAT` / `GCAT` örneğiyle adım adım çözdü. Uygulamanın yalnızca sonucu değil, skor matrisini ve izlenen yolu da göstermesi bu aşamada kararlaştırıldı.
- **Neden işe yaradı?** Prompt bir özellik değil, bir kısıt veriyordu: "kâğıtta anlatılabilir olmalı".

### Örnek 2: Dizi analizi modülü
- **Prompt:** Ekibin beş kişilik görev dağılımı ve reponun güncel hâli verildi, ardından "2. görevi ben aldım. Benim için üstüme düşen kısmı yapabilir misin" denildi.
- **Sonuç:** YZ, `AGENTS.md` içindeki klasör düzenine, alan adlarına ve 1000 baz sınırına uyan modülü ve testlerini üretti.
- **Neden işe yaradı?** Görevin sınırı belliydi ve YZ, ekibin kurallarını doğrudan repodan okuyabildi.

### Örnek 3: Arayüz
- **Prompt:** Ödev dosyası ve reponun güncel hâli verildi, ardından "Arayüzün tamamı, renkli skor matrisi, README kısmını bu projeye ekler misin baştaki dosyadaki isterlere uy" denildi.
- **Sonuç:** YZ arayüzü, testlerini ve README'yi üretti. Matrisin çiziminde, mimari dokümandaki "uzun dizilerde matrisin tamamını çizmek tarayıcıyı yavaşlatabilir" uyarısını dikkate aldı.
- **Neden işe yaradı?** Kabul ölçütleri PRD'de, API sözleşmesi `AGENTS.md` dosyasında yazılıydı; prompt'ta yeniden anlatmak gerekmedi.

## YZ Hataları ve İnsan Müdahalesi

### Vaka 1: YZ taslağı ekibin kurallarına uymuyordu
- **YZ ne üretti?** İlk taslakta bütün algoritmalar tek dosyadaydı (`src/algorithms.py`), sınır 100 bazdı, alan adı `gc_content` idi ve veritabanı olarak SQLite seçilmişti.
- **Nasıl fark ettik?** Ekip kendi düzenini `AGENTS.md` dosyasında tanımlamıştı: `src/core/sequence.py`, 1000 baz, `gc_percent`, PostgreSQL. YZ'ye güncel repo verilince farklar ortaya çıktı.
- **Nasıl düzelttik?** Taslak olduğu gibi alınmadı; dizi analizi `AGENTS.md` kurallarına göre yeniden yazıldı.
- **Çıkarılan ders:** YZ'den kod istemeden önce güncel repoyu ve kural dosyasını vermek gerekir.

### Vaka 2: Dur kodonundan sonra çeviri devam ediyordu
- **YZ ne üretti?** İlk taslaktaki `translate` fonksiyonu dur kodonunda durmuyordu. `ATGTAAGCC` için `M*` yerine `M*A` döndürüyordu.
- **Nasıl fark ettik?** İlk testte dur kodonu dizinin sonundaydı, bu yüzden hata görünmedi. YZ, modülü yeniden yazarken eski taslağını bu örnekle denedi ve hatayı buldu.
- **Nasıl düzelttik?** Çeviri ilk dur kodonunda bitirildi ve bu örnek `tests/test_sequence.py` dosyasına eklendi.
- **İnsan kontrolü:** Neriman Sude, `ATGTAAGCC` dizisini canlı sitede denedi ve protein sonucunun `M*` olduğunu gördü. PR: https://github.com/nerimansudekaradiken/dna-hizalama/pull/4

### Vaka 3: Testler geçiyordu ama gerçek sunucuda iki hata çıktı
- **YZ ne üretti?** API ve veritabanı kodunun ilk sürümünde 59 testin tamamı geçiyordu. Buna rağmen iki hata vardı: Boş veritabanına aynı anda gelen ilk isteklerin bazıları `503` alıyordu. Dizide bozuk bir Unicode karakteri (`\ud800`) olduğunda `422` yerine `500` dönüyordu.
- **Nasıl fark edildi?** YZ, uygulamayı gerçek PostgreSQL ile çalıştırıp aynı anda 8 istek ve bozuk girdiler gönderdi. Logda `UniqueViolation` hatası görüldü: istekler aynı tabloyu aynı anda oluşturmaya çalışıyordu.
- **Nasıl düzeltildi?** Tablo oluşturma bir kilitle (`Lock`) korundu. Hata mesajındaki bozuk karakter `?` ile değiştirildi. Her iki durum için `tests/test_api.py` dosyasına test eklendi; testler düzeltmeden önce kalıyor, sonra geçiyor.
- **Çıkarılan ders:** Testlerin geçmesi yeterli değildir; uygulama canlıdakine benzer bir ortamda da denenmelidir.
- **İnsan kontrolü:** Burak testleri kendi bilgisayarında çalıştırdı, 61 test geçti. PR: https://github.com/nerimansudekaradiken/dna-hizalama/pull/6

### Vaka 4: Arayüz kısa dizide doğru, uzun dizide bozuk görünüyordu
- **YZ ne üretti?** Hücre açıklamasındaki toplama işlemi için sabit genişlikte bir sütun ayrılmıştı. `GAT` / `GCAT` örneği düzgündü, ancak 1000 bazlık dizilerde `-146 − 1 = -147` işlemi iki satıra bölünüyordu.
- **Nasıl fark edildi?** Testlerin tamamı geçiyordu. YZ sayfayı gerçek tarayıcıda 1000 bazlık dizilerle açıp ekran görüntüsünü inceleyince sorun görüldü.
- **Nasıl düzeltildi?** Sütun genişliği içeriğe göre belirlendi. Negatif puanlar da elle çözümdeki gibi `-146 + (-1)` biçiminde yazıldı.
- **Çıkarılan ders:** Otomatik testler görünümü denetlemez; arayüz en uzun girdiyle ve gözle de kontrol edilmelidir.
- **İnsan kontrolü:** Sıla, 200 bazlık iki diziyi kendi bilgisayarında hizaladı ve F(34, 53) hücresindeki işlemlerin tek satırda, doğru göründüğünü gördü. PR: https://github.com/nerimansudekaradiken/dna-hizalama/pull/8
