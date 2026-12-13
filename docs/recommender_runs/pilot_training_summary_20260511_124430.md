# PAUMarket Pilot Recommender Run - 2026-05-11

## Calistirilan Akis

- Mevcut veritabani yedegi alindi: `backups/PauMarketDb_pilot_20260511_124430.bak`
- Eski PAUMarket CSV ve metrikleri yedeklendi: `docs/recommender_runs/*before_pilot_20260511_124430*`
- Backend admin export endpointlerinden yeni pilot CSV'leri alindi.
- Recommender `source=paumarket` ile yeniden egitildi.
- Yeni metrik dosyasi kaydedildi: `docs/recommender_runs/evaluation_metrics_after_pilot_20260511_124430.json`

## Pilot Veri Ozeti

| Metrik | Deger |
| --- | ---: |
| Kullanicilar | 11 |
| Ilanlar | 54 |
| On-isleme sonrasi etkilesimler | 226 |
| Train etkilesimleri | 200 |
| Test etkilesimleri | 26 |
| Sparsity | %79.4613 |

## Etkilesim Dagilimi

| Etkilesim | Adet |
| --- | ---: |
| Goruntuleme | 110 |
| Favori | 70 |
| Mesaj | 23 |
| Anlasma istegi | 12 |
| Kabul edilen anlasma | 11 |

## Metrik Sonuclari

| Model | Metrik | Deger |
| --- | --- | ---: |
| Content-Based benchmark | Category Precision@5 | 0.93 |
| Collaborative SVD | RMSE | 1.70291 |
| Collaborative SVD | Ranking Precision/Recall/HitRate | 0.0 |
| Hybrid LightFM | RMSE | 2.766955 |
| Hybrid LightFM | Ranking Precision/Recall/HitRate | Degerlendirilemedi / 0.0 |

## Yorum

Bu kosu, PAUMarket'in gercek pilot verisini export edip model egitimine sokabildigini kanitlar. Ancak veri hacmi henuz kucuk oldugu icin ranking metrikleri guvenilir bir akademik performans tablosu olarak kullanilmamali. Pilot veri, sunumda "canli platform verisiyle egitim pipeline'i calisiyor" kaniti olarak anlatilmali.

Poster icin en mantikli ayrim:

- Recommender modelinin matematiksel/dogruluk kaniti: daha buyuk benchmark egitimi ve LightFM/SVD metrikleri.
- PAUMarket'e entegrasyon kaniti: bu pilot kosu, 11 kullanici, 54 ilan, 226 etkilesim ve canli export-train-metrics akisi.

