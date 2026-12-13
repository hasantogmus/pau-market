# Old PAUMarket Export Metrics After LightFM Fix - 2026-05-11

## Veri Ozeti

| Metrik | Deger |
| --- | ---: |
| Kullanici | 103 |
| Ilan | 214 |
| Etkilesim | 1946 |
| Train | 1556 |
| Test | 390 |
| Sparsity | %91.3211 |

## LightFM Sonuclari

| Metrik | Deger |
| --- | ---: |
| n_users_evaluated | 101 |
| Precision@5 | 0.015842 |
| Recall@5 | 0.022041 |
| NDCG@5 | 0.022159 |
| HitRate@5 | 0.079208 |
| MRR | 0.061515 |
| RMSE | 3.624883 |

## SVD Karsilastirma

| Metrik | Deger |
| --- | ---: |
| Precision@5 | 0.021782 |
| Recall@5 | 0.031223 |
| HitRate@5 | 0.108911 |
| RMSE | 0.899302 |

## Content-Based Benchmark

| Metrik | Deger |
| --- | ---: |
| Category Precision@5 | 0.93 |

## Not

Bu kosu, pilot veri toplanmadan onceki daha buyuk PAUMarket export CSV'leriyle ve LightFM ranking bug fix sonrasinda yeniden alinmistir. `n_users_evaluated` artik 0 degil, 101'dir.

