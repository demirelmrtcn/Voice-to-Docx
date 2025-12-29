# Speak-to-DOCX

Ses kayıtlarını Word dokümanına dönüştüren web uygulaması. OpenAI Whisper teknolojisi ile güçlendirilmiştir.

## Özellikler

- 🎙️ Çoklu ses formatı desteği (MP3, WAV, M4A, OGG, FLAC, WEBM)
- 🌍 Otomatik dil algılama (Türkçe, İngilizce ve 97+ dil)
- ⏱️ Zaman damgalı transkripsiyon
- 📄 Profesyonel Word dokümanı çıktısı
- 🎨 Modern ve şık arayüz
- 🖱️ Sürükle-bırak dosya yükleme

## Kurulum

### 1. Gereksinimler

- Python 3.10 veya üzeri
- FFmpeg

### 2. FFmpeg Kurulumu

FFmpeg sistemde yüklü olmalıdır. Windows için:

```powershell
# Chocolatey ile
choco install ffmpeg

# veya Scoop ile
scoop install ffmpeg
```

**Not:** Bu proje `C:\PY\ffmpeg\bin` yolunu da otomatik olarak kontrol eder.

### 3. Python Bağımlılıkları

```bash
cd C:\PY\speak-to-docx
pip install -r requirements.txt
```

**İlk çalıştırmada** Whisper modeli (~461MB) otomatik olarak indirilecektir.

## Kullanım

### Sunucuyu Başlatma

```bash
python app.py
```

Tarayıcınızda [http://127.0.0.1:5000](http://127.0.0.1:5000) adresini açın.

### Ses Dosyası Dönüştürme

1. Web arayüzüne gidin
2. Ses dosyanızı sürükleyip bırakın veya tıklayarak seçin
3. "Dönüştür" butonuna tıklayın
4. İşlem tamamlandığında Word dosyasını indirin

## Yapılandırma

### Whisper Modeli

Varsayılan olarak `small` modeli kullanılır. Diğer seçenekler:

| Model | Boyut | İngilizce WER | Hız |
|-------|-------|--------------|-----|
| tiny | 39M | ~10% | En hızlı |
| base | 74M | ~6% | Hızlı |
| small | 244M | ~4% | Dengeli |
| medium | 769M | ~2.5% | Yavaş |
| large | 1.5G | ~2% | En yavaş |

Model değiştirmek için `services/transcriber.py` dosyasında `model_name` parametresini güncelleyin.

### Maksimum Dosya Boyutu

Varsayılan: 100MB. `app.py` dosyasında `MAX_CONTENT_LENGTH` ile değiştirilebilir.

## Proje Yapısı

```
speak-to-docx/
├── app.py                 # Flask uygulaması
├── services/
│   ├── transcriber.py     # Whisper transkripsiyon servisi
│   └── docx_generator.py  # Word doküman oluşturucu
├── templates/
│   └── index.html         # Web arayüzü
├── static/
│   ├── css/style.css      # Stiller
│   └── js/main.js         # JavaScript
├── uploads/               # Geçici yükleme klasörü
├── outputs/               # Oluşturulan dokümanlar
└── requirements.txt       # Python bağımlılıkları
```

## Lisans

Bu proje kişisel kullanım içindir.

---

Powered by [OpenAI Whisper](https://github.com/openai/whisper)
