# -*- coding: utf-8 -*-
"""
Günlük Viral YouTube Shorts Araştırmacısı.
config/nisler.json içindeki sorguları yt-dlp ile tarar, süre ve izlenme
kriterlerine göre en yüksek potansiyelli videoları seçer ve veriler/ altına yazar.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from yt_dlp import YoutubeDL

KOK_DIZIN = Path(__file__).resolve().parent.parent
AYAR_DOSYASI = KOK_DIZIN / "config" / "nisler.json"
VERI_DIZINI = KOK_DIZIN / "veriler"
ARSIV_DIZINI = VERI_DIZINI / "arsiv"


def ayarlari_yukle() -> dict[str, Any]:
    with AYAR_DOSYASI.open("r", encoding="utf-8") as f:
        return json.load(f)


def kapak_url_sec(girdi: dict[str, Any], video_id: str) -> str:
    if girdi.get("thumbnail"):
        return str(girdi["thumbnail"])
    thumbnails = girdi.get("thumbnails") or []
    if isinstance(thumbnails, list) and thumbnails:
        son = thumbnails[-1]
        if isinstance(son, dict) and son.get("url"):
            return str(son["url"])
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def viral_skoru_hesapla(izlenme: int, sure_sn: int) -> float:
    taban = max(izlenme, 0) / 1000.0
    sure_bonusu = 1.2 if 15 <= sure_sn <= 60 else 1.0
    return round(taban * sure_bonusu, 2)


def sorgu_tara(nis: str, sorgu: str, limit: int, maks_sure_sn: int) -> list[dict[str, Any]]:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "skip_download": True,
        "ignoreerrors": True,
    }
    arama_ifadesi = f"ytsearch{limit}:{sorgu}"
    sonuclar: list[dict[str, Any]] = []

    with YoutubeDL(ydl_opts) as ydl:
        bilgi = ydl.extract_info(arama_ifadesi, download=False)

    if not bilgi or not bilgi.get("entries"):
        return sonuclar

    for girdi in bilgi["entries"]:
        if not isinstance(girdi, dict):
            continue
        video_id = girdi.get("id")
        if not video_id:
            continue

        sure_ham = girdi.get("duration")
        if sure_ham is None:
            continue
        try:
            sure_sn = int(round(float(sure_ham)))
        except (TypeError, ValueError):
            continue

        if sure_sn <= 0 or sure_sn > maks_sure_sn:
            continue

        izlenme_ham = girdi.get("view_count") or 0
        try:
            izlenme = int(izlenme_ham)
        except (TypeError, ValueError):
            izlenme = 0

        url = girdi.get("url") or f"https://www.youtube.com/shorts/{video_id}"
        if not str(url).startswith("http"):
            url = f"https://www.youtube.com/shorts/{video_id}"

        sonuclar.append(
            {
                "id": str(video_id),
                "nis": nis,
                "baslik": str(girdi.get("title") or "").strip(),
                "kanal": str(girdi.get("channel") or girdi.get("uploader") or "Bilinmiyor").strip(),
                "url": str(url),
                "izlenme": izlenme,
                "sure_sn": sure_sn,
                "kapak_url": kapak_url_sec(girdi, str(video_id)),
                "viral_skoru": viral_skoru_hesapla(izlenme, sure_sn),
            }
        )

    return sonuclar


def adaylari_birlestir(
    tum_adaylar: list[dict[str, Any]], min_izlenme: int, hedef_sayi: int
) -> list[dict[str, Any]]:
    tekil: dict[str, dict[str, Any]] = {}
    for item in tum_adaylar:
        vid = item["id"]
        if vid not in tekil or item["izlenme"] > tekil[vid]["izlenme"]:
            tekil[vid] = item

    sirali = sorted(tekil.values(), key=lambda x: (x["izlenme"], x["viral_skoru"]), reverse=True)
    ust_esik = [x for x in sirali if x["izlenme"] >= min_izlenme]
    alt_esik = [x for x in sirali if x["izlenme"] < min_izlenme]

    secilen = ust_esik[:hedef_sayi]
    if len(secilen) < hedef_sayi:
        eksik = hedef_sayi - len(secilen)
        secilen.extend(alt_esik[:eksik])

    return secilen


def rapor_olustur(tarih_str: str, videolar: list[dict[str, Any]]) -> str:
    satirlar = [
        f"# Sabah Viral YouTube Shorts Raporu ({tarih_str})",
        "",
        f"Toplam seçilen aday: **{len(videolar)}**",
        "",
        "| # | Niş | Başlık | Kanal | İzlenme | Süre (sn) | Link |",
        "|---:|---|---|---|---:|---:|---|",
    ]
    for idx, v in enumerate(videolar, start=1):
        baslik = v["baslik"].replace("|", " ").replace("\n", " ")[:70]
        kanal = v["kanal"].replace("|", " ").replace("\n", " ")[:28]
        satirlar.append(
            f"| {idx} | {v['nis']} | {baslik} | {kanal} | {v['izlenme']:,} | {v['sure_sn']} | [İzle]({v['url']}) |"
        )
    satirlar.append("")
    return "\n".join(satirlar)


def main() -> None:
    parser = argparse.ArgumentParser(description="Viral YT Shorts Araştırmacısı")
    parser.add_argument(
        "--limit",
        type=int,
        default=15,
        help="Her sorgu için çekilecek maksimum video sayısı (varsayılan: 15)",
    )
    args = parser.parse_args()

    ayarlar = ayarlari_yukle()
    hedef_sayi = int(ayarlar.get("hedef_video_sayisi", 30))
    maks_sure_sn = int(ayarlar.get("maks_sure_sn", 70))
    min_izlenme = int(ayarlar.get("min_izlenme", 10000))
    sorgular = ayarlar.get("sorgular", [])

    tum_adaylar: list[dict[str, Any]] = []
    for s in sorgular:
        nis = str(s.get("nis", "Genel"))
        sorgu = str(s.get("sorgu", "")).strip()
        if not sorgu:
            continue
        print(f"Taranıyor [{nis}]: {sorgu}")
        try:
            adaylar = sorgu_tara(nis, sorgu, args.limit, maks_sure_sn)
            print(f"  -> {len(adaylar)} uygun kısa video bulundu.")
            tum_adaylar.extend(adaylar)
        except Exception as exc:
            print(f"  -> Hata ({nis}): {exc}")

    secilenler = adaylari_birlestir(tum_adaylar, min_izlenme, hedef_sayi)
    simdi = datetime.now(timezone.utc)
    tarih_str = simdi.strftime("%Y-%m-%d")

    cikti = {
        "tarih": simdi.isoformat(),
        "tarih_gun": tarih_str,
        "toplam_video": len(secilenler),
        "videolar": secilenler,
    }

    VERI_DIZINI.mkdir(parents=True, exist_ok=True)
    ARSIV_DIZINI.mkdir(parents=True, exist_ok=True)

    son_yol = VERI_DIZINI / "son_arastirma.json"
    arsiv_yol = ARSIV_DIZINI / f"{tarih_str}.json"
    rapor_yol = VERI_DIZINI / "SON_RAPOR.md"

    with son_yol.open("w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=2)

    with arsiv_yol.open("w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=2)

    rapor_yol.write_text(rapor_olustur(tarih_str, secilenler), encoding="utf-8")
    print(f"Tamamlandı: {len(secilenler)} video -> {son_yol}")


if __name__ == "__main__":
    main()
