import requests
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import MediaFile, Transcript
from .utils import generate_file_hash
import json

FASTAPI_TRANSCRIBE_URL = "http://127.0.0.1:8001/transcribe"
FASTAPI_SUMMARIZE_URL  = "http://127.0.0.1:8001/summarize"
FASTAPI_YOUTUBE_URL    = "http://127.0.0.1:8001/transcribe-youtube"


def upload_page(request):
    return render(request, "upload.html")


def _get_summary(transcript_text: str) -> str:
    """Call FastAPI /summarize and return the summary string."""
    try:
        resp = requests.post(
            FASTAPI_SUMMARIZE_URL,
            json={"text": transcript_text},
            timeout=60,
        )
        if resp.status_code == 200:
            return resp.json().get("summary", "")
    except Exception:
        pass
    return ""


def upload_media(request):
    if request.method == "POST":
        file = request.FILES["file"]
        file_hash = generate_file_hash(file)
        task = request.POST.get("task", "transcribe")  # "transcribe" | "translate"

        # Check duplicate — only cache when task matches
        cache_key = f"{file_hash}_{task}"
        existing = MediaFile.objects.filter(file_hash=file_hash).first()

        if existing:
            transcript = Transcript.objects.filter(media=existing, task=task).first()
            if transcript:
                return JsonResponse({
                    "source": "database",
                    "transcript": transcript.text,
                    "summary": transcript.summary,
                    "language": transcript.detected_language,
                    "task": task,
                })
            else:
                media = existing
        else:
            media = MediaFile.objects.create(
                file=file,
                file_hash=file_hash,
                file_type=file.content_type
            )

        # Send to FastAPI Whisper, forwarding the task param
        with open(media.file.path, "rb") as f:
            response = requests.post(
                FASTAPI_TRANSCRIBE_URL,
                files={"file": f},
                data={"task": task},   # multipart form field
            )

        if response.status_code != 200:
            return JsonResponse({
                "error": f"FastAPI error: {response.status_code}",
                "details": response.text
            }, status=500)

        try:
            result = response.json()
            transcript_text = result.get("text", "")
            detected_language = result.get("language", "unknown")
        except json.JSONDecodeError as e:
            return JsonResponse({
                "error": "Invalid JSON response from FastAPI",
                "details": response.text,
                "exception": str(e)
            }, status=500)

        # Generate summary
        summary_text = _get_summary(transcript_text)

        Transcript.objects.create(
            media=media,
            text=transcript_text,
            summary=summary_text,
            detected_language=detected_language,
            task=task,
            status="completed"
        )

        return JsonResponse({
            "source": "whisper",
            "transcript": transcript_text,
            "summary": summary_text,
            "language": detected_language,
            "task": task,
        })


@csrf_exempt
def summarize_transcript(request):
    """
    Accept a raw transcript via POST (JSON body) and return its summary.
    No file upload needed – paste the transcript text directly.
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    try:
        body = json.loads(request.body)
        text = body.get("text", "").strip()
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    if not text:
        return JsonResponse({"error": "text field is required"}, status=400)

    summary = _get_summary(text)
    if not summary:
        return JsonResponse({"error": "Failed to generate summary"}, status=500)

    return JsonResponse({"summary": summary})


@csrf_exempt
def process_youtube(request):
    """
    Accept a YouTube URL via POST (JSON body), download + transcribe via
    FastAPI/Whisper, generate a summary, store in DB, and return results.
    """
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    try:
        body = json.loads(request.body)
        youtube_url = body.get("url", "").strip()
        task = body.get("task", "transcribe")  # "transcribe" | "translate"
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)

    if not youtube_url:
        return JsonResponse({"error": "url field is required"}, status=400)

    # Simple deduplication by URL hash + task
    import hashlib
    url_hash = hashlib.sha256(f"{youtube_url}_{task}".encode()).hexdigest()

    existing = MediaFile.objects.filter(file_hash=url_hash).first()
    if existing:
        transcript = Transcript.objects.filter(media=existing, task=task).first()
        if transcript:
            return JsonResponse({
                "source": "database",
                "transcript": transcript.text,
                "summary": transcript.summary,
                "language": transcript.detected_language,
                "task": task,
                "title": existing.file_type,   # we store the title in file_type for YouTube
                "duration": 0,
            })

    # Call FastAPI to download + transcribe
    try:
        resp = requests.post(
            FASTAPI_YOUTUBE_URL,
            json={"url": youtube_url, "task": task},
            timeout=600,   # YouTube videos can be long
        )
    except requests.exceptions.RequestException as e:
        return JsonResponse({"error": f"FastAPI connection error: {e}"}, status=502)

    if resp.status_code != 200:
        try:
            err_detail = resp.json().get("error", resp.text)
        except Exception:
            err_detail = resp.text
        return JsonResponse({"error": f"FastAPI error: {err_detail}"}, status=500)

    try:
        result = resp.json()
        transcript_text   = result.get("text", "")
        detected_language = result.get("language", "unknown")
        video_title       = result.get("title", youtube_url)
        duration          = result.get("duration", 0)
    except json.JSONDecodeError as e:
        return JsonResponse({"error": "Invalid JSON from FastAPI", "details": resp.text}, status=500)

    # Generate summary
    summary_text = _get_summary(transcript_text)

    # Persist to DB (use file_type column to store video title for YouTube entries)
    if not existing:
        media = MediaFile.objects.create(
            file="",           # no file on disk for YouTube
            file_hash=url_hash,
            file_type=video_title,
        )
    else:
        media = existing

    Transcript.objects.get_or_create(
        media=media,
        task=task,
        defaults={
            "text": transcript_text,
            "summary": summary_text,
            "detected_language": detected_language,
            "status": "completed",
        },
    )

    return JsonResponse({
        "source": "whisper",
        "transcript": transcript_text,
        "summary": summary_text,
        "language": detected_language,
        "task": task,
        "title": video_title,
        "duration": duration,
    })