# -*- coding: utf-8 -*-
"""
Tek-tık Google Colab karar defteri üreticisi.
Çıktı: colab/Gunun_Videosunu_Sec.ipynb
"""

from __future__ import annotations

import json
from pathlib import Path

KOK_DIZIN = Path(__file__).resolve().parent.parent
CIKTI_YOLU = KOK_DIZIN / "colab" / "Gunun_Videosunu_Sec.ipynb"


def kod_hucresi(satirlar: list[str]) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [s + "\n" for s in satirlar[:-1]] + ([satirlar[-1]] if satirlar else []),
    }


def metin_hucresi(satirlar: list[str]) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [s + "\n" for s in satirlar[:-1]] + ([satirlar[-1]] if satirlar else []),
    }


hucreler = [
    metin_hucresi([
        "# Sabah Viral Shorts Karar Motoru (Tek-Tık Colab)",
        "1. Sağ üstten **Çalışma Zamanı -> Çalışma zamanı türünü değiştir -> T4 GPU / L4 GPU** seçin.",
        "2. Menüden **Çalışma Zamanı -> Tümünü Çalıştır**'a basın.",
        "3. Google Drive izni verin; 3-5 dakika içinde günün seçilen videosu ekrana ve Drive'a düşecektir.",
    ]),
    kod_hucresi([
        "# HÜCRE 1: Drive Bağlantısı, Son Araştırmayı İndirme & Kurulum",
        "import json, subprocess, sys, urllib.request, torch",
        "from pathlib import Path",
        "from google.colab import drive",
        "",
        "drive.mount('/content/drive')",
        "",
        "VERI_URL = 'https://raw.githubusercontent.com/Sloxly/sabah-viral-shorts-motoru/main/veriler/son_arastirma.json'",
        "VERI_YOLU = Path('/content/son_arastirma.json')",
        "urllib.request.urlretrieve(VERI_URL, VERI_YOLU)",
        "arastirma = json.loads(VERI_YOLU.read_text(encoding='utf-8'))",
        "print(f\"Araştırma tarihi: {arastirma.get('tarih_gun')} | Toplam aday: {arastirma.get('toplam_video')}\")",
        "",
        "gpu_var = torch.cuda.is_available()",
        "gpu_ad = torch.cuda.get_device_name(0) if gpu_var else 'YOK (CPU)'",
        "print(f'GPU Durumu: {gpu_ad}')",
        "",
        "try:",
        "    import llama_cpp",
        "    print('llama-cpp-python zaten kurulu.')",
        "except ImportError:",
        "    print('llama-cpp-python CUDA wheel kuruluyor...')",
        "    sonuc = subprocess.run(",
        "        [sys.executable, '-m', 'pip', 'install', '-q', 'llama-cpp-python',",
        "         '--extra-index-url', 'https://abetlen.github.io/llama-cpp-python/whl/cu124'],",
        "        check=False,",
        "    )",
        "    if sonuc.returncode != 0:",
        "        print('CUDA wheel başarısız, standart kurulum deneniyor...')",
        "        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'llama-cpp-python'], check=True)",
        "    print('Kurulum tamamlandı.')",
    ]),
    kod_hucresi([
        "# HÜCRE 2: Drive'daki Eğitilmiş V2 GGUF Modellerini Otomatik Bul",
        "import fnmatch, os",
        "",
        "DRIVE_KOK = '/content/drive/MyDrive'",
        "ONERILEN_KLASOR = '/content/drive/MyDrive/GOOGLE_AI_MODEL_FABRIKASI/V2_TEK_COLAB_FABRIKASI/gguf_modeller/'",
        "DESENLER = {",
        "    'model1': '*Senaryo*Qwen3*14B*.gguf',",
        "    'model2': '*Gozlu*Gemma3*12B*.gguf',",
        "    'model3': '*Durust*Danisman*Qwen3*8B*.gguf',",
        "}",
        "",
        "def dosya_ara_derinlik(kok: str, maks_derinlik: int = 4) -> dict:",
        "    bulunan = {'model1': None, 'model2': None, 'model3': None}",
        "    kok_derinlik = kok.rstrip(os.sep).count(os.sep)",
        "    for root, dirs, files in os.walk(kok):",
        "        derinlik = root.rstrip(os.sep).count(os.sep) - kok_derinlik",
        "        if derinlik >= maks_derinlik:",
        "            dirs[:] = []",
        "        for dosya in sorted(files, key=lambda s: ('_V2' not in s.upper(), s)):",
        "            if not dosya.lower().endswith('.gguf'):",
        "                continue",
        "            for anahtar, desen in DESENLER.items():",
        "                if bulunan[anahtar] is None and fnmatch.fnmatch(dosya, desen):",
        "                    bulunan[anahtar] = os.path.join(root, dosya)",
        "    return bulunan",
        "",
        "MODELLER = dosya_ara_derinlik(DRIVE_KOK, maks_derinlik=4)",
        "for k, v in MODELLER.items():",
        "    print(f'{k}: {v if v else \"BULUNAMADI\"}')",
        "",
        "if any(v is None for v in MODELLER.values()):",
        "    print(f'\\nNot: Eksik modelleri şu Drive klasörüne yükleyebilirsiniz:\\n{ONERILEN_KLASOR}')",
        "",
        "if not any(MODELLER.values()):",
        "    raise FileNotFoundError(",
        "        'Drive içinde hiçbir eğitilmiş .gguf modeli bulunamadı! '",
        "        f'Lütfen modellerinizi şu klasöre yükleyin: {ONERILEN_KLASOR}'",
        "    )",
    ]),
    kod_hucresi([
        "# HÜCRE 3: Viral Shorts Analizi & 3 Senaryo Adayı Üretimi",
        "import gc, torch",
        "from llama_cpp import Llama",
        "",
        "def vram_temizle(llm_obj=None):",
        "    if llm_obj is not None:",
        "        del llm_obj",
        "    gc.collect()",
        "    if torch.cuda.is_available():",
        "        torch.cuda.empty_cache()",
        "",
        "def model_yukle(yol: str, n_ctx: int = 4096) -> Llama:",
        "    n_gpu = -1 if torch.cuda.is_available() else 0",
        "    return Llama(model_path=yol, n_ctx=n_ctx, n_gpu_layers=n_gpu, verbose=False)",
        "",
        "def sohbet_uret(llm: Llama, sistem: str, kullanici: str, max_tokens: int = 1400) -> str:",
        "    yanit = llm.create_chat_completion(",
        "        messages=[",
        "            {'role': 'system', 'content': sistem},",
        "            {'role': 'user', 'content': kullanici},",
        "        ],",
        "        temperature=0.7,",
        "        max_tokens=max_tokens,",
        "    )",
        "    return yanit['choices'][0]['message']['content'].strip()",
        "",
        "ilk_15 = arastirma.get('videolar', [])[:15]",
        "ozet_satirlar = []",
        "for i, v in enumerate(ilk_15, 1):",
        "    ozet_satirlar.append(",
        "        f\"{i}. [{v['nis']}] {v['baslik']} | İzlenme: {v['izlenme']:,} | Süre: {v['sure_sn']}sn | {v['url']}\"",
        "    )",
        "ARASTIRMA_OZETI = '\\n'.join(ozet_satirlar)",
        "",
        "strateji_ozeti = ''",
        "if MODELLER.get('model2'):",
        "    print('Model 2 (Gözlü Strateji) çalışıyor...')",
        "    llm2 = model_yukle(MODELLER['model2'])",
        "    strateji_ozeti = sohbet_uret(",
        "        llm2,",
        "        'Sen viral YouTube Shorts ve TikTok stratejistisin. Kısa, net ve veri odaklı Türkçe analiz yap.',",
        "        f'Bugünün en çok izlenen 15 Shorts videosu aşağıda. Hangi 3 psikolojik kanca ve merak boşluğu bugün en çok iş yapıyor? Maddelerle özetle:\\n\\n{ARASTIRMA_OZETI}',",
        "        max_tokens=700,",
        "    )",
        "    vram_temizle(llm2)",
        "    print('Model 2 tamamlandı ve VRAM temizlendi.')",
        "",
        "senaryo_model_yolu = MODELLER.get('model1') or MODELLER.get('model2') or MODELLER.get('model3')",
        "print(f'Senaryo üretimi için model yükleniyor: {senaryo_model_yolu}')",
        "llm1 = model_yukle(senaryo_model_yolu)",
        "strateji_ek = f'\\n\\nStrateji Özeti:\\n{strateji_ozeti}' if strateji_ozeti else ''",
        "ADAY_SENARYOLAR = sohbet_uret(",
        "    llm1,",
        "    'Sen yüksek tutundurmalı YouTube Shorts senaryo yazarısın. Sadece Türkçe yaz.',",
        "    (",
        "        'Aşağıdaki viral listeye ve stratejiye göre bugün çekilecek EN GÜÇLÜ 3 YouTube Shorts fikrini üret.\\n'",
        "        'Her fikir için şu başlıkları kullan:\\n'",
        "        '- Konu\\n- Neden Tutar\\n- İlk 3 Sn Kancası (Hook)\\n- Merak Boşluğu\\n- 45-55 sn Sahne Sahne Senaryo\\n\\n'",
        "        f'Viral Liste:\\n{ARASTIRMA_OZETI}{strateji_ek}'",
        "    ),",
        "    max_tokens=1800,",
        ")",
        "vram_temizle(llm1)",
        "print('3 Senaryo Adayı üretildi ve VRAM temizlendi.')",
    ]),
    kod_hucresi([
        "# HÜCRE 4: Model 3 (Dürüst Danışman) Eleştirisi & 1 Numaralı Seçim",
        "if MODELLER.get('model3'):",
        "    print('Model 3 (Dürüst Danışman) eleştiri yapıyor...')",
        "    llm3 = model_yukle(MODELLER['model3'])",
        "    FINAL_KARAR = sohbet_uret(",
        "        llm3,",
        "        'Sen acımasız, veri odaklı bir yayın yönetmenisin. Zayıf kancaları eleştir ve düzelt.',",
        "        (",
        "            'Aşağıdaki 3 YouTube Shorts adayını 1-10 arası puanla, zayıf kancalarını daha vurucu hale getir ve '",
        "            'en sonda \"BUGÜNÜN 1 NUMARALI VİDEOSU\" başlığıyla tek bir kazanan seç.\\n\\n'",
        "            f'{ADAY_SENARYOLAR}'",
        "        ),",
        "        max_tokens=1400,",
        "    )",
        "    vram_temizle(llm3)",
        "    print('Model 3 tamamlandı ve VRAM temizlendi.')",
        "else:",
        "    FINAL_KARAR = 'Model 3 bulunmadığı için doğrudan aday senaryolar listelendi. İlk adayı önceliklendirebilirsiniz.'",
    ]),
    kod_hucresi([
        "# HÜCRE 5: Drive'a Kaydet & Telefondan Oku",
        "from datetime import datetime",
        "from IPython.display import Markdown, display",
        "",
        "bugun = arastirma.get('tarih_gun') or datetime.now().strftime('%Y-%m-%d')",
        "cikti_klasoru = Path('/content/drive/MyDrive/SABAH_VIDEO_BRIFINGLERI')",
        "cikti_klasoru.mkdir(parents=True, exist_ok=True)",
        "brifing_yolu = cikti_klasoru / f'{bugun}_SABAH_BRIFINGI.md'",
        "",
        "brifing_metni = (",
        "    f'# Sabah Video Brifingi ({bugun})\\n\\n'",
        "    f'## Strateji Özeti\\n{strateji_ozeti or \"(Model 2 yoktu, doğrudan senaryoya geçildi)\"}\\n\\n'",
        "    f'## 3 Senaryo Adayı\\n{ADAY_SENARYOLAR}\\n\\n'",
        "    f'## Dürüst Danışman Final Kararı\\n{FINAL_KARAR}\\n'",
        ")",
        "",
        "brifing_yolu.write_text(brifing_metni, encoding='utf-8')",
        "print(f'Brifing Drive\\'a kaydedildi: {brifing_yolu}')",
        "display(Markdown(brifing_metni))",
    ]),
]


def main() -> None:
    CIKTI_YOLU.parent.mkdir(parents=True, exist_ok=True)
    defter = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.11",
            },
            "accelerator": "GPU",
        },
        "cells": hucreler,
    }
    with CIKTI_YOLU.open("w", encoding="utf-8") as f:
        json.dump(defter, f, ensure_ascii=False, indent=2)
    print(f"Colab defteri oluşturuldu: {CIKTI_YOLU}")


if __name__ == "__main__":
    main()
