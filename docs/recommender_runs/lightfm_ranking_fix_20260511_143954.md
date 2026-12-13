# LightFM Ranking Evaluation Fix - 2026-05-11

## Sorun

`hybrid_lightfm` ranking metriklerinde `n_users_evaluated=0` gorunuyordu. Bunun nedeni veri kucuklugu degil, LightFM `predict` cagrisinda `user_ids` parametresinin tekil sayi olarak verilmesiydi.

LightFM tum item'lar icin skor uretilirken `user_ids` ve `item_ids` dizilerinin ayni uzunlukta olmasini bekliyor. Eski kodda `item_ids` dizi, `user_ids` ise tekil `numpy.int64` olarak gittigi icin evaluator kullanicilari sessizce atliyordu.

## Duzeltme

`recommender/app/models/hybrid.py` icinde `user_idx`, item sayisi kadar tekrar eden bir array'e cevrildi:

```python
user_ids = np.full(item_ids.shape, user_idx, dtype=np.int32)
```

## Yeni Pilot Veri Metrikleri

| Metrik | Deger |
| --- | ---: |
| Kullanici | 11 |
| Ilan | 54 |
| Etkilesim | 226 |
| LightFM n_users_evaluated | 10 |
| LightFM Precision@5 | 0.02 |
| LightFM Recall@5 | 0.05 |
| LightFM NDCG@5 | 0.02372 |
| LightFM HitRate@5 | 0.10 |
| LightFM MRR | 0.034286 |
| LightFM RMSE | 2.644752 |
| Collaborative SVD RMSE | 1.698929 |
| Content-Based Category Precision@5 | 0.93 |

## Poster Yorumu

Bu metrikler pilot veri uzerinden uretilmistir. Veri hacmi kucuk oldugu icin nihai akademik basari iddiasi olarak degil, gercek PAUMarket verisinin LightFM pipeline'inda degerlendirilebildigini gosteren pilot sonuc olarak sunulmalidir.

