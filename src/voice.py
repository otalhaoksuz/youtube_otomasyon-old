import os
import json
import base64
import requests
from dotenv import load_dotenv

def generate_audio(scenario: list, output_dir: str = "workspace/audio") -> list:
    """
    brain.py'dan gelen senaryo listesini okuyarak her sahne için ElevenLabs API'sine bağlanır 
    ve oluşturulan ses dosyalarını (MP3) ile zamanlama (timestamps) dosyalarını belirtilen klasöre kaydeder.
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("Hata: ELEVENLABS_API_KEY bulunamadı. Lütfen .env dosyanızı kontrol edin.")
        return []

    os.makedirs(output_dir, exist_ok=True)
    generated_files = []
    
    voice_id = os.getenv("ELEVENLABS_VOICE_ID")
    if not voice_id:
        raise ValueError("ELEVENLABS_VOICE_ID bulunamadı. Lütfen .env dosyanızı kontrol edin.")
        
    # Timestamps için yeni endpoint
    endpoint = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"
    
    headers = {
        "Content-Type": "application/json",
        "xi-api-key": api_key
    }
    
    for scene in scenario:
        scene_number = scene.get("scene_number")
        text = scene.get("narration_text", "")
        
        if not text:
            print(f"Uyarı: Sahne {scene_number} için okunacak metin (narration_text) bulunamadı.")
            continue
            
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75
            }
        }
        
        print(f"Sahne {scene_number} için seslendirme ve zamanlama isteği gönderiliyor...")
        
        try:
            response = requests.post(endpoint, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            
            data = response.json()
            
            # 1. MP3 Dosyasını Kaydet
            audio_base64 = data.get("audio_base64", "")
            if not audio_base64:
                print(f"Hata: Sahne {scene_number} için ses verisi alınamadı.")
                continue
                
            audio_bytes = base64.b64decode(audio_base64)
            audio_path = os.path.join(output_dir, f"scene_{scene_number}.mp3")
            
            with open(audio_path, "wb") as f:
                f.write(audio_bytes)
                
            # 2. Zamanlama JSON'unu Oluştur ve Kaydet (Karakterden Kelimeye dönüştür)
            timestamps_path = os.path.join(output_dir, f"scene_{scene_number}_timestamps.json")
            word_timestamps = []
            
            alignment = data.get("alignment")
            if alignment:
                chars = alignment.get("characters", [])
                starts = alignment.get("character_start_times_seconds", [])
                ends = alignment.get("character_end_times_seconds", [])
                
                current_word = ""
                current_start = 0.0
                
                for c, start, end in zip(chars, starts, ends):
                    if c.strip() == "":
                        if current_word:
                            word_timestamps.append({"word": current_word, "start": current_start, "end": end})
                            current_word = ""
                    else:
                        if not current_word:
                            current_start = start
                        current_word += c
                        
                # Son kelimeyi ekle
                if current_word and ends:
                    word_timestamps.append({"word": current_word, "start": current_start, "end": ends[-1]})
            
            with open(timestamps_path, "w", encoding="utf-8") as f:
                json.dump(word_timestamps, f, ensure_ascii=False, indent=4)
            
            print(f"Başarılı! Sahne {scene_number} ses dosyası ve zamanlama kaydedildi.")
            generated_files.append({"audio": audio_path, "timestamps": timestamps_path})
                
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                print("Hata: Geçersiz ElevenLabs API Anahtarı (401 Unauthorized).")
            elif response.status_code == 429:
                print("Hata: ElevenLabs Kota Aşımı veya Too Many Requests (429).")
            else:
                print(f"HTTP Hatası (Sahne {scene_number}): {response.status_code} - {response.text}")
            break
        except requests.exceptions.ConnectionError:
            print("\nKRİTİK HATA: ElevenLabs API'sine ulaşılamıyor. İnternet bağlantınızı kontrol edin.\n")
            break
        except requests.exceptions.Timeout:
            print(f"Hata: Sahne {scene_number} seslendirme işlemi zaman aşımına uğradı.")
        except Exception as e:
            print(f"Hata: Sahne {scene_number} seslendirilirken genel bir hata oluştu: {e}")
            break
            
    return generated_files

if __name__ == "__main__":
    load_dotenv()
    
    dummy_scenario = [
        {
            "scene_number": 1,
            "narration_text": "O, karanlığın içinden gelen sessiz bir gölgeydi.",
            "sd_prompt": "cinematic lighting, ultra realistic, dark and gritty, medieval mysterious knight standing in shadows, fog, 8k, vertical portrait",
            "negative_prompt": "cartoon, illustration, low quality, deformed faces, ugly",
            "sfx_tag": "<wind_howling>"
        }
    ]
    
    print("Voice Testi Başlatılıyor...\n")
    uretilen_dosyalar = generate_audio(dummy_scenario)
    
    print("\nÜretilen Dosyaların Listesi:")
    print(json.dumps(uretilen_dosyalar, indent=4, ensure_ascii=False))

