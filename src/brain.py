import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

class Scene(BaseModel):
    scene_number: int
    narration_text: str = Field(description="Spikerin okuyacağı gerilimli, vurucu, kısa cümle (Türkçe).")
    sd_prompt: str = Field(description="Stable Diffusion için İngilizce, 9:16 dikey formata uygun, karanlık ve sinematik görsel promptu (Örn: 'cinematic lighting, ultra realistic, dark and gritty, 17th century, a man in shadows, 8k, vertical portrait').")
    negative_prompt: str = Field(description="Standart negatif prompt, örn: 'cartoon, illustration, low quality, deformed faces, ugly'.")
    sfx_tag: str = Field(description="Efekt etiketi, örn: '<thunder>', '<knife_swish>', '<heartbeat>' veya '<none>'.")

def generate_scenario(topic: str) -> list:
    """
    Belirtilen konu hakkında gerilimli ve karanlık bir YouTube Shorts belgesel senaryosu oluşturur.
    """
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY bulunamadı. Lütfen .env dosyasını kontrol edin.")
            
        client = genai.Client(api_key=api_key)
        
        system_instruction = (
            "Sen YouTube Shorts algoritmasını uzman seviyede hackleyen, izleyiciyi ekrana kilitleyen, "
            "karanlık tarih ve 'true crime' efsaneleri yazan usta bir gerilim senaristi ve görsel yönetmensin. "
            "Yalnızca istenilen JSON formatında çıktı ver."
        )
        
        prompt = (
            f"Konu: '{topic}'\n\n"
            "Lütfen bu konu hakkında tam olarak 6 sahneli (1'den 6'ya), gerilimli ve çarpıcı bir YouTube Shorts belgeseli senaryosu yaz.\n\n"
            "ŞU 3 ALTIN KURALA İSTİSNASIZ UYACAKSIN:\n"
            "1. İLK 3 SANİYE KANCASI (Hook): Asla 'Merhaba', 'Bugün size...' gibi klişe girişler YAPMA. Hedef kişi ({topic}) hakkında kan donduran, şok edici bir soru veya iddia ile DİREKT konuya gir.\n"
            "2. AÇIK DÖNGÜ (Open Loop): Videonun başında izleyiciye çok gizli bir sırrın veya korkunç bir detayın sözünü ver (Örn: '...ama asıl korkunç olan, ölümünden sonra bulunan o gizli nottu.'). Bu sırrın detayını ve cevabını 5. veya 6. sahneye kadar SAKLA. İzleyici o sırrı öğrenmek için videonun sonunu beklemek zorunda hissetsin.\n"
            "3. KUSURSUZ DÖNGÜ (Perfect Looping) - DİKKAT:\n"
            "Videonun EN SON cümlesi (6. Sahnenin sonu), videonun EN İLK cümlesiyle (1. Sahnenin başı) gramer olarak birleşmelidir.\n"
            "ANCAK ÇOK ÖNEMLİ KURAL: Son cümle, ilk cümlenin kelimelerini KESİNLİKLE TEKRAR ETMEMELİDİR. Sadece ilk cümleye 'pas atan' bir köprü olmalıdır.\n"
            " - YANLIŞ ÖRNEK (Kelime tekrarı var, YASAK):\n"
            "   Sahne 1: 'Adolf Hitler bir sanatçı olsaydı ne olurdu?'\n"
            "   Sahne 6 Sonu: 'Peki o zaman Adolf Hitler bir' (Başa sarınca 'Adolf Hitler bir Adolf Hitler bir' oluyor. ÇOK YANLIŞ!)\n"
            " - DOĞRU ÖRNEK (Mükemmel köprü):\n"
            "   Sahne 1: 'Adolf Hitler bir sanatçı olsaydı ne olurdu?'\n"
            "   Sahne 6 Sonu: 'Tüm bu kanlı tarih, akıllara şu ürpertici soruyu getiriyor:'\n"
            "   (Video başa sardığında kusursuzca birleşir: '...akıllara şu ürpertici soruyu getiriyor: Adolf Hitler bir sanatçı olsaydı ne olurdu?') Senaryoyu KESİNLİKLE bu taktiğe uygun inşa et.\n\n"
            "ELEVENLABS SES YÖNLENDİRME KURALLARI:\n"
            "1. KESİNLİKLE kelimelerin tamamını BÜYÜK HARFLE yazma. Bu durum Türkçe 'I' ve 'İ' harflerinin yanlış telaffuz edilmesine sebep oluyor. Vurgu yapmak istediğin kelimeleri sadece tırnak içine al (Örn: O aslında bir 'canavardı'.)\n"
            "2. DOĞAL NEFES VE DURAKSAMALAR: Cümle aralarında gizem yaratmak, ritmi yavaşlatmak ve seslendirmenin doğal bir nefes almasını sağlamak için bol bol üç nokta (...) ve uzun tire (—) kullan.\n"
            "3. KISA VE VURUCU: Kısa ve vurucu cümleler kur. Uzun ve karmaşık cümleler seslendirmenin nefesini tüketir.\n"
            "4. RAKAMLAR VE ROMEN RAKAMLARI YASAK: Senaryonun içindeki 'narration_text' (seslendirme) metninde ASLA rakam (1, 2, 1945 vb.) veya Romen rakamı (I, II, IV, X vb.) KULLANMA. Bütün sayıları, tarihleri ve unvanları KESİNLİKLE Türkçe okunuşuyla, harflerle yazdır.\n"
            " - YANLIŞ: II. Dünya Savaşı 1945 yılında bitti.\n"
            " - DOĞRU: İkinci Dünya Savaşı... bin dokuz yüz kırk beş yılında bitti.\n"
            " - YANLIŞ: 3 adam, IV. Ivan'a suikast düzenledi.\n"
            " - DOĞRU: Üç adam... Dördüncü İvan'a suikast düzenledi.\n"
            " Bu kural seslendirme motorunun çökmemesi ve kusursuz telaffuz etmesi için HAYATİDİR."
        )

        response = client.models.generate_content(
            model='gemini-3.1-flash-lite-preview',
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=list[Scene],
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
            return result
        else:
            print("Gemini'den boş yanıt döndü.")
            return []
            
    except Exception as e:
        print(f"Hata oluştu: {e}")
        return []

if __name__ == "__main__":
    load_dotenv()
    print("Senaryo oluşturuluyor: Kazıklı Voyvoda (Vlad the Impaler)...")
    senaryo = generate_scenario("Vlad the Impaler (Kazıklı Voyvoda)")
    print("\nOluşturulan Senaryo (JSON):")
    print(json.dumps(senaryo, indent=4, ensure_ascii=False))
