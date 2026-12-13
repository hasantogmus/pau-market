# PAUMarket Recommender Metrik Özeti

Bu dosya, poster ve sunumda metrikleri doğru çerçevelemek için hazırlanmıştır.

## 1. Gerçek Pilot Veri

Gerçek pilot veri, PAUMarket arayüzünden toplanan gerçek kullanıcı akışını temsil eder.
Bu veri başarı iddiasından çok, canlı sistemdeki `export -> train -> metrics` pipeline'ının çalıştığını göstermek için kullanılmalıdır.

| Alan | Değer |
| --- | ---: |
| Kullanıcı | 11 |
| İlan | 54 |
| Etkileşim | 226 |
| Train / Test | 200 / 26 |
| LightFM Precision@5 | 0.200000 |
| LightFM Recall@5 | 0.166667 |
| LightFM NDCG@5 | 0.157824 |
| LightFM HitRate@5 | 0.500000 |
| LightFM RMSE | 2.676608 |
| Değerlendirilen sıcak kullanıcı | 2 |

Not: Pilot veri çok küçük olduğu için bu metrikler nihai başarı iddiası olarak sunulmamalıdır. Özellikle sadece 2 sıcak kullanıcı değerlendirildiği için sonuçlar oynaktır.

## 2. Simülasyon Ölçek Testi - 250 Kullanıcı / 180 İlan

Bu veri gerçek pilot veri değildir. Amaç, daha büyük hacimde LightFM pipeline'ının çalışmasını ve model davranışını gözlemlemektir.

| Alan | Değer |
| --- | ---: |
| Kullanıcı | 250 |
| İlan | 180 |
| Etkileşim | 12,425 |
| Train / Test | 9,940 / 2,485 |
| LightFM Precision@5 | 0.045205 |
| LightFM Recall@5 | 0.152626 |
| LightFM NDCG@5 | 0.102007 |
| LightFM HitRate@5 | 0.219178 |
| LightFM RMSE | 1.831187 |
| Değerlendirilen sıcak kullanıcı | 146 |

## 3. Simülasyon Ölçek Testi - 500 Kullanıcı / 300 İlan

Bu daha büyük test, problem zorlaştığında modelin davranışını görmek için üretildi.
Metriklerin 250 kullanıcı testine göre düşmesi normaldir; daha fazla ilan, top-5 içinde doğru ilanın yakalanmasını zorlaştırır.

| Alan | Değer |
| --- | ---: |
| Kullanıcı | 500 |
| İlan | 300 |
| Etkileşim | 26,891 |
| Train / Test | 21,512 / 5,379 |
| LightFM Precision@5 | 0.018557 |
| LightFM Recall@5 | 0.054811 |
| LightFM NDCG@5 | 0.038085 |
| LightFM HitRate@5 | 0.089347 |
| LightFM RMSE | 2.038045 |
| Değerlendirilen sıcak kullanıcı | 291 |

## 4. Content-Based Benchmark

Mercari C2C ürün verisiyle eğitilen içerik tabanlı NLP tarafında kategori benzerliği ölçümü:

| Alan | Değer |
| --- | ---: |
| Category Precision@5 | 0.93 |
| Örnek sayısı | 500 |
| Karşılaştırma sayısı | 2,500 |

## Poster İçin Kısa Yazım

Gerçek pilot veri: 11 kullanıcı, 54 ilan, 226 etkileşim. Canlı PAUMarket akışından alınan veriyle export, eğitim ve metrik pipeline'ı doğrulandı.

Simülasyon ölçek testi: 250 kullanıcı, 180 ilan, 12.4K etkileşim ve ayrıca 500 kullanıcı, 300 ilan, 26.9K etkileşim ile daha büyük veri hacminde LightFM davranışı gözlemlendi.

Önemli not: Simülasyon verisi gerçek kullanıcı başarısı iddiası değildir; ölçek ve model davranışı testi olarak kullanılmıştır.

Metrik açıklaması: Precision@5, Recall@5, HitRate@5 ve NDCG@5 önerilen ilk 5 ilanın kullanıcı ilgisiyle ne kadar eşleştiğini; RMSE ise skor tahmin hatasını ölçer.
