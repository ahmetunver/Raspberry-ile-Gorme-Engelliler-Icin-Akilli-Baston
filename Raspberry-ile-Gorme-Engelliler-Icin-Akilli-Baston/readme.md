# Smart Vision Assistant / Akıllı Görme Asistanı

[English](#english) | [Türkçe](#türkçe)

---

## English

AI-powered navigation assistant for visually impaired individuals using Raspberry Pi 5 and YOLOv8.

### Features

* **Real-time object detection** with YOLOv8
* **Turkish voice guidance** using gTTS
* **Spatial awareness** with 3-zone detection (left, center, right)
* **Priority-based alerts** for dangerous objects
* **Optimized for Raspberry Pi 5**

### Requirements

#### Hardware
* Raspberry Pi 5
* Pi Camera Module (v2/v3)
* Speaker or Bluetooth headset
* MicroSD card (32GB+)

#### Software
* Raspberry Pi OS (64-bit)
* Python 3.8+

### Installation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3-pip python3-venv libportaudio2 espeak
python3 -m venv vision_env
source vision_env/bin/activate

# Install Python packages
pip install opencv-python ultralytics gtts pygame picamera2 numpy

# Enable camera
sudo raspi-config
# Interface Options > Camera > Enable
```

### Usage

```bash
git clone https://github.com/[username]/smart-vision-assistant.git
cd smart-vision-assistant
source vision_env/bin/activate
python main.py
```

### Controls

* **Q**: Quit
* **S**: Repeat last message
* **H**: Help
* **F**: Toggle fullscreen

### Detected Objects

| Object | Turkish | Priority |
|--------|---------|----------|
| Person | İnsan | High (10) |
| Car/Bus/Truck | Araba/Otobüs/Kamyon | High (10) |
| Chair | Sandalye | High (9) |
| Bottle | Şişe | Medium (8) |
| Bicycle | Bisiklet | Medium (7) |

### Configuration

Modify settings in `main.py`:

* **Confidence threshold**: `confidence=0.3`
* **Message cooldown**: `message_cooldown=1.0`
* **Resolution**: `main={"size": (640, 480)}`

### Troubleshooting

**Camera not working:**

```bash
vcgencmd get_camera
sudo usermod -a -G video $USER
```

**No audio output:**

```bash
aplay -l
amixer sset PCM,0 100%
```

### Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Create Pull Request

### License

MIT License - see LICENSE file for details.

### Acknowledgments

* Ultralytics for YOLOv8
* Google TTS for voice synthesis
* OpenCV for computer vision

---

## Türkçe

Raspberry Pi 5 ve YOLOv8 kullanarak görme engelli bireyler için yapay zeka destekli navigasyon asistanı.

### Özellikler

* **YOLOv8 ile gerçek zamanlı nesne tespiti**
* **gTTS kullanarak Türkçe sesli rehberlik**
* **3 bölge algılaması ile mekansal farkındalık** (sol, merkez, sağ)
* **Tehlikeli nesneler için öncelik tabanlı uyarılar**
* **Raspberry Pi 5 için optimize edilmiş**

### Gereksinimler

#### Donanım
* Raspberry Pi 5
* Pi Kamera Modülü (v2/v3)
* Hoparlör veya Bluetooth kulaklık
* MicroSD kart (32GB+)

#### Yazılım
* Raspberry Pi OS (64-bit)
* Python 3.8+

### Kurulum

```bash
# Sistemi güncelle
sudo apt update && sudo apt upgrade -y

# Bağımlılıkları yükle
sudo apt install -y python3-pip python3-venv libportaudio2 espeak
python3 -m venv vision_env
source vision_env/bin/activate

# Python paketlerini yükle
pip install opencv-python ultralytics gtts pygame picamera2 numpy

# Kamerayı etkinleştir
sudo raspi-config
# Interface Options > Camera > Enable
```

### Kullanım

```bash
git clone https://github.com/[username]/smart-vision-assistant.git
cd smart-vision-assistant
source vision_env/bin/activate
python main.py
```

### Kontroller

* **Q**: Çıkış
* **S**: Son mesajı tekrarla
* **H**: Yardım
* **F**: Tam ekran aç/kapat

### Tespit Edilen Nesneler

| Nesne | Türkçe | Öncelik |
|-------|--------|---------|
| Person | İnsan | Yüksek (10) |
| Car/Bus/Truck | Araba/Otobüs/Kamyon | Yüksek (10) |
| Chair | Sandalye | Yüksek (9) |
| Bottle | Şişe | Orta (8) |
| Bicycle | Bisiklet | Orta (7) |

### Yapılandırma

`main.py` dosyasındaki ayarları değiştirin:

* **Güven eşiği**: `confidence=0.3`
* **Mesaj bekleme süresi**: `message_cooldown=1.0`
* **Çözünürlük**: `main={"size": (640, 480)}`

### Sorun Giderme

**Kamera çalışmıyor:**

```bash
vcgencmd get_camera
sudo usermod -a -G video $USER
```

**Ses çıkışı yok:**

```bash
aplay -l
amixer sset PCM,0 100%
```

### Katkıda Bulunma

1. Depoyu fork edin
2. Özellik dalı oluşturun (`git checkout -b feature/yeni-ozellik`)
3. Değişiklikleri commit edin (`git commit -am 'Yeni özellik ekle'`)
4. Dala push yapın (`git push origin feature/yeni-ozellik`)
5. Pull Request oluşturun

### Lisans

MIT Lisansı - detaylar için LICENSE dosyasına bakın.

### Teşekkürler

* YOLOv8 için Ultralytics
* Sesli sentez için Google TTS
* Bilgisayar görüşü için OpenCV