import os
import json
import base64
import requests
from dotenv import load_dotenv

def set_sd_model(model_name: str, api_url: str = None):
    """
    Belirtilen SD Checkpoint modelini işlem başlamadan VRAM'e yükletir.
    """
    if api_url is None:
        api_url = os.getenv("SD_WEBUI_URL", "http://127.0.0.1:7860")
    endpoint = f"{api_url}/sdapi/v1/options"
    payload = {"sd_model_checkpoint": model_name}
    
    print(f"\n⚙️ SD Modeli Değiştiriliyor: '{model_name}' (VRAM'e yükleniyor, lütfen bekleyin...)")
    try:
        response = requests.post(endpoint, json=payload, timeout=60) # Modeller ağır olduğu için yüksek timeout
        response.raise_for_status()
        print("✅ SD Modeli başarıyla VRAM'e yüklendi ve kullanılmaya hazır!")
    except requests.exceptions.Timeout:
        print("⚠️ Uyarı: Model yükleme isteği zaman aşımına uğradı, ancak SD WebUI arka planda VRAM'e yüklemeye devam edecektir.")
    except Exception as e:
        print(f"❌ SD Modeli değiştirilirken HTTP hatası oluştu: {e}")

def generate_images(scenario: list, output_dir: str = "workspace/images", target_model: str = None) -> list:
    """
    brain.py'dan gelen senaryo listesini okuyarak her sahne için lokal Stable Diffusion API'sine bağlanır 
    ve oluşturulan resimleri belirtilen klasöre kaydeder.
    """
    api_url = os.getenv("SD_WEBUI_URL", "http://127.0.0.1:7860")
    
    if target_model:
        set_sd_model(target_model, api_url)
        
    endpoint = f"{api_url}/sdapi/v1/txt2img"
    
    os.makedirs(output_dir, exist_ok=True)
    
    generated_image_paths = []
    master_seed = -1
    
    for scene in scenario:
        scene_number = scene.get("scene_number")
        prompt = scene.get("sd_prompt", "")
        base_negative = scene.get("negative_prompt", "")
        
        # Kullanıcının eklenmesini istediği güçlü kalite ve hata filtreleri
        quality_negative = "cute, bright, sunny, happy, cartoon, low quality, bad anatomy, worst quality, deformed, blurry, text, watermark, logo, signature, extra fingers, ugly, simple background, mutated"
        final_negative = f"{base_negative}, {quality_negative}" if base_negative else quality_negative
        
        payload = {
            "prompt": prompt,
            "negative_prompt": final_negative,
            "seed": master_seed,
            "steps": 35,
            "cfg_scale": 7.5,
            "width": 512,
            "height": 912,
            "sampler_name": "DPM++ 2M Karras"
        }
        
        print(f"Sahne {scene_number} için çizim isteği gönderiliyor...")
        
        try:
            response = requests.post(endpoint, json=payload, timeout=300)
            response.raise_for_status()
            
            data = response.json()
            images = data.get("images", [])
            
            if images:
                # API ilk resmi base64 text formatında verir
                image_data = base64.b64decode(images[0])
                file_path = os.path.join(output_dir, f"scene_{scene_number}.png")
                
                with open(file_path, "wb") as f:
                    f.write(image_data)
                
                print(f"Başarılı! Sahne {scene_number} kaydedildi: {file_path}")
                generated_image_paths.append(file_path)
                
                # İlk sahneden sonra master_seed'i sabitle (Sanatsal/Karakter Tutarlılığı)
                if master_seed == -1:
                    try:
                        info_dict = json.loads(data.get("info", "{}"))
                        master_seed = info_dict.get("seed", -1)
                        print(f"📌 Görsel Tutarlılık Sağlandı: Sonraki tüm sahneler Seed: {master_seed} ile üretilecek.")
                    except Exception as e:
                        print(f"Uyarı: Seed çekilirken hata oluştu ({e}). Rastgele üretilmeye devam edilecek.")
                        
            else:
                print(f"Hata: API, Sahne {scene_number} için resim verisi döndürmedi.")
                
        except requests.exceptions.ConnectionError:
            print("\nKRİTİK HATA: Stable Diffusion WebUI'ye ulaşılamıyor!")
            print(f"Lütfen WebUI'ın açık olduğundan ve URL'nin doğru olduğundan emin olun: {api_url}")
            print("(--api parametresiyle başlattığınızı kontrol edin)\n")
            break
        except requests.exceptions.Timeout:
            print(f"Hata: Sahne {scene_number} çizimi zaman aşımına uğradı.")
        except requests.exceptions.RequestException as e:
            print(f"Hata: Sahne {scene_number} çizilirken API isteğinde sorun oluştu: {e}")
            break
            
    return generated_image_paths

if __name__ == "__main__":
    load_dotenv()
    
    # Test amaçlı Dummy Senaryo
    dummy_scenario = [
        {
            "scene_number": 1,
            "narration_text": "O, karanlığın içinden gelen sessiz bir gölgeydi.",
            "sd_prompt": "cinematic lighting, ultra realistic, dark and gritty, medieval mysterious knight standing in shadows, fog, 8k, vertical portrait",
            "negative_prompt": "cartoon, illustration, low quality, deformed faces, ugly",
            "sfx_tag": "<wind_howling>"
        }
    ]
    
    print("Painter Testi Başlatılıyor...\n")
    resim_yollari = generate_images(dummy_scenario)
    
    print("\nÜretilen Resimlerin Listesi:")
    print(resim_yollari)

