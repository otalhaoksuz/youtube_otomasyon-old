# INFAMOUS_BOT 🧟‍♂️🎥
**Otonom Karanlık Tarih & Gerilim Belgeseli Üreticisi (YouTube Shorts / TikTok)**

INFAMOUS_BOT, tarihin en karanlık sırlarını, uç noktadaki gizemli karakterlerini ve tüyler ürpertici suçlularını konu alan yüksek gerilimli dikey belgesel videolarını **uçtan uca (End-to-End) otonom** olarak üreten bir yapay zeka sistemidir.

Bu yapay zeka laboratuvarı sadece basit metinleri videoya çevirmez; **YouTube Shorts algoritmasını hackleyen** ("Hook", "Open Loop", "Kusursuz Döngü") profesyonel senaryo taktiklerini kullanır. Cerrahi kurgu, pürüzsüz kamera hareketleri, spiker dublajındaki duygu yönetimi ve kendi hafızasındaki (database) sıradaki kurbanı YouTube'a (Otonom Yayıncı) taşıyan ölümcül bir üretim hattıdır.

---

## 🧪 Test ve Çalıştırma Komutları Merkezi

Aradan aylar geçtiğinde veya sisteme sadece ufak bir test yapmak istediğinizde direkt bu komutlara başvurun:

*   **`python real-test.py`** = Tüm sistemi baştan sona çalıştırır (Senaryo, Çizim, Ses, Kurgu) ve final videosunu diske koyar ancak **YouTube'a asssla yüklemez** ve DB'de o hedefi dondurmaz (Mükemmel "Dry Run" simülasyonu).
*   **`python main.py`** = Test sürecini bırakıp tam otonom üretim tesisini başlatır! Videoyu baştan sona yaratır, YouTube'da Public (Canlı) yayına sokar ve veritabanını "published" (yayınlandı) olarak işaretleyip döngüyü kapatır.
*   **`python src/brain.py`** = Sadece yapay zeka beynini test eder. Tüm sistemi uyandırmadan Gemini'a senaryo yazdırıp oluşturulan JSON belgesini ekrana basar.
*   **`python src/database.py`** = Sadece projenin hafızasını test eder. Sıradaki kurbanı gösterir ve listelerdeki 100 kişinin tamamlanıp tamamlanmadığını denetler (Gerekirse yeni 100 hedef yaratır).
*   **`python src/uploader.py`** = Yayın motorunu test eder. Önceden renderlanmış (`workspace/temp/final_video.mp4`) klasöründeki MP4 dosyanızı manuel olarak YouTube Shorts'a gönderip `token` denetimi yapar.

---

## 🛠 Projede Kullanılan Teknolojiler ve API'ler

Proje, birbirine entegre ancak bağımsız mikro-servis mantığında çalışır:

1. **Beyin / Senarist (`google-genai` / Gemini 3.1 Flash Lite Preview)**: Sistem yöneticisidir. Pydantic şablonlarıyla JSON senaryolar yazar, "Prompt Mühendisliği" kurallarıyla hikayeyi loop'a alır. Ayrıca Veritabanındaki (Hafıza) 100 gizemli hedef ismini otonom doldurur.
2. **Görsel Dağıtım / Ressam (`Stable Diffusion WebUI API`)**: DPM++ 2M Karras algoritmasıyla çalışır. REST API üzerinden (Lokal) `realisticVision` tarzı karanlık model dosyalarını saniyeler içinde VRAM'e aktararak karanlık tonlarda (9:16) resimler çizer. Titremeyi ve ucuz pikselleri `Negative Prompt` kurallarıyla yok eder.
3. **Dublör / Ses Motoru (`ElevenLabs API`)**: Gelişmiş tiyatro okumasına sahip metinden sese (TTS) servisidir. Sesle beraber API'den `timestamps` (milisaniyelik kelime etiketleri) dönerek Karaoke (Biriktirmeli) altyazılar için ham veri üretir.
4. **VFX ve Kurgu Masası (`moviepy 1.0.3` & `Pillow` & `ImageMagick`)**: Cerrahi kesim panosu. Ses kliklerini giderir, kamerayı 4 farklı yöne pürüzsüzce (30 FPS) kaydırır ve arkaplan gerilim müziklerini harmanlayıp render alır.
5. **Yayın Motoru (`google-api-python-client`)**: YouTube Data API v3 kullanarak sisteme entegre edilen projeye Headless (OAuth2) Shorts yüklemesi gerçekleştirir. 

