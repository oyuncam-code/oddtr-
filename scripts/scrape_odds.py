#!/usr/bin/env python3
"""
OddsHarvester Wrapper Script
=============================
GitHub Actions üzerinde OddsHarvester CLI'yi çalıştırmak için
yardımcı betik. Tarih hesaplama, dosya adlandırma ve hata
yönetimini sağlar.

Tüm temel yapılandırma OH_* ortam değişkenlerinden okunur.
Sadece dinamik parametreler (tarih, çıktı dosyası) bu betik
tarafından ayarlanır.
"""

import subprocess
import sys
import os
from datetime import datetime, timezone
from pathlib import Path


def get_scrape_date() -> str:
    """Çekilecek tarihi belirle. DATE_OVERRIDE varsa onu kullan."""
    override = os.environ.get("DATE_OVERRIDE", "").strip()
    if override:
        # Format doğrulaması
        try:
            datetime.strptime(override, "%Y%m%d")
            return override
        except ValueError:
            print(f"[UYARI] Geçersiz tarih formatı: '{override}', bugünün tarihi kullanılıyor.")

    return datetime.now(timezone.utc).strftime("%Y%m%d")


def build_command(scrape_date: str, output_path: str) -> list[str]:
    """OddsHarvester CLI komutunu oluştur."""
    cmd = [
        "oddsharvester", "upcoming",
        "-d", scrape_date,
        "-o", output_path,
    ]

    # Preview-only modu (hızlı çekim, sadece ortalama oranlar)
    preview = os.environ.get("PREVIEW_ONLY", "false").lower()
    if preview == "true":
        cmd.append("--preview-only")

    return cmd


def print_config(scrape_date: str, output_path: str):
    """Mevcut yapılandırmayı ekrana yazdır."""
    print("=" * 60)
    print("  ⚽ OddsHarvester Scraper - Başlatılıyor")
    print("=" * 60)
    print(f"  📅 Tarih       : {scrape_date}")
    print(f"  🏟️  Spor        : {os.environ.get('OH_SPORT', 'Belirtilmemiş')}")
    print(f"  📈 Marketler   : {os.environ.get('OH_MARKETS', 'Belirtilmemiş')}")
    print(f"  📁 Format      : {os.environ.get('OH_FORMAT', 'json')}")
    print(f"  💾 Çıktı       : {output_path}")
    print(f"  🌍 Locale      : {os.environ.get('OH_LOCALE', 'Belirtilmemiş')}")
    print(f"  🕐 Timezone    : {os.environ.get('OH_TIMEZONE', 'Belirtilmemiş')}")
    print(f"  🔀 Concurrency : {os.environ.get('OH_CONCURRENCY', '3')}")
    print(f"  ⏱️  Delay       : {os.environ.get('OH_REQUEST_DELAY', '1.0')}s")
    print(f"  🔒 Proxy       : {'✅ Aktif' if os.environ.get('OH_PROXY_URL') else '❌ Yok'}")
    print(f"  👁️  Headless    : {os.environ.get('OH_HEADLESS', 'false')}")
    preview = os.environ.get("PREVIEW_ONLY", "false").lower() == "true"
    print(f"  ⚡ Preview     : {'✅ Açık (hızlı mod)' if preview else '❌ Kapalı (tam veri)'}")
    print("=" * 60)


def run_scraper():
    """Ana çalıştırma fonksiyonu."""
    # Tarih hesapla
    scrape_date = get_scrape_date()

    # Çıktı dizinini oluştur
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    output_dir = Path("data/upcoming")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Çıktı dosya yolunu OH_FILE_PATH env ile set et
    output_path = str(output_dir / f"odds_{timestamp}")
    os.environ["OH_FILE_PATH"] = output_path

    # Yapılandırmayı göster
    print_config(scrape_date, output_path)

    # Komutu oluştur
    cmd = build_command(scrape_date, output_path)
    print(f"\n[KOMUT] {' '.join(cmd)}\n")

    # Çalıştır
    try:
        result = subprocess.run(
            cmd,
            timeout=18000,  # 5 saat max timeout
            check=False,
        )

        if result.returncode != 0:
            print(f"\n[HATA] oddsharvester çıkış kodu: {result.returncode}")
            sys.exit(1)

        # Üretilen dosyaları listele
        print("\n" + "=" * 60)
        print("  ✅ Çekim Tamamlandı!")
        print("=" * 60)

        data_files = list(Path("data").rglob("*.*"))
        if data_files:
            print("\n  📁 Üretilen dosyalar:")
            for f in data_files:
                size_kb = f.stat().st_size / 1024
                print(f"     • {f} ({size_kb:.1f} KB)")
        else:
            print("\n  ⚠️  Hiç dosya üretilmedi!")

    except subprocess.TimeoutExpired:
        print("\n[HATA] İşlem zaman aşımına uğradı (5 saat)!")
        print("[BİLGİ] Daha hızlı sonuç için PREVIEW_ONLY=true kullanabilirsiniz.")
        sys.exit(1)

    except FileNotFoundError:
        print("\n[HATA] 'oddsharvester' komutu bulunamadı!")
        print("[BİLGİ] 'pip install oddsharvester' ile yükleyin.")
        sys.exit(1)

    except KeyboardInterrupt:
        print("\n[BİLGİ] İşlem kullanıcı tarafından iptal edildi.")
        sys.exit(130)

    except Exception as e:
        print(f"\n[HATA] Beklenmeyen hata: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_scraper()
