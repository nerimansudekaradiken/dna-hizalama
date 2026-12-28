# Ürün Gereksinim Dokümanı (PRD)

## Problem
Dizi hizalama, hesaplamalı biyolojinin temel konularından biridir. Hazır araçlar çoğunlukla yalnızca sonucu gösterir. Algoritmayı yeni öğrenen bir öğrenci, skor matrisinin nasıl dolduğunu ve sonuca hangi yoldan ulaşıldığını göremez; elle çözdüğü örneği kontrol etmekte zorlanır. GC oranı, ters tümleyen ve proteine çeviri gibi basit işlemler için de ayrı araçlar kullanması gerekir.

Bu ürün, hizalamayı ara adımlarıyla gösterir ve temel dizi analizlerini aynı yerde sunar.

## Hedef Kitle
- **Öğrenciler:** Hesaplamalı biyoloji dersinde elle çözdüğü örneği kontrol etmek isteyenler
- **Öğretim elemanları:** Derste algoritmayı canlı örnekle göstermek isteyenler

Ürün eğitim amaçlıdır; klinik veya araştırma amaçlı analiz için tasarlanmamıştır.

## Kullanıcı Hikayeleri
- Bir öğrenci olarak, iki DNA dizisini hizalamak istiyorum; böylece ne kadar benzediklerini görürüm.
- Bir öğrenci olarak, skor matrisini ve izlenen yolu renkli görmek istiyorum; böylece elle çözümümü kontrol ederim.
- Bir öğrenci olarak, eşleşme, uyuşmazlık ve boşluk puanlarını değiştirmek istiyorum; böylece sonuca etkilerini anlarım.
- Bir öğrenci olarak, bir dizinin GC oranını, ters tümleyenini ve protein karşılığını görmek istiyorum; böylece temel analizleri tek yerde yaparım.
- Bir kullanıcı olarak, hatalı dizi girdiğimde sorunun ne olduğunu görmek istiyorum; böylece girdimi düzeltirim.
- Bir kullanıcı olarak, önceki analizleri görmek istiyorum; böylece aynı dizileri yeniden girmem gerekmez.

## MVP Kapsamı

| Özellik | Kabul ölçütü |
|---|---|
| Hizalama (Needleman-Wunsch) | `GAT` ile `GCAT`, +1 / -1 / -2 puanlarıyla `G-AT` / `GCAT` olarak hizalanır ve skor 1 olur |
| Skor matrisi | Tüm hücreler gösterilir, izlenen yol renklendirilir |
| Dizi analizi | `ATGGCCTAA` için GC oranı %44,44, ters tümleyen `TTAGGCCAT`, protein `MA*` olur |
| Girdi kontrolü | Yalnızca A, C, G, T kabul edilir. Boş, 1000 bazdan uzun veya geçersiz karakterli dizide açıklamalı `422` hatası döner |
| Geçmiş | Önceki analizler listelenir |
| Sistem durumu | `GET /health` adresi `200` döner |

Proteine çeviri ilk bazdan başlar ve ilk dur kodonunda (`*`) biter.

## Kapsam Dışı
- Kullanıcı hesabı ve kişiye özel geçmiş
- FASTA dosyası yükleme
- RNA ve protein dizilerinin hizalanması
- Yerel hizalama (Smith-Waterman) ve çoklu dizi hizalama
- Başlangıç kodonu arama ve altı okuma çerçevesinin tamamını çevirme
- 1000 bazdan uzun diziler
- Mobil uygulama
