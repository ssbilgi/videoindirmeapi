from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import yt_dlp
import urllib.request

app = FastAPI(title="SS Yazılım Video API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "SS Yazılım Video API Aktif"}

def get_ydl_opts():
    opts = {
        "quiet": True,
        "no_warnings": True,
        "format": "best[ext=mp4]/best",
        # YouTube bot engelini aşmak için mobil istemci simülasyonu
        "extractor_args": {
            "youtube": {
                "player_client": ["android", "ios", "mweb"],
                "player_skip": ["webpage", "configs"]
            }
        },
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
        }
    }
    # Eğer cookies.txt dosyası yüklüyse otomatik kullanır
    import os
    if os.path.exists("cookies.txt"):
        opts["cookiefile"] = "cookies.txt"
    return opts

@app.get("/api/info")
def get_video_info(url: str):
    if not url:
        raise HTTPException(status_code=400, detail="URL gerekli")

    try:
        with yt_dlp.YoutubeDL(get_ydl_opts()) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get("title", "ss-video")
            thumbnail = info.get("thumbnail", "")
            video_url = info.get("url")

            formats = []
            for f in info.get("formats", []):
                if f.get("ext") == "mp4" and f.get("acodec") != "none" and f.get("vcodec") != "none":
                    formats.append({
                        "quality": f.get("format_note") or f"{f.get('height', '')}p",
                        "url": f.get("url")
                    })

            selected_formats = formats[-2:] if formats else [{"quality": "HD MP4", "url": video_url}]

            return {
                "success": True,
                "title": title,
                "thumbnail": thumbnail,
                "direct_url": selected_formats[-1]["url"],
                "formats": selected_formats
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video çözümlenemedi: {str(e)}")
