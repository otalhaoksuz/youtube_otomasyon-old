import os
import shutil
from dotenv import load_dotenv

# --- Modülleri İçeri Aktar ---
from src.brain import generate_scenario
from src.painter import generate_images
from src.voice import generate_audio
from src.editor import create_video
from src.uploader import upload_to_youtube
import src.database as database

# ANSI Renk Kodları (Terminal için görselleştirme)
CYAN = '\033[96m'
GREEN = '\033[92m'
RED = '\033[91m'
MAGENTA = '\033[95m'
YELLOW = '\033[93m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_step(msg: str):
    print(f"\n{CYAN}{BOLD}[+] {msg}{RESET}")

def print_success(msg: str):
    print(f"{GREEN}{BOLD}[SUCCESS]{RESET} {msg}")

def print_error(msg: str):
    print(f"{RED}{BOLD}[ERROR]{RESET} {msg}")

def cleanup_workspace():
    """Çalışma alanındaki eski kalıntıları (görsel, ses, temp) temizler."""
    print_step("Geçici dosyalar temizleniyor (workspace/)...")
    folders = ["workspace/images", "workspace/audio", "workspace/temp"]
    for folder in folders:
        if os.path.exists(folder):
            try:
                # Klasörün içini sil ve boş olarak yeniden oluştur
                shutil.rmtree(folder)
                os.makedirs(folder, exist_ok=True)
            except Exception as e:
                print_error(f"Temizlik sırasında hata ({folder}): {e}")
        else:
            os.makedirs(folder, exist_ok=True)
    print_success("Çalışma alanı temizlendi ve yeni üretime hazırlandı.")

def run_pipeline(topic: str) -> bool:
    print(f"\n{MAGENTA}{BOLD}=== INFAMOUS_BOT OTONOM YAYIN SÜRECİ BAŞLIYOR ==={RESET}")
    print(f"Hedef Konu: {topic}\n")
    
    # Adım 0: Temizlik
    cleanup_workspace()

    # Adım 1: Senaryo (Brain)
    print_step("1. Aşama: Senaryo oluşturuluyor (Brain)...")
    scenario = generate_scenario(topic)
    if not scenario:
        print_error("Senaryo oluşturulamadı. Süreç iptal edildi.")
        return False
    print_success(f"Senaryo başarıyla oluşturuldu ({len(scenario)} sahne).")

    # Adım 2: Çizimler (Painter)
    print_step("2. Aşama: Sahne görselleri SD API kullanılarak çizdiriliyor (Painter)...")
    image_paths = generate_images(scenario, target_model="realisticVisionV60B1_v51HyperVAE.safetensors")
    if not image_paths:
        print_error("Resimler oluşturulamadı. Süreç iptal edildi.")
        return False
    print_success("Tüm resimler başarıyla oluşturuldu ve kaydedildi.")

    # Adım 3: Seslendirme ve Zamanlama (Voice)
    print_step("3. Aşama: ElevenLabs'den Seslendirme ve Zamanlama (Timestamps) verisi çekiliyor (Voice)...")
    audio_data = generate_audio(scenario)
    if not audio_data:
        print_error("Ses dosyaları ve zamanlamalar oluşturulamadı. Süreç iptal edildi.")
        return False
    print_success("Seslendirme ve kelime bazlı zamanlar başarıyla alındı.")

    # Adım 4: Video Kurgusu (Editor)
    print_step("4. Aşama: Kurgu masasında Word-Level Karaoke ile montajlanıyor (Editor)...")
    video_path = create_video(scenario)
    if not video_path:
        print_error("Video oluşturulamadı. Süreç iptal edildi.")
        return False
    print_success(f"Final video başarıyla üretildi: {video_path}")

    # Adım 5: YouTube Yükleme (Uploader)
    print_step("5. Aşama: Video YouTube Shorts olarak otonom yükleniyor (Uploader)...")
    
    # İsmin kendi kelimelerini de tag olarak veriyoruz
    tags = topic.lower().split()
    
    uploaded_url = upload_to_youtube(
        video_path=video_path, 
        target_name=topic, 
        tags=tags
    )
    
    if uploaded_url:
        print(f"\n{GREEN}{BOLD}🎉 INFAMOUS_BOT GÖREVİNİ TAMAMLADI! 🎉{RESET}")
        return True
    else:
        print_error("Video YouTube'a yüklenirken bir hata oluştu. Lütfen logları kontrol edin.")
        return False

if __name__ == "__main__":
    load_dotenv()
    os.system('cls' if os.name == 'nt' else 'clear') # Ekranı temizle
    print(f"{YELLOW}{BOLD}INFAMOUS_BOT Otonom İş Akış Merkezine Hoş Geldiniz!{RESET}")
    
    print_step("Hafıza (Database) kontrol ediliyor...")
    database.check_and_create_db()
    
    target = database.get_next_target()
    
    if target and "name" in target:
        topic_name = target["name"]
        print_step(f"Sıradaki hedef veritabanından başarıyla çekildi: {topic_name} - {target.get('reason', '')}")
        
        success = run_pipeline(topic_name)
        
        if success:
            print_step("Video başarıyla yayınlandı. Veritabanındaki durumu 'published' olarak güncelleniyor...")
            database.update_status(topic_name)
        else:
            print_error(f"Süreç başarısız olduğu için '{topic_name}' veritabanında 'pending' (beklemede) olarak kaldı.")
    else:
        print_error("Veritabanından yeni bir hedef alınamadı veya liste tamamen boş. İşlem iptal ediliyor.")
