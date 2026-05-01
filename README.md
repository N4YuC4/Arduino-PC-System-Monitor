# Arduino PC System Monitor with TinyML

Bu proje, bir PC'nin donanım kaynaklarını (CPU, RAM, GPU, VRAM) izleyen ve bir Arduino Leonardo üzerinde çalışan TinyML (SVM) sınıflandırma modeli ile PC'nin o anki yük durumunu tahmin ederek güç modunu otomatik değiştiren bir sistemdir.

## Proje Klasör Yapısı

```text
├── pc/                         # PC tarafındaki Python scriptleri ve veri
│   ├── hardware_data_logger.py # Veri toplama ve etiketleme scripti
│   ├── hardware_metrics.csv    # Toplanan donanım metrikleri
│   ├── model_train.ipynb       # Veri işleme, model eğitimi ve header üretimi
│   └── pc_comm.py              # Arduino ile PC arasındaki seri iletişim scripti
├── src/                        # PlatformIO kaynak dosyaları
│   ├── main.cpp                # Arduino Leonardo ana kodu
│   └── svm_model.h             # Notebook tarafından üretilen TinyML model dosyası
├── include/
├── lib/
├── test/
├── .gitignore
└── platformio.ini              # PlatformIO proje konfigürasyonu
```

## Sınıflar (Labels)
Modelimiz, donanım kaynaklarını şu üç duruma göre sınıflandırır:
- **0**: Boşta (Idle) -> Güç modu: `power-saver`
- **1**: Günlük Kullanım (Web vb.) -> Güç modu: `balanced`
- **2**: Ağır Yük (Model Eğitimi vb.) -> Güç modu: `performance`

## Kurulum ve Kullanım

### 1. Python Bağımlılıkları
PC tarafındaki Python scriptlerini çalıştırabilmek için gerekli kütüphaneleri yükleyin:
```bash
pip install psutil pyserial nvidia-ml-py keyboard pandas numpy scikit-learn micromlgen seaborn matplotlib
```

### 2. Veri Toplama
Modeli eğitmek için gerekli verileri toplamak üzere `pc/hardware_data_logger.py` scriptini çalıştırın:
```bash
python pc/hardware_data_logger.py
```
*Kısayollar (CTRL + ALT + SHIFT + <TUŞ>):*
- **0**: Aktif etiketi Boşta yapar.
- **1**: Aktif etiketi Günlük Kullanım yapar.
- **2**: Aktif etiketi Ağır Yük yapar.
- **P**: Kaydı duraklatır.
- **Q**: Çıkış yapar ve verileri `pc/hardware_metrics.csv` olarak kaydeder.

### 3. Model Eğitimi ve Arduino'ya Aktarma
Toplanan verilerle modeli eğitmek için `pc/model_train.ipynb` dosyasını çalıştırın. Bu notebook, scikit-learn SVM modelini eğitir ve `src/svm_model.h` adında bir TinyML header dosyası üretir.

### 4. Arduino Leonardo Kodunu Yükleme
PlatformIO ile Arduino Leonardo kartına yazılımı yükleyin:
```bash
platformio run --target upload
```

### 5. Seri Haberleşme ve Güç Modu Kontrolü
Arduino yazılımı yüklendikten ve çalışmaya başladıktan sonra, bilgisayarın anlık metriklerini Arduino'ya gönderen ve Arduino'dan gelen tahmin sonucuna göre güç profilini değiştiren `pc_comm.py` scriptini çalıştırın:
```bash
python pc/pc_comm.py
```
Bu script, Arduino'dan gelen tahmine göre arka planda Linux'un `powerprofilesctl` aracını kullanarak güç modunu yönetir.