---

## 📂 Dosya Hiyerarşisi ve Modüllerin Derin Anatomisi

Projeyi uzun süre bırakıp döndükten sonra "Nerede, ne işlem yapılıyordu?" düşüncesinden kurtulmak için bu haritayı okuyun.

### 🌟 Ana Merkez
*   **`main.py`**: Projenin Orkesra şefidir. Çalıştığında önce `workspace/` içindeki önceki videodan kalan "Çöpleri" (eski mp3 ve resimler) siler. Sonra Database'den aldığı kurbanı *brain -> painter -> voice -> editor -> uploader* sıralı döngüsüyle baştan sona işler. Geriye insan müdahalesi bırakmaz.
*   **`real-test.py`**: Uploader modülünün pasif edildiği ve Database etiketlerinin ("published") dondurulduğu güvenlik kalkanlı Test şefidir. API kalitesini görmek için render almak istediğinizde bunu kullanırsınız.

### 🧩 Kaynak Kodları (`/src` Klasörü)
*   **`database.py`**: Sistem hafızasıdır. İlk çalıştırmada listede 100 ünlü suçlu/haini arar. Mevcut değilse Gemini zekasıyla yeni ve benzersiz bir 100 kişilik liste (`workspace/database.json`) üretir. Tüm hedefler bitince kendi kendine veri kazarak yeni liste yaratır.
*   **`brain.py`** (Zeki Yazar): Projenin zekası buradadır. Gelen hedef ismini işler ve "YouTube Algoritma Taktiklerini" devreye sokarak 6 Sahneli JSON döndürür.
    *   *Senaryo Kancası:* İlk 3 saniyede soru atar, Merhaba/Bugün gibi klişeleri reddeder.
    *   *Ses İllüzyonu:* Cümleleri fısıltı `(...)`, vurucu ve kısa formatlarda yazdırır. Rakamları (1945, IV vs) İngilizce telaffuzu yapıp sistemi bozmasın diye kesin olarak metne (bin dokuz yüz kırk beş) çevirtir, ALL-CAPS yasaklanmıştır (Türkçe karakterleri bozmasın diye tırnak kullanılır).
    *   *Kusursuz Döngü (Anti-Stutter Köprüsü):* 6. Sahnenin sonunu 1. Sahnenin başına gramer olarak hizalar (Perfect Looping) ve izleyicinin videoyu fark etmeden ikinci kez izlemesini sağlar. Yapay zekanın kelime tekrarı yapması ("kekelemesi") kesin olarak yasaklanmıştır; 6. sahnenin son cümlesi, 1. sahnenin ilk cümlesine kusursuzca pas atan doğal bir bağlaç/köprü olarak tasarlanır.
*   **`painter.py`** (Lokal Ressam): Senaryodaki karanlık detayları barındıran Stable Diffusion API çağrı kısmıdır. 
    *   *Seed Tutarlılığı (Consistency):* Bir videonun ilk sahnesi başarılı çizildiğinde kullanılan sanat "Seed" nosunu (örneğin: `7319451`) kopya eder ve tüm 6 sahneye aynı geni zorla basar. Bu, yüzlerin ve kostümlerin videonun sonuna kadar tutarlı kalmasını sağlar. Ayrıca `target_model` destekleyerek VRAM'de on-demand model (Checkpoint) değiştirir.
