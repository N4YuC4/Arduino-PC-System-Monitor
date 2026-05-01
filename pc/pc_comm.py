# /// script
# dependencies = [
#   "psutil",
#   "pyserial",
#   "nvidia-ml-py",
# ]
# ///
import psutil
import serial
import time
import pynvml
import subprocess

# Aktif güç profilini takip etmek için
current_profile = None

def set_power_profile(profile_name):
    global current_profile
    if current_profile != profile_name:
        try:
            subprocess.run(['powerprofilesctl', 'set', profile_name], check=True)
            current_profile = profile_name
            print(f"Güç modu güncellendi: {profile_name}")
        except Exception as e:
            print(f"Güç modu değiştirilemedi ({profile_name}): {e}")

# Arduino'nun bağlı olduğu portu ve baud oranını ayarlayın
PORT = '/dev/ttyACM0' 
BAUD_RATE = 115200

arduino = None

print(f"{PORT} portu üzerinden Arduino aranıyor...")

try:
    pynvml.nvmlInit()
    gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    print("GPU izleme başlatıldı.")
except Exception as e:
    print(f"HATA: GPU başlatılamadı ({e}). GPU değerleri 0 gönderilecek.")
    gpu_handle = None

try:
    while True:
        try:
            if arduino is None or not arduino.is_open:
                arduino = serial.Serial(PORT, BAUD_RATE, timeout=1)
                time.sleep(2) 
                print("Arduino ile bağlantı kuruldu. Veri gönderiliyor...")

            # 1. CPU Kullanımı
            cpu_usage = psutil.cpu_percent(interval=None)
            
            # 2. RAM Kullanımı
            ram_usage = psutil.virtual_memory().percent
            
            # 3. GPU ve VRAM Kullanımı
            gpu_usage = 0
            vram_usage = 0
            if gpu_handle:
                try:
                    utilization = pynvml.nvmlDeviceGetUtilizationRates(gpu_handle)
                    gpu_usage = utilization.gpu
                    mem_info = pynvml.nvmlDeviceGetMemoryInfo(gpu_handle)
                    vram_usage = round((mem_info.used / mem_info.total) * 100, 1)
                except:
                    pass

            # Veriyi "CPU,RAM,GPU,VRAM\n" formatında gönder
            data = f"{cpu_usage},{ram_usage},{gpu_usage},{vram_usage}\n"
            arduino.write(data.encode('utf-8'))
            
            # Arduino'dan gelen yanıtları oku
            time.sleep(0.1)
            while arduino.in_waiting > 0:
                response = arduino.readline().decode('utf-8', errors='ignore').strip()
                if response:
                    print(f"Arduino: {response}")
                    if "Prediction:" in response:
                        try:
                            predicted_class = int(response.split("Prediction:")[1].strip())
                            if predicted_class == 0:
                                set_power_profile("power-saver")
                            elif predicted_class == 1:
                                set_power_profile("balanced")
                            elif predicted_class == 2:
                                set_power_profile("performance")
                        except ValueError:
                            pass
            
            # Küçük bir bekleme (Arduino tarafındaki parseFloat() için nefes payı)
            time.sleep(0.4)
            
        except (serial.SerialException, OSError):
            if arduino:
                arduino.close()
            arduino = None
            print(f"Hata: Arduino bağlantısı kesildi veya {PORT} bulunamadı. Yeniden deneniyor...")
            time.sleep(2) 
            
except KeyboardInterrupt:
    print("\nİzleme kullanıcı tarafından durduruldu.")
finally:
    if arduino and arduino.is_open:
        arduino.close()
    try:
        pynvml.nvmlShutdown()
    except:
        pass