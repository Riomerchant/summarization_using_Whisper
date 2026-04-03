# YouTube Video Summarization Setup

## Overview
You can now summarize YouTube videos by providing just the video URL. The system will:
1. Download the audio from the YouTube video
2. Transcribe it using Whisper AI
3. Automatically generate a summary using Gemini AI
4. Cache results to avoid re-processing the same video

## Prerequisites

### 1. Install Required Dependencies
Run this command in your project directory:
```bash
pip install -r requirements.txt
```

Key packages needed:
- `yt-dlp` - For downloading YouTube videos
- `google-generativeai` - For summaries (if GEMINI_API_KEY is set)
- `torch` and `openai-whisper` - For transcription (already included)

### 2. Install FFmpeg
FFmpeg is required to convert downloaded YouTube videos to audio.

**Windows:**
1. Download from: https://ffmpeg.org/download.html
2. Extract to: `C:\ffmpeg\`
3. Add to PATH or the code will look for it at `C:\ffmpeg\ffmpeg-master-latest-win64-gpl\bin`

**Alternative (using Chocolatey):**
```bash
choco install ffmpeg
```

### 3. Set up Gemini API (Optional but Recommended)
For AI-powered summaries instead of simple bullet points:

1. Get API key from: https://aistudio.google.com/app/apikeys
2. Set environment variable:
   ```bash
   set GEMINI_API_KEY=your_api_key_here
   ```
   Or add to `.env` file and load it with `python-dotenv`

## How to Use

### Start the Servers
```bash
# Option 1: Windows Batch
start_servers.bat

# Option 2: PowerShell
.\start_servers.ps1
```

This will start:
- Django backend on: `http://127.0.0.1:8000`
- FastAPI service on: `http://127.0.0.1:8001`

### Access the Web Interface
1. Open browser: `http://127.0.0.1:8000`
2. Click on "🎥 YouTube Video" tab
3. Paste your YouTube URL (e.g., `https://www.youtube.com/watch?v=dQw4w9WgXcQ`)
4. (Optional) Toggle "Translate to English" if the video is in another language
5. Click "Download & Summarize"

### API Endpoint (Direct Usage)
```bash
curl -X POST http://127.0.0.1:8000/youtube/ \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=...",
    "task": "transcribe"
  }'
```

Response:
```json
{
  "source": "whisper",
  "transcript": "Full transcript text here...",
  "summary": "• Bullet point 1\n• Bullet point 2\n...",
  "language": "en",
  "task": "transcribe",
  "title": "Video Title",
  "duration": 600
}
```

## Features

### Translation Support
- Set `task: "translate"` to automatically convert any language to English
- Whisper will transcribe + translate in one step

### Result Caching
- Each video + task combination is cached by URL hash
- Re-processing the same video returns instant results from database
- Includes cached indicator in response

### Error Handling
- Graceful fallback if API key is missing (uses simple bullet-point extraction)
- Detailed error messages for debugging
- Automatic cleanup of temporary files

## Troubleshooting

### "FFmpeg not found"
- Add `C:\ffmpeg\ffmpeg-master-latest-win64-gpl\bin` to your PATH environment variable
- Or modify the path in `fastapi_service/main.py` line 7

### "yt-dlp not installed"
```bash
pip install yt-dlp
```

### "google.generativeai not found"
```bash
pip install google-generativeai
```

### Video takes too long / process hangs
- Check your internet connection
- Ensure ffmpeg is properly installed
- Look at FastAPI logs for detailed error messages

## Database Schema

The system uses these models (already defined):

**MediaFile**: Stores unique videos
- `file_hash`: URL hash for deduplication
- `file`: Not used for YouTube videos
- `file_type`: Stores video title

**Transcript**: Stores transcription results
- `media`: Foreign key to MediaFile
- `text`: Full transcript
- `summary`: AI-generated summary
- `detected_language`: Auto-detected language
- `task`: "transcribe" or "translate"
- `status`: Processing status
