from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import yt_dlp
import urllib.request
import os
import re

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
        # Hem YouTube hem Instagram için en uyumlu esnek format seçimi
        "format": "best[ext=mp4][acodec!=none][vcodec!=none]/best[ext=mp4]/best",
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        }
    }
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
            raw_title = info.get("title", "ss-video")
            # Dosya adı için güvenli karakter temizliği
            safe_title = re.sub(r'[\\/*?:"<>|]', "", raw_title)[:60].strip() or "ss-video"
            thumbnail = info.get("thumbnail", "")
            video_url = info.get("url")

            formats = []
            for f in info.get("formats", []):
                if f.get("ext") == "mp4" and f.get("acodec") != "none" and f.get("vcodec") != "none" and f.get("url"):
                    formats.append({
                        "quality": f.get("format_note") or f"{f.get('height', 'HD')}p",
                        "url": f.get("url")
                    })

            selected_formats = formats[-2:] if formats else [{"quality": "HD MP4", "url": video_url}]

            return {
                "success": True,
                "title": safe_title,
                "thumbnail": thumbnail,
                "direct_url": selected_formats[-1]["url"],
                "formats": selected_formats
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video çözümlenemedi: {str(e)}")

# Yeni sekme açmadan doğrudan cihazına .mp4 olarak indirten uç nokta
@app.get("/api/download")
def download_video(video_url: str, title: str = "ss-video"):
    if not video_url:
        raise HTTPException(status_code=400, detail="Video akış adresi eksik")

    try:
        req = urllib.request.Request(
            video_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            }
        )
        remote_stream = urllib.request.urlopen(req, timeout=30)

        def iterfile():
            while True:
                chunk = remote_stream.read(65536)
                if not chunk:
                    break
                yield chunk

        safe_filename = re.sub(r'[^a-zA-Z0-9_-]', '_', title)[:50] or "ss-video"
        headers = {
            "Content-Disposition": f'attachment; filename="{safe_filename}.mp4"'
        }
        return StreamingResponse(iterfile(), media_type="video/mp4", headers=headers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"İndirme akışı başlatılamadı: {str(e)}")
