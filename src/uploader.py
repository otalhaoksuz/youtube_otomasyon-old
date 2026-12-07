import os
import time
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def upload_to_youtube(
    video_path: str, 
    target_name: str, 
    tags: list = None, 
    category_id: str = "27"
) -> str:
    """
    Oluşturulan MP4 dosyasını YouTube'a otonom şekilde yükler.
    Kimlik doğrulama için ana dizindeki 'client_secret.json' dosyasını okur.
    Onaydan sonra session'ı 'token.json' olarak kaydeder.
    """
    if not os.path.exists(video_path):
        print(f"Hata: {video_path} dosyası bulunamadı. Lütfen önce videoyu render alın.")
        return ""

    # Dinamik başlık ve açıklamaya otomatik hashtag ekleme kuralları
    final_title = f"{target_name}: Tarihin En Karanlık Sırrı #shorts #history"
    
    final_description = (
        f"Tarihin tozlu sayfalarında gizli kalmış, kan donduran bir gerçek daha gün yüzüne çıkıyor... 🩸 "
        f"{target_name} hakkındaki bu karanlık sırrı daha önce duymuş muydunuz?\n\n"
        f"👁️ Daha fazla gizemli ve ürpertici tarihi olay için videoyu beğenmeyi ve kanala abone olmayı unutmayın!\n"
        f"Sizin favori karanlık tarihi figürünüz kim? Yorumlarda buluşalım. 👇\n\n"
        f"#history #truecrime #mystery #shorts #scary #belgesel #gizem"
    )
    
    final_tags = ["history", "truecrime", "mystery", "shorts", "scary"]
    if tags:
        final_tags.extend(tags)

    # Kimlik Doğrulama (OAuth 2.0)
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Mevcut token yenileniyor...")
            creds.refresh(Request())
        else:
            if not os.path.exists("client_secret.json"):
                print("KRİTİK HATA: Proje kök dizininde 'client_secret.json' dosyası bulunamadı!")
                print("Lütfen OAuth 2.0 Client IDs dosyasını indirerek buraya adını 'client_secret.json' olarak koyun.")
                return ""
                
            print("Giriş yapmanız gerekiyor. Tarayıcı penceresi açılacak...")
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)

        # Onaylanan token'ı gelecekte bir daha sormadan kullanmak üzere kaydet
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    # Yükleme İşlemi Başlıyor
    try:
        youtube = build("youtube", "v3", credentials=creds)

        body = {
            "snippet": {
                "title": final_title,
                "description": final_description,
                "tags": final_tags,
                "categoryId": category_id
            },
            "status": {
                "privacyStatus": "public", # CANLI YAYIN (Production) Ayarı: Herkese açık.
                "selfDeclaredMadeForKids": False
            }
        }

        # Videoyu resumable upload (parçalı/devam edilebilir) moduyla hazırlama
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")

        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        print(f"\nOtonom canlı yayın yüklemesi başladı: {os.path.basename(video_path)}")
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"Yükleme İlerlemesi: %{int(status.progress() * 100)}")

        video_id = response.get("id")
        video_url = f"https://youtu.be/{video_id}"
        
        # Ekstra ANSI renk kodlarıyla belirgin basım
        YEŞİL = '\033[92m'
        KALIN = '\033[1m'
        BİTİR = '\033[0m'
        print(f"\n{YEŞİL}{KALIN}======================================================{BİTİR}")
        print(f"{YEŞİL}{KALIN}   [YAYINLANDI] Video Tum Dunyaya Acildi!   {BİTİR}")
        print(f"{YEŞİL}{KALIN}======================================================{BİTİR}")
        print(f"🎥 İzleme Linki: {video_url}")
        
        return video_url

    except HttpError as e:
        print("\n❌ API Hatası (HttpError): YouTube Data API Kotasını aşmış olabilirsiniz veya istekte hata var.")
        print(f"Hata Detayı: {e}")
        return ""
    except Exception as e:
        print(f"\n❌ Beklenmeyen Yükleme Hatası: {e}")
        return ""

if __name__ == "__main__":
    # Test bloğu
    test_video = "workspace/temp/final_video.mp4"
    print("Uploader Testi Başlatılıyor (Önce client_secret.json gerekecek)...\n")
    upload_to_youtube(video_path=test_video, target_name="Kazıklı Voyvoda Testi")
