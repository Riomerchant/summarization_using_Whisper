from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import whisper
import shutil
import os
import traceback
import uuid
import yt_dlp

# Add ffmpeg to PATH
ffmpeg_path = r"C:\ffmpeg\ffmpeg-master-latest-win64-gpl\bin"
if ffmpeg_path not in os.environ.get("PATH", ""):
    os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ.get("PATH", "")

app = FastAPI()

model = whisper.load_model("base")  # lightweight model

UPLOAD_DIR = "temp"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class SummarizeRequest(BaseModel):
    text: str


class YouTubeRequest(BaseModel):
    url: str
    task: str = "transcribe"   # "transcribe" | "translate"


def extractive_fallback(text: str, num_sentences: int = 5) -> str:
    """Simple extractive summary – picks the first N sentences and combines them into a paragraph."""
    import re
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    picked = sentences[:num_sentences]
    paragraph = " ".join(s for s in picked if s)
    return paragraph or text[:300]


@app.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    task: str = Form("transcribe"),   # "transcribe" | "translate"
):
    try:
        file_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # task="translate" forces Whisper to output English
        result = model.transcribe(file_path, task=task)

        return {
            "text": result["text"],
            "language": result.get("language", "unknown"),
            "task": task,
        }
    except Exception as e:
        error_msg = str(e)
        tb = traceback.format_exc()
        print(f"Error: {error_msg}")
        print(tb)
        return JSONResponse(
            status_code=500,
            content={
                "error": error_msg,
                "traceback": tb
            }
        )


@app.post("/summarize")
async def summarize(req: SummarizeRequest):
    """
    Accept a transcript string and return a paragraph summary using Whisper.
    Uses extractive summarization (first 5 sentences combined into a paragraph).
    """
    text = req.text.strip()
    if not text:
        return JSONResponse(status_code=400, content={"error": "No text provided."})

    try:
        summary = extractive_fallback(text)
        return {"summary": summary}

    except Exception as e:
        tb = traceback.format_exc()
        print(f"Summarize error: {e}\n{tb}")
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.post("/transcribe-youtube")
async def transcribe_youtube(req: YouTubeRequest):
    """
    Accept a YouTube URL, download the audio with yt-dlp, transcribe it
    with Whisper, then clean up the temp file.
    """
    temp_path = os.path.join(UPLOAD_DIR, f"yt_{uuid.uuid4().hex}")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": temp_path + ".%(ext)s",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "128",
        }],
        "quiet": True,
        "no_warnings": True,
    }

    audio_file = temp_path + ".mp3"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(req.url, download=True)
            video_title = info.get("title", "YouTube Video")
            duration = info.get("duration", 0)  # seconds

        if not os.path.exists(audio_file):
            # fallback: yt-dlp may pick a different ext
            candidates = [f for f in os.listdir(UPLOAD_DIR) if f.startswith(os.path.basename(temp_path))]
            if candidates:
                audio_file = os.path.join(UPLOAD_DIR, candidates[0])
            else:
                return JSONResponse(status_code=500, content={"error": "Audio download failed — file not found."})

        result = model.transcribe(audio_file, task=req.task)

        return {
            "text": result["text"],
            "language": result.get("language", "unknown"),
            "task": req.task,
            "title": video_title,
            "duration": duration,
        }

    except Exception as e:
        tb = traceback.format_exc()
        print(f"YouTube transcribe error: {e}\n{tb}")
        return JSONResponse(status_code=500, content={"error": str(e), "traceback": tb})

    finally:
        # Clean up downloaded audio
        for f in os.listdir(UPLOAD_DIR):
            if f.startswith(os.path.basename(temp_path)):
                try:
                    os.remove(os.path.join(UPLOAD_DIR, f))
                except OSError:
                    pass