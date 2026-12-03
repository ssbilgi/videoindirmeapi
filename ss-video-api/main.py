from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp

app = FastAPI(title="SS Yazılım Video API")

# Sadece kendi sitenizden gelen isteklere izin verin (Güvenlik)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Canlıya alınca ["https://ssbilgi.com", "https://isyazilim.com"] yapabilirsiniz
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "SS Yazılım Video API Aktif"}

@app.get("/api/info")
def get_video_info(url: str):
    if not url:
        raise HTTPException(status_code=400, detail="URL gerekli")

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "format": "best[ext=mp4]/best",
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Doğrudan indirilebilir MP4 bağlantısını ve başlığı al
            video_url = info.get("url")
            title = info.get("title", "ss-video")
            thumbnail = info.get("thumbnail", "")
            duration = info.get("duration", 0)

            # Alternatif formatları listele
            formats = []
            for f in info.get("formats", []):
                if f.get("ext") == "mp4" and f.get("acodec") != "none" and f.get("vcodec") != "none":
                    formats.append({
                        "quality": f.get("format_note") or f"{f.get('height', '')}p",
                        "url": f.get("url")
                    })

            return {
                "success": True,
                "title": title,
                "thumbnail": thumbnail,
                "duration": duration,
                "direct_url": video_url,
                "formats": formats[-3:] if formats else [{"quality": "HD MP4", "url": video_url}]
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video çözümlenemedi: {str(e)}")
