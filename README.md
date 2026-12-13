# PAUMarket — Kampüs İçi Hibrit Öneri Destekli C2C Pazaryeri

![ASP.NET Core](https://img.shields.io/badge/ASP.NET%20Core-8.0-512BD4?style=for-the-badge&logo=dotnet&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-Python%203.10-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-2022-CC2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![LightFM](https://img.shields.io/badge/LightFM-Hybrid%20RecSys-FF6F00?style=for-the-badge)

**PAUMarket**, Pamukkale Üniversitesi öğrencileri için geliştirilmiş; kurumsal e-posta doğrulaması (`@posta.pau.edu.tr`), gerçek zamanlı mesajlaşma (SignalR), ilan moderasyonu, anlaşma/satış yaşam döngüsü ve **LightFM tabanlı hibrit öneri motoru** sunan tam yığın (full-stack) bir C2C kampüs pazaryeri platformudur.

Genel amaçlı ikinci el platformlarındaki güven, coğrafi dağınıklık ve alakasız ürün karmaşası problemlerini; kapalı devre üniversite doğrulaması ve davranış ağırlıklı makine öğrenmesi öneri mimarisiyle çözer.

---

## Ekran Görüntüleri

| Ana Sayfa & Kampüs Vitrini | Öneri Sistemi — Sana Özel Öneriler |
| :---: | :---: |
| ![Ana Sayfa](docs/screenshots/home.png) | ![Öneri Sistemi](docs/screenshots/recommendations.png) |
| *PAÜ doğrulamalı kampüs pazarı hero alanı ve öne çıkan ilanlar* | *Açıklanabilir öneri nedenleriyle kişiselleştirilmiş hibrit vitrin* |

| En Yeni İlanlar & Filtreleme | Akıllı Arama Deneyimi |
| :---: | :---: |
| ![En Yeni İlanlar ve Filtreleme](docs/screenshots/listings-feed.png) | ![Akıllı Arama Sonuçları](docs/screenshots/smart-search.png) |
| *Kategori, ürün durumu ve fiyat aralığı filtreleri ile ilan akışı* | *Türkçe karakter ve yazım hatası toleranslı arama sonuçları* |

### Gerçek Zamanlı Mesajlaşma & Anlaşma Yönetimi

![Gerçek Zamanlı Mesajlaşma](docs/screenshots/messages.png)
*SignalR destekli canlı sohbet, anlaşma isteği durumu ve güvenli kampüs buluşması hatırlatıcıları*

---

## Sistem Mimarisi

Platform; istemci, çekirdek API, veritabanı, medya depolama ve makine öğrenmesi mikroservisinin birbirinden izole ama eşgüdümlü çalıştığı mikroservis-hazır bir mimariyle tasarlanmıştır:

```mermaid
flowchart LR
    Client["React + Vite Client<br/>(Port 5173)"]
    API["ASP.NET Core 8 Web API<br/>(Port 5251 · JWT · SignalR)"]
    DB[("SQL Server 2022<br/>(Port 1433 · EF Core)")]
    Cloud["Cloudinary<br/>(Görsel Depolama)"]
    Rec["FastAPI Recommender<br/>(Port 8000 · LightFM / SVD / TF-IDF)"]
    Pipeline["Nightly Retrain Pipeline<br/>(recommender/egitim_pipeline.py)"]

    Client -- "REST API / SignalR (/chathub)" --> API
    API -- "EF Core / SQL" --> DB
    API -- "Upload / CDN" --> Cloud
    API -- "HTTP GET /recommend/by-user-id/{id}" --> Rec
    Pipeline -- "dbo.Interactions + Listings okuma" --> DB
    Pipeline -- "Atomik model kaydı + POST /admin/reload-model" --> Rec
```

### Servisler ve Varsayılan Portlar

| Bileşen | Teknoloji | Dizin | Varsayılan Adres |
| :--- | :--- | :--- | :--- |
| **Frontend** | React 19, Vite, Tailwind CSS, SignalR Client | `PauMarket.Client/` | `http://localhost:5173` |
| **Backend API** | ASP.NET Core 8, EF Core, JWT, SignalR, Swagger | `backend/src/PauMarket.API/` | `http://localhost:5251` |
| **Recommender** | Python 3.10, FastAPI, LightFM, Surprise SVD, scikit-learn | `recommender/` | `http://localhost:8000` |
| **Veritabanı** | Microsoft SQL Server 2022 | `docker-compose.yml` | `localhost:1433` |

---

## Öne Çıkan Özellikler

- **Kurumsal Kimlik Doğrulama & Güven:** Yalnızca `@posta.pau.edu.tr` e-postaları ile kayıt, e-posta doğrulama kodu, şifre sıfırlama, JWT tabanlı oturum yönetimi ve bölüm/sınıf bazlı kampüs güven profili.
- **Uçtan Uca İlan ve Satış Yaşam Döngüsü:** Cloudinary entegrasyonlu çoklu görsel yükleme, ilan moderasyonu (Admin onay akışı), anlaşma isteği (deal request) gönderme/kabul etme, satıldı işaretleme ve satıcı değerlendirme (review/rating).
- **Gerçek Zamanlı Mesajlaşma:** SignalR (`/chathub`) ile anlık mesajlaşma, okunmamış mesaj takibi ve sohbet geçmişi.
- **Canlı Etkileşim Takibi:** Görüntüleme (1 saatlik throttle ile), mesajlaşma, favorileme, anlaşma ve satın alma olaylarının `dbo.Interactions` tablosunda kayıt altına alınması.
- **Docker Compose Orkestrasyonu:** SQL Server healthcheck, servis bağımlılıkları ve tüm bileşenlerin tek komutla ayağa kaldırılması.

---

## Öneri Sistemi Mimarisi (Recommender System)

PAUMarket, ağır matris faktörizasyonu hesaplamalarını ana ASP.NET Core iş yükünden izole etmek için öneri motorunu ayrı bir **FastAPI** mikroservisi olarak çalıştırır.

### 1. LightFM Hibrit Yapısı

- **Ana Model (`recommender/app/models/hybrid.py`):** Implicit feedback ile sıralama optimizasyonu yapan **LightFM (`loss="warp"`, `no_components=64`, `epochs=30`)** modelini kullanır.
- **Metadata-Aware Item Features:** Her ilan için yalnızca kimlik vektörü (`identity`) değil, aynı zamanda one-hot kodlanmış **kategori özellikleri** (`[I_items | OneHot(category)]`) matrise eklenir. Bu sayede yeni veya az etkileşim almış ilanlar da kategori sinyali üzerinden önerilebilir.
- **Çoklu Model Kıyaslama Altyapısı:** Servis içinde akademik benchmark ve değerlendirme (`GET /metrics`) için **Content-Based (TF-IDF + Cosine Similarity)** ve **Collaborative Filtering (Surprise SVD)** modelleri de yer alır; canlı akışta anahtarlamalı (switching) hibrit orkestratör (`HybridRecommender`) çalışır.

### 2. Etkileşim Ağırlıkları (Implicit Feedback)

Kullanıcıların platformdaki her davranışı farklı niyet gücüyle `dbo.Interactions` tablosuna yazılır ve eğitim sırasında örnek ağırlığı (`sample_weight`) olarak modele aktarılır (`InteractionType.cs` ve `paumarket_preprocessor.py`):

| Etkileşim Türü (`InteractionType`) | Event Kodu | Ağırlık (`Weight`) | Anlam |
| :--- | :---: | :---: | :--- |
| `View` | `1` | `1.0` | İlan detayını görüntüleme |
| `Message` | `2` | `2.0` | Satıcıya mesaj gönderme |
| `Favorite` | `3` | `3.0` | İlanı favorilere ekleme |
| `DealRequest` | `4` | `4.0` | Anlaşma isteği gönderme |
| `DealAccepted` | `6` | `4.5` | Anlaşma isteğinin kabul edilmesi |
| `Purchase` | `5` | `5.0` | Satışın tamamlanması |

Buna ek olarak .NET tarafındaki [`RecommendationService.cs`](backend/src/PauMarket.API/Services/RecommendationService.cs), modelin bir sonraki eğitim döngüsünü beklemeden kullanıcının son etkileşimlerini zaman sönümlemesi (recency boost) ile skorlayarak anlık canlı sinyalleri de öneri listesine harmanlar.

### 3. Cold-Start Fallback Mantığı

E-ticaret platformlarındaki soğuk başlangıç (yeni kullanıcı veya Python servisinin geçici erişilememesi) senaryoları iki katmanlı bir kalkan ile yönetilir:

1. **Python Switching Eşiği (`COLD_START_THRESHOLD = 5`):** Etkileşim sayısı eşik değerinin altında kalan veya eğitim haritasında yer almayan kullanıcılar için recommender servisi bilinçli olarak boş liste / `404` döner ve kontrolü C# fallback katmanına devreder.
2. **Backend 3 Aşamalı Fallback (`GetColdStartRecommendationsAsync`):**
   - **Aşama 1 — Onboarding Tercihleri:** Kullanıcının kayıt sonrası seçtiği `PreferredCategories` alanına uyan aktif ve onaylı ilanlar getirilir.
   - **Aşama 2 — Kampüs Güven Sinyalleri:** Kota dolmazsa aynı bölüm (`Department`) veya sınıf (`Grade`) seviyesindeki PAÜ öğrencilerinin ilanları öne çıkarılır.
   - **Aşama 3 — Güncel Vitrin Doldurma:** Hâlâ eksik slot kalırsa sistemdeki en yeni onaylı aktif ilanlarla liste tamamlanır.

### 4. Otomatik Yeniden Eğitim (Nightly Retraining Pipeline)

Kullanıcı etkileşimleri `dbo.Interactions` tablosunda birikir. İki farklı yeniden eğitim akışı desteklenir:

1. **Zamanlanmış Gece Pipeline'ı (`recommender/egitim_pipeline.py`):**
   - `dbo.Interactions`, `dbo.Users` ve `dbo.Listings` tablolarından güncel veriyi çeker,
   - LightFM `Dataset` kullanıcı/ilan haritasını yeniden oluşturur ve modeli eğitir,
   - Eski modelleri `recommender/model_backups/` altına yedekleyip yeni model paketini ve `model_metadata.json` dosyasını **atomik** olarak diske yazar,
   - Çalışan FastAPI servisine `POST /admin/reload-model` çağrısı yaparak sıfır kesintiyle bellekteki modeli günceller (`GET /health/model-status` ile doğrulanabilir).
2. **CSV Export & API Retrain Akışı (`recommender/scripts/export_and_train_paumarket.sh`):**
   - Backend'in `/api/recommender-export/interactions` ve `/api/recommender-export/listings` endpointlerinden admin JWT ile veriyi dışa aktarır ve `POST /train?source=paumarket` üzerinden eğitimi tetikleyip `GET /metrics` sonuçlarını raporlar.

---

## Hızlı Başlangıç (Docker Compose)

### 1. Ortam Değişkenlerini Hazırla

Projede çalışma zamanı secret’ları `.env` ile yönetilir. Yeni kurulumda proje kök dizininde:

```bash
cd pau-market
cp .env.example .env
```

Sonra `.env` içindeki şu alanları kendi ortamına göre doldur:

- `MSSQL_SA_PASSWORD`
- `JWT_KEY`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

> **Hızlı Lokal Test İpucu:** E-posta sunucusu (SMTP) yapılandırmadan doğrudan kayıt/giriş test etmek veya örnek ilanlarla vitrini dolu başlatmak için `.env` içinde şu iki ayarı açabilirsin:
> ```env
> EMAIL_VERIFICATION_AUTO_VERIFY=true
> SEED_ENABLE_DEMO_LISTINGS=true
> ```

### 2. Tüm Sistemi Docker ile Ayağa Kaldır

```bash
cd pau-market
docker compose up -d --build
```

Durumu kontrol etmek için:

```bash
docker compose ps
```

Log izlemek için:

```bash
docker compose logs -f
```

Kapatmak için:

```bash
docker compose down
```

### 3. Test Kullanıcısı ve Örnek Veri (Seed) Akışı

Sistemi ayağa kaldırdıktan sonra hemen test edebileceğin üç farklı yol vardır:

- **Yerleşik Demo Admin Hesabı (`SEED_ENABLE_DEMO_LISTINGS=true`):**
  Backend geliştirme ortamında ilk kez başlarken veritabanı boşsa otomatik olarak 12 örnek ilan ve aşağıdaki doğrulanmış admin hesabını oluşturur:
  - **E-posta:** `system@posta.pau.edu.tr`
  - **Şifre:** `PauMarket2026!`
  - **Rol:** `Admin` (`IsEmailVerified = true`)
- **Pilot Simülasyon Verisi Endpointi (`POST /api/seed/pilot-data`):**
  Etkileşim sayısı 1000'in altındaysa Swagger (`http://localhost:5251/swagger`) veya `curl` üzerinden çağrılabilir; 50 doğrulanmış öğrenci hesabı (`ogrenci{i}_{random}@posta.pau.edu.tr`, şifre: `PauMarket2026!`), 200 ilan ve 2000 etkileşim üretir.
- **Python CSV Seed Scripti (`recommender/seed.py`):**
  `lightfm_egitim_verisi.csv` dosyasından toplu ilan ve sentetik etkileşim üretir. Not: `recommender/seed.py` kullanıcı hesabı oluşturmaz; kayıtları veritabanında mevcut `UserId` 2–5 kullanıcılarına bağlar.

---

## Geliştirme ve Manuel Çalıştırma

### Sadece Backend / Frontend Yeniden Build Etmek

Kod değişikliklerinden sonra çoğu durumda şu komut yeterlidir:

```bash
cd pau-market
docker compose up -d --build backend frontend
```

### Manuel Çalışma (Container Dışı)

#### Frontend

```bash
cd pau-market/PauMarket.Client
npm install
npm run dev
```

#### Backend

```bash
cd pau-market/backend/src/PauMarket.API
dotnet build
dotnet run
```

#### Recommender

```bash
cd pau-market/recommender
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Gece Yeniden Eğitim Görevini Kurma (Windows Task Scheduler)

Yerel Windows makinede gece 03:00 görevi kurmak için:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\register_nightly_retrain.ps1
```

Farklı saat veya Python yolu ile:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\register_nightly_retrain.ps1 -RunAt "02:30" -PythonExe "C:\Python310\python.exe"
```

---

## Kalite Kontrolleri & Doğrulama Komutları

Frontend kalite kontrolleri:

```bash
cd pau-market/PauMarket.Client
npm run lint
npm run build
```

Backend kalite kontrolü:

```bash
cd pau-market
dotnet build backend/src/PauMarket.API/PauMarket.API.csproj
```

Compose doğrulaması:

```bash
cd pau-market
docker compose config
```

---

## Önemli Dosyalar ve Dokümantasyon

- [docker-compose.yml](docker-compose.yml) — Tüm servislerin orkestrasyonu
- [.env.example](.env.example) — Ortam değişkenleri şablonu
- [backend/src/PauMarket.API/Program.cs](backend/src/PauMarket.API/Program.cs) — Backend başlangıç, DI ve demo seed yapılandırması
- [backend/src/PauMarket.API/Services/RecommendationService.cs](backend/src/PauMarket.API/Services/RecommendationService.cs) — Hibrit öneri orkestrasyonu ve 3 aşamalı cold-start fallback
- [recommender/app/main.py](recommender/app/main.py) — FastAPI recommender servisi giriş noktası
- [recommender/egitim_pipeline.py](recommender/egitim_pipeline.py) — LightFM gece yeniden eğitim pipeline'ı
- [recommender/seed.py](recommender/seed.py) — CSV tabanlı toplu ilan/etkileşim seed scripti
- [docs/project_requirements.md](docs/project_requirements.md) — Gereksinimler ve tez kapsamı
- [docs/smoke_test_checklist.md](docs/smoke_test_checklist.md) — Uçtan uca smoke test kontrol listesi
- [docs/project_audit_report.md](docs/project_audit_report.md) — Proje teknik denetim raporu
- [docs/recommender_system_report.md](docs/recommender_system_report.md) — Öneri sistemi teknik raporu
- [docs/recommender_math_defense.md](docs/recommender_math_defense.md) — Öneri sistemi matematiksel savunma dokümanı

## Notlar

- Root `.env` dosyası, eğitilmiş `.pkl` modelleri ve `*_log.txt` / `*.log` dosyaları `.gitignore` ile Git takibinin dışında tutulur.
- Backend CORS yapılandırması `.env` / `appsettings` tabanlı whitelist kullanır.
- `npm run build` sırasında büyük bundle uyarısı görülebilir; bu build’i kırmaz.