*   **`voice.py`**: Senaryodaki safiyane metinleri ve vurguları alıp ElevenLabs'e sese dönüştürmesi için gönderir. İki şey çıkarır: `_audio.mp3` ve kurgu masası için kelimelerin başlangıç-bitiş saliselerini veren `_timestamps.json`.
*   **`editor.py`** (Sihirli ve Agresif Kurgu Laboratuvarı): Videonun Hollywood kalitesini aldığı laboratuvardır.
    *   *Surgical Trim (Cerrahi Kesim):* Sahneler arası ölüm sessizliklerini (dead air) yok eder. ElevenLabs'den gelen son kelimenin konuştuğu bittiği anda videoyu jiletle `0.15s` toleransla keser! Uçlarına 0.05slik milisaniyelik `fade in/out` ekler. Seste tıklama (artifact) veya nefes kalmaz, sahneler yağ gibi akar.
    *   *Anti-Titreme ve Pan:* Önceden sahneyi dinamik olarak resizelayıp titremesine neden olan zayıflık temizlenmiştir. Her resmi sadece statik 1 kez hedef ölçünün %15 fazlasına büyütür ve Python Random seçimiyle 4 yönden birisine yavaşça pan/zoom (kaydırma) yapar.
    *   *Accumulative Karaoke:* ElevenLabs timestamp'leri ile altyazıları hesaplar (Space width vs.) alt alta alır ve yanıp sönmek yerine ekranda biriken, okunması keyifli yapıda 30 FPS render'lar ve arka plan müziğini (loop+volumex=0.08) ile alt yapıya gömer.
*   **`uploader.py`**: Tüm otonom eylemin dünyaya çıktığı roket platformudur. OAuth akışındaki `token.json` dosyası durduğu sürece bir defa verdiğiniz yutube yetki izinleriyle hiçbir captcha veya tarayıcı sormadan public/live olarak MP4 dosyasını gönderir. Açıklamaları izleyiciyi yorumlara (interaction) çekecek kalıplarla yapar.

### 🏭 Çalışma Sahası (`/workspace` Klasörü)
`database.json` statüleri (pending/published) kalıcı olarak arşivlerken, `/images`, `/audio`, `/temp` klasörleri her `main.py` çalıştığında silinip dinamik olarak baştan yaratılır. Unutmamanız gereken **TEK SİHİR**:
*   `workspace/background_music/` klasörüdür. Sistemi kalıcı olarak ayağa kaldırdığınızda gerilimli "True Crime/Belgesel" fon müziklerinizi (mp3) buranın içine sürekli yığabilirsiniz. `editor.py` her videoda içlerinden rastgele seçecektir.

---

## ⚡ Kayıp Yıllardan Sonra Sistemi Diriltme Rehberi

Eğer aylar, yıllar sürdü ve başka bir bilgisayara/server'a geçiş yaptıysanız, sadece şu rotayı izleyin ve robot hemen çalışmaya dönecektir:

1. Konsolu açıp projenin pip canavarlarını ayağa kaldırın: `pip install -r requirements.txt` (Environment Virtual yapmanızı öneririz).
2. Kayıp ihtimaline karşı `.env` dosyasını temin edip (API KEY'ler: GEMINI, ELEVENLABS vb.) doldurduğunuza emin olun.
3. Arka planda **Stable Diffusion Local API** servisini (`--api` parametreli terminal ile `127.0.0.1:7860`) çalıştırmayı UNUTMAYIN. Sistem karanlığı çizmek için bu URL portuna post atar.
4. Bilgisayarınızda Imagemagick kurulu ve `C:\Program Files\ImageMagick-...\magick.exe` yolu `editor.py` içerisine tanımlanmış olmalıdır. (Yazıyı fonta bu araç basar).
5. `client_secret.json` ana dizindeyse sorunsuz YouTube upload yapılır. Tarayıcı izinleri bozulmuşsa (Örn: kanal parolası değişmişse) `token.json` silin, betik kendisi tarayıcıdan yeniden yetki (auth) isteyecek ve döngüyü yeniden sonsuza sabitleyecektir.
6. Gerilim Müziklerinizi `workspace/background_music/` içine attınız mı gözatın.
7. Otonom üretim için `python main.py` yazınız ve bir kahve alın, kanalın büyüyüşünü keyifle izleyin.

---
*INFAMOUS_BOT, tarihin gizemlerini sanata dönüştürmek ve algoritma hacklemek üzere, özel kurallarla sıfırdan dizayn edilmiştir.*
