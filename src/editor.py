import os
import json
import random

# MoviePy'a ImageMagick'in yerini zorla gösteriyoruz (Bunu moviepy import edilmeden ÖNCE yazmalıyız)
os.environ["IMAGEMAGICK_BINARY"] = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
import PIL.Image

# Pillow 10.0+ uyumluluğu için ANTIALIAS yaması (Monkey Patch)
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, TextClip, CompositeVideoClip, CompositeAudioClip, concatenate_videoclips
import moviepy.audio.fx.all as afx

def create_video(
    scenario: list, 
    image_dir="workspace/images", 
    audio_dir="workspace/audio", 
    bgm_dir="workspace/background_music", 
    output_path="workspace/temp/final_video.mp4",
    bgm_volume=0.08
) -> str:
    """
    brain.py'dan gelen senaryo ve voice.py'dan gelen JSON timestamps dosyalarını kullanarak 
    kelime kelime (Karaoke) akan, dinamik ve MÜZİKLİ bir YouTube Shorts videosu oluşturur.
    """
    # Gerekli dizinler yoksa oluştur
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    os.makedirs(bgm_dir, exist_ok=True)
    
    # 1. Arka Plan Müziği Havuzunu Kontrol Et
    bgm_files = [f for f in os.listdir(bgm_dir) if f.lower().endswith('.mp3')]
    selected_bgm = None
    if bgm_files:
        selected_bgm = random.choice(bgm_files)
        print(f"\n🎵 Arka Plan Müziği Seçildi: {selected_bgm} (Seviye: {bgm_volume})")
    else:
        print("\nUyarı: 'workspace/background_music' boş veya mp3 bulunamadı. Müziksiz devam ediliyor...")
    
    clips = []
    
    # 2. Her sahne için döngüyü başlat
    for scene in scenario:
        scene_num = scene.get("scene_number")
        
        img_path = os.path.join(image_dir, f"scene_{scene_num}.png")
        audio_path = os.path.join(audio_dir, f"scene_{scene_num}.mp3")
        timestamps_path = os.path.join(audio_dir, f"scene_{scene_num}_timestamps.json")
        
        # Dosyaların varlığını kontrol et
        if not os.path.exists(img_path) or not os.path.exists(audio_path) or not os.path.exists(timestamps_path):
            print(f"Hata: Sahne {scene_num} için resim, ses veya zamanlama (.json) eksik. Bu sahne atlanıyor...")
            continue

        print(f"\nSahne {scene_num} kurgulanıyor (Word-Level Karaoke)...")

        # --- A. JSON VERİSİ VE GERÇEK SÜRE HESABI (Surgical Trim) ---
        with open(timestamps_path, 'r', encoding='utf-8') as f:
            timestamps = json.load(f)
            
        last_word_end = 0.0
        if timestamps:
            last_word_end = timestamps[-1]['end']
            
        audio_clip = AudioFileClip(audio_path)
        
        # Yeni sıkılaştırılmış süre (Güvenlik için orijinal süreyi aşmasını engelledik)
        duration = min(last_word_end + 0.15, audio_clip.duration)
        if duration <= 0.2:
            duration = audio_clip.duration
            
        # Sesi Kırp (Subclip) ve Çift Taraflı Yumuşat (Fade In/Out)
        audio_clip = audio_clip.subclip(0, duration)
        audio_clip = audio_clip.audio_fadein(0.05).audio_fadeout(0.1)
        
        # --- B. GÖRSEL VE DİNAMİK PAN EFEKTİ (Titreme Çözümü) ---
        # 1. Resmi kare kare büyütmek yerine SADECE BİR KERE %15 büyüt
        base_w, base_h = 512, 912
        zoom_factor = 1.15
        new_w, new_h = int(base_w * zoom_factor), int(base_h * zoom_factor)
        
        img_clip = ImageClip(img_path).resize((new_w, new_h)).set_duration(duration)
        
        # 2. Rastgele bir kaydırma (Pan) animasyonu seç
        x_diff = new_w - base_w
        y_diff = new_h - base_h
        
        pan_direction = random.choice(['top_to_bottom', 'bottom_to_top', 'left_to_right', 'right_to_left'])
        
        if pan_direction == 'top_to_bottom': # Yukarıdan Aşağıya
            img_clip = img_clip.set_position(lambda t: ('center', -y_diff * (t / duration)))
        elif pan_direction == 'bottom_to_top': # Aşağıdan Yukarıya
            img_clip = img_clip.set_position(lambda t: ('center', -y_diff + (y_diff) * (t / duration)))
        elif pan_direction == 'left_to_right': # Soldan Sağa
            img_clip = img_clip.set_position(lambda t: (-x_diff * (t / duration), 'center'))
        elif pan_direction == 'right_to_left': # Sağdan Sola
            img_clip = img_clip.set_position(lambda t: (-x_diff + (x_diff) * (t / duration), 'center'))

        # --- C. KARAOKE ALTYAZILARI HİZALAMASI (Biriktirme) ---
        word_clips = []
        try:
            space_width = 15
            max_width = int(512 * 0.85)
            lines = []
            current_line = []
            current_w = 0
            
            # Satırlara bölme ve genişlik hesaplama
            for item in timestamps:
                word = item['word'].strip()
                if not word:
                    continue
                    
                temp_clip = TextClip(
                    word, 
                    fontsize=50,
                    font="Impact", 
                    color="yellow", 
                    stroke_color="black", 
                    stroke_width=2
                )
                w, h = temp_clip.size
                
                # Sığmıyorsa alt satıra atla
                if current_w + w > max_width and current_line:
                    lines.append(current_line)
                    current_line = []
                    current_w = 0
                    
                current_line.append({
                    "word": word,
                    "start": item['start'],
                    "end": item['end'],
                    "clip": temp_clip
                })
                current_w += w + space_width

            if current_line:
                lines.append(current_line)

            # Ekranda (Yatay Ortada / Dikey Altta) yerleşimi belirleme
            line_height = 60
            total_text_height = len(lines) * line_height
            start_y = 912 - total_text_height - 100
            
            y = start_y
            for line in lines:
                line_w = sum([item['clip'].w for item in line]) + space_width * (len(line) - 1)
                x = (512 - line_w) // 2
                
                for item in line:
                    clip = item['clip']
                    start_t = item['start']
                    end_t = item['end']
                    
                    # Accumulating/building reveal effect (Sahne sonuna dek birikir)
                    final_clip = clip.set_position((x, y)).set_start(start_t).set_end(duration)
                    word_clips.append(final_clip)
                    
                    x += clip.w + space_width
                    
                y += line_height
                
            # Resmi ve zamanlanmış kelimeleri paketle
            comp_clip = CompositeVideoClip([img_clip] + word_clips, size=(512, 912))
            
        except Exception as e:
            print(f"Uyarı: Sahne {scene_num} TextClip yapısı hatalı, altyazı atlandı: {e}")
            comp_clip = CompositeVideoClip([img_clip], size=(512, 912))

        # Ana spiker sesini klibe bağla ve listeye ekle
        comp_clip = comp_clip.set_audio(audio_clip)
        clips.append(comp_clip)
        
    if not clips:
        print("\nBirleştirilecek hiçbir klip bulunamadı!")
        return ""
        
    print(f"\nTüm sahneler ({len(clips)} adet) ardışık olarak birleştiriliyor...")
    final_video = concatenate_videoclips(clips, method="compose")
    
    # --- D. MÜZİK ENTEGRASYONU (CompositeAudio) ---
    if selected_bgm:
        try:
            print("Arka plan müziği hazırlanarak ana sese (Composite) yediriliyor...")
            bg_music = AudioFileClip(os.path.join(bgm_dir, selected_bgm))
            bg_music = bg_music.volumex(bgm_volume) # Ana sesi bastırmasın diye şiddeti kısıldı
            
            # Müziği, ana videonun sonuna kadar dönecek şekilde ayarla (loop)
            bg_music = afx.audio_loop(bg_music, duration=final_video.duration)
            
            # Final Video'daki (Spiker vs) ses ile bu fon müziğini aynı katmanda harmanla
            final_audio = CompositeAudioClip([final_video.audio, bg_music])
            final_video = final_video.set_audio(final_audio)
        except Exception as e:
            print(f"Uyarı: Müzik eklenirken bir hata oluştu, video sadece spiker sesiyle render edilecek. Hata: {e}")
            
    # --- E. RENDER (Final Çıktı) ---
    print("\nRender alınıyor, bu işlem videonun karmaşıklığına göre biraz zaman alabilir...")
    final_video.write_videofile(
        output_path, 
        fps=30, # Pürüzsüz animasyon ve titreme engellemesi için 30 FPS KESİNLİKLE ŞART
        codec="libx264", 
        audio_codec="aac"
    )
    
    print(f"\n✅ Final Video Başarıyla Oluşturuldu: {output_path}")
    return output_path

if __name__ == "__main__":
    dummy_scenario = [
        {
            "scene_number": 1,
            "narration_text": "O, karanlığın içinden gelen sessiz bir gölgeydi.",
            "sd_prompt": "cinematic lighting, ultra realistic, dark and gritty, medieval knight",
        }
    ]
    print("Editor Testi Başlatılıyor...\n")
    create_video(dummy_scenario)

