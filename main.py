from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp, subprocess, uuid, os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "Slice.ai backend running 🔥"}

@app.get("/download-clip")
def download_clip(url: str, start: float, end: float):
    job_id = str(uuid.uuid4())
    raw_path = f"/tmp/{job_id}_raw.mp4"
    out_path = f"/tmp/{job_id}_clip.mp4"
    try:
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4',
            'outtmpl': raw_path,
            'quiet': True,
            'merge_output_format': 'mp4',
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        duration = end - start
        subprocess.run([
            "ffmpeg", "-ss", str(start), "-i", raw_path,
            "-t", str(duration), "-c:v", "libx264",
            "-c:a", "aac", "-y", out_path
        ], check=True)
        if os.path.exists(raw_path):
            os.remove(raw_path)
        return FileResponse(out_path, media_type="video/mp4", filename="slice-clip.mp4")
    except Exception as e:
        return {"error": str(e)}
