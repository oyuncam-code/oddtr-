# ⚽ OddTR - Spor Bahis Veri Analiz Sistemi

OddsPortal.com'dan otomatik veri çekme ve analiz platformu.

## 🏗️ Mimari

```
GitHub Actions (Cron/Manuel)
    ↓ (OddsHarvester + Playwright + SOCKS5 Proxy)
oddsportal.com → JSON verisi
    ↓
GitHub Artifacts (30 gün saklama)
    ↓
Masaüstü Analiz Uygulaması (CustomTkinter) [Aşama 2]
```

## ⚡ Hızlı Başlangıç

### 1. GitHub Secrets Ayarla
Repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

| Secret Adı | Değer |
|------------|-------|
| `PROXY_SERVER` | `socks5://IP:PORT` |

### 2. Manuel Çalıştır
**Actions** → **⚽ OddsHarvester Scraper** → **Run workflow**

### 3. Otomatik Çalışma
Her 2 saatte bir otomatik olarak tetiklenir.

## 📂 Dosya Yapısı

```
oddtr/
├── .github/workflows/
│   └── odds_scraper.yml    # CI/CD pipeline
├── scripts/
│   └── scrape_odds.py      # Çekim betiği
├── requirements.txt         # Python bağımlılıkları
└── README.md
```

## 📊 Çekilen Marketler
- **1X2** — Maç sonucu (Ev/Berabere/Deplasman)
- **BTTS** — Karşılıklı Gol (Her iki takım da gol atar mı?)
- **Over/Under** — 2.5 Alt/Üst gol

## ⚙️ Ortam Değişkenleri

| Değişken | Varsayılan | Açıklama |
|----------|-----------|----------|
| `OH_SPORT` | `football` | Spor dalı |
| `OH_MARKETS` | `1x2,over/under` | Bahis marketleri |
| `OH_CONCURRENCY` | `2` | Eşzamanlı istek |
| `OH_REQUEST_DELAY` | `2.5` | İstekler arası bekleme (sn) |
| `OH_LOCALE` | `de-DE` | Tarayıcı dili |
| `OH_TIMEZONE` | `Europe/Berlin` | Saat dilimi |
