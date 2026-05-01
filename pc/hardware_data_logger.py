import psutil
import pynvml
import time
import threading
import csv
import keyboard
import sys
import os
from datetime import datetime

# Global Değişkenler
current_label = 0
is_running = True
is_paused = False
csv_filename = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hardware_metrics.csv")

# UI İçin Değişkenler
print_lock = threading.Lock()
last_metrics = {"cpu": 0, "ram": 0, "gpu": 0, "vram": 0}
action_logs = ["Sistem başlatıldı. Kayıt bekleniyor..."]

# GÜNCELLENMİŞ SINIFLAR (3 Sınıf)
class_names = {
    0: "Boşta",
    1: "Web vb. (Günlük Kullanım)",
    2: "Model Eğitimi"
}

def add_log(message):
    """Ekranda görünecek son olayları kaydeder (Maksimum 3 satır)"""
    time_str = datetime.now().strftime("%H:%M:%S")
    action_logs.append(f"[{time_str}] {message}")
    if len(action_logs) > 3:
        action_logs.pop(0)

def draw_dashboard():
    with print_lock:
        os.system('clear' if os.name != 'nt' else 'cls')
        
        print("="*65)
        print(f"  TINYML VERİ TOPLAMA PANELİ  ".center(65, " "))
        print("="*65)
        print(f" CPU: %{last_metrics['cpu']:<5} | RAM: %{last_metrics['ram']:<5} | "
              f"GPU: %{last_metrics['gpu']:<5} | VRAM: %{last_metrics['vram']:<5}")
        print("-" * 65)
        
        durum = "DURAKLATILDI" if is_paused else "KAYDEDİLİYOR"
        sinif_adi = class_names.get(current_label, "Bilinmiyor")
        print(f" DURUM: {durum} -> Aktif Sınıf: {current_label} ({sinif_adi})")
        print("-" * 65)
        
        print(" SON İŞLEMLER:")
        for log in action_logs:
            print(f"  {log}")
        
        print("\n" + "="*65)
        print(" KISAYOLLAR (CTRL + ALT + SHIFT + <TUŞ>)")
        print("="*65)
        print(" 0 : Boşta")
        print(" 1 : Web vb. (Günlük Kullanım)")
        print(" 2 : Model Eğitimi")
        print("-" * 65)
        print(" P : Kaydı Duraklat   |   Q : Güvenli Çıkış ve Kaydet")
        print("="*65)

def monitor_system():
    global is_running, is_paused, last_metrics
    
    try:
        pynvml.nvmlInit()
        gpu_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    except Exception as e:
        add_log(f"HATA: GPU başlatılamadı ({e})")
        is_running = False
        return

    with open(csv_filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["CPU_Usage", "RAM_Usage", "GPU_Usage", "VRAM_Usage", "Label"])
        
        psutil.cpu_percent()
        
        while is_running:
            try:
                last_metrics['cpu'] = round(psutil.cpu_percent(interval=None), 1)
                last_metrics['ram'] = round(psutil.virtual_memory().percent, 1)
                
                utilization = pynvml.nvmlDeviceGetUtilizationRates(gpu_handle)
                last_metrics['gpu'] = utilization.gpu
                
                mem_info = pynvml.nvmlDeviceGetMemoryInfo(gpu_handle)
                last_metrics['vram'] = round((mem_info.used / mem_info.total) * 100, 1)
                
                if not is_paused:
                    writer.writerow([
                        last_metrics['cpu'], last_metrics['ram'], 
                        last_metrics['gpu'], last_metrics['vram'], current_label
                    ])
                    file.flush()
                
                draw_dashboard()
                time.sleep(1)
                
            except Exception as e:
                add_log(f"Okuma Hatası: {e}")
                
    pynvml.nvmlShutdown()

def set_label(label):
    global current_label, is_paused
    current_label = label
    is_paused = False
    add_log(f"Sınıf değişti: {label} ({class_names[label]})")
    draw_dashboard()

def pause_record():
    global is_paused
    if not is_paused:
        is_paused = True
        add_log("Kayıt DURAKLATILDI.")
        draw_dashboard()

def quit_program():
    global is_running
    add_log("Çıkış komutu alındı. Kaydediliyor...")
    draw_dashboard()
    is_running = False

# GÜNCELLENMİŞ KISAYOLLAR
keyboard.add_hotkey('ctrl+alt+shift+0', set_label, args=[0])
keyboard.add_hotkey('ctrl+alt+shift+1', set_label, args=[1])
keyboard.add_hotkey('ctrl+alt+shift+2', set_label, args=[2])
keyboard.add_hotkey('ctrl+alt+shift+p', pause_record)
keyboard.add_hotkey('ctrl+alt+shift+q', quit_program)

add_log("Sistem dinleniyor. Başlamak için etiket seçin.")
monitor_thread = threading.Thread(target=monitor_system)
monitor_thread.start()

keyboard.wait('ctrl+alt+shift+q')
monitor_thread.join()
print(f"\nİşlem tamamlandı! Veriler '{csv_filename}' dosyasına kaydedildi.")