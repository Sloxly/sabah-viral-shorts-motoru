# Sabah Viral Shorts Motoru

Her sabah **07:30 (TR saati)** itibarıyla bilgisayar kapalıyken bile GitHub Actions üzerinde viral YouTube Shorts videolarını tarar, sonuçları `veriler/` klasörüne kaydeder. Ardından Google Colab üzerinden tek dokunuşla kendi eğitilmiş V2 GGUF modellerinizi çalıştırıp günün videosunu belirlemenizi sağlar.

## Tek Tıkla Colab'da Aç

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Sloxly/sabah-viral-shorts-motoru/blob/main/colab/Gunun_Videosunu_Sec.ipynb)

Doğrudan link:
`https://colab.research.google.com/github/Sloxly/sabah-viral-shorts-motoru/blob/main/colab/Gunun_Videosunu_Sec.ipynb`

## Hızlı Kullanım

1. **Otomatik Tarama:** `.github/workflows/sabah_arastirmaci.yml` her sabah `config/nisler.json` içindeki nişleri tarar ve `veriler/son_arastirma.json` + `veriler/SON_RAPOR.md` dosyalarını günceller.
2. **Colab Analizi:** Yukarıdaki **Open in Colab** linkini açın, GPU seçip **Tümünü Çalıştır** deyin.
3. **Çıktı:** Seçilen 3 aday senaryo ve 1 numaralı kazanan video `MyDrive/SABAH_VIDEO_BRIFINGLERI/` klasörüne kaydedilir.
