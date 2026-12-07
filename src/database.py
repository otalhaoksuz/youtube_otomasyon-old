import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

DB_PATH = "workspace/database.json"

class HumanTarget(BaseModel):
    name: str = Field(description="Kişinin tarihi veya bilinen adı (örn: Guy Fawkes)")
    reason: str = Field(description="Kişinin neden ünlü, acımasız veya gizemli olduğuna dair kısa bir açıklama")
    status: str = Field(default="pending", description="Her yeni eklenen öğe için daima 'pending' olmalı.")

class TargetList(BaseModel):
    targets: list[HumanTarget]

def _fetch_new_targets_from_gemini() -> list:
    """Gemini API kullanarak tarihteki en karanlık, hain veya gizemli kişileri JSON formunda oluşturur."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Hata: GEMINI_API_KEY bulunamadı. Lütfen .env dosyasını kontrol edin.")
        return []

    client = genai.Client(api_key=api_key)
    
    system_instruction = (
        "Sen tarih, suç ve gizem konusunda uzmanlaşmış bir araştırmacısın. "
        "Bana tarihteki en karanlık, en gizemli, acımasız veya en büyük hain olarak bilinen karakterlerin "
        "kapsamlı bir listesini json formatında vereceksin. Her kayıt 'name' ve kısa açıklamalı 'reason' içermeli "
        "ve 'status' değeri 'pending' olmalıdır."
    )
    
    prompt = (
        "Bana dünya tarihinden (eski çağlardan modern döneme kadar uzanan) karışık şekilde tam 100 adet "
        "en karanlık figür, seri katil, diktatör, mafya lideri, manipülatör veya hainin listesini üret. "
        "Hepsinin adını ve neden karanlık/suçlu bilindiğini 1-2 cümleyle açıkla."
    )

    print("\n📡 Hafıza (Database) için Gemini'dan yeni 100 kişilik liste üretiliyor, bu işlem API'den dönene kadar sürebilir...")
    
    try:
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite-preview',
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=TargetList,
                temperature=0.7 # Çeşitliliği artırmak için 0.7 tercih edildi
            ),
        )
        if response.text:
            response_text = response.text.strip()
            
            # Bazı durumlarda model yine de markdown ekleyebilir, temizlemek için ufak bir önlem:
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            elif response_text.startswith("```"):
                response_text = response_text[3:]
                
            if response_text.endswith("```"):
                response_text = response_text[:-3]
                
            response_text = response_text.strip()
            print("Modelden yanıt başarıyla alındı.")
            
            result = json.loads(response_text)
            targets = result.get("targets", [])
            for t in targets:
                t["status"] = "pending" # Güvenlik için hepsini pending'e zorla
            return targets
        return []
    except Exception as e:
        print(f"Gemini API db oluşturma hatası: {e}")
        return []

def check_and_create_db():
    """Veritabanı (JSON) mevcut değilse baştan oluşturup ilk 100 veriyi doldurur."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    if not os.path.exists(DB_PATH):
        print(f"📂 Veritabanı bulunamadı! {DB_PATH} oluşturuluyor...")
        new_targets = _fetch_new_targets_from_gemini()
        if new_targets:
            db_data = {"targets": new_targets}
            with open(DB_PATH, "w", encoding="utf-8") as f:
                json.dump(db_data, f, ensure_ascii=False, indent=4)
            print(f"✅ Toplam {len(new_targets)} yeni hedef başarıyla {DB_PATH} dosyasına kaydedildi.")
        else:
            print("❌ Veritabanı oluşturulamadı.")

def is_list_finished(data: dict = None) -> bool:
    """Veritabanındaki tüm hedeflerin tamamlanıp tamamlanmadığını kontrol eder."""
    if data is None:
        if not os.path.exists(DB_PATH):
            return False
        with open(DB_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            
    for target in data.get("targets", []):
        if target.get("status") == "pending":
            return False
    return True

def get_next_target() -> dict:
    """Status değeri 'pending' olan ilk kişiyi döndürür. Eğer hepsi bittiyse yenilerini ekler."""
    check_and_create_db()
    
    if not os.path.exists(DB_PATH):
        return None
        
    with open(DB_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    # Acaba liste komple bitti mi?
    if is_list_finished(data):
        print("⚠️ Mevcut listedeki tüm isimler bitmiş! Yeni bir 100'lük liste çekilip veritabanına ekleniyor...")
        new_targets = _fetch_new_targets_from_gemini()
        if new_targets:
            data["targets"].extend(new_targets)
            with open(DB_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print(f"✅ {len(new_targets)} yeni hedef veritabanına 'append' edildi.")
        else:
            print("❌ Yeni hedefler çekilemedi.")
            return None
            
    # Listedeki ilk bekleyen (pending) öğeyi dön
    for target in data.get("targets", []):
        if target.get("status") == "pending":
            return target
            
    return None

def update_status(name: str):
    """Verilen isme sahip hedefin 'status' bilgisini 'published' olarak niteler."""
    if not os.path.exists(DB_PATH):
        return
        
    with open(DB_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    updated = False
    for target in data.get("targets", []):
        if target.get("name") == name:
            target["status"] = "published"
            updated = True
            break
            
    if updated:
        with open(DB_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"💾 Veri Kaydı: [{name}] isimli hedef başarıyla 'published' yapıldı.")
    else:
        print(f"⚠ Uyarı: Veritabanında [{name}] adında bir kayıt bulunamadığı için güncellenemedi.")

if __name__ == "__main__":
    # db modülünü test etmek için blok
    load_dotenv()
    
    print("Test: get_next_target() çalıştırılıyor (Yoksa oluşturacak)...")
    siradaki = get_next_target()
    
    if siradaki:
        print(f"\nSeçilen Hedef: {siradaki['name']} - {siradaki['reason']} (Durum: {siradaki['status']})")
        # update_status(siradaki['name']) # Test yaparken asıl veriyi bozmamak için kapalı tutuyoruz
    else:
        print("Hedef bulunamadı.")
