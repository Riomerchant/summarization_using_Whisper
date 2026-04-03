# 🎙️ AI Transcriber & Summarizer

A powerful web application that transcribes audio/video files and YouTube videos, then generates intelligent summaries using AI. Built with Django, FastAPI, OpenAI Whisper, and Google Gemini.

## ✨ Features

- **Audio/Video File Transcription** - Upload local audio or video files and get instant transcripts
- **YouTube Video Support** - Transcribe YouTube videos by simply providing the URL
- **Multi-Language Support** - Transcribe in 99+ languages with automatic language detection
- **Translate to English** - Extract audio from non-English content and translate to English
- **AI Summaries** - Generate concise bullet-point summaries using Google Gemini AI
- **Result Caching** - Instant results on re-processing the same content
- **Modern Web UI** - Clean, responsive interface with real-time status updates
- **REST API** - Full API access for programmatic use

## 🛠️ Tech Stack

### Backend
- **Django 6.0** - Web framework and API endpoints
- **FastAPI 0.131** - High-performance async service for AI processing
- **Uvicorn** - ASGI server for FastAPI
- **SQLite** - Lightweight database for caching results

### AI/ML
- **OpenAI Whisper** - State-of-the-art speech-to-text transcription
- **Google Generative AI (Gemini 1.5 Flash)** - Intelligent summarization
- **yt-dlp** - YouTube video download & extraction

### Frontend
- **Vanilla JavaScript** - No framework dependencies
- **HTML5/CSS3** - Modern, responsive design

## 📋 Requirements

### System Requirements
- Python 3.9+
- FFmpeg (for audio/video processing)
- Node.js (optional, only if extending frontend)

### Python Dependencies
See `requirements.txt` for full list. Key packages:
- `django==6.0.2`
- `fastapi==0.131.0`
- `openai-whisper==20250625`
- `google-generativeai==2.5.1`
- `yt-dlp==2024.12.30`

## 🚀 Quick Start

### 1. Prerequisites Installation

**Install Python Dependencies:**
```bash
pip install -r requirements.txt
```

**Install FFmpeg:**

**Windows (using Chocolatey):**
```bash
choco install ffmpeg
```

**Windows (Manual):**
1. Download: https://ffmpeg.org/download.html
2. Extract to: `C:\ffmpeg\`
3. Add to PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install ffmpeg
```

### 2. Environment Setup

**Set up Gemini API (optional but recommended for better summaries):**
```bash
# Windows
set GEMINI_API_KEY=your_gemini_api_key_here

# Linux/macOS
export GEMINI_API_KEY=your_gemini_api_key_here
```

Get your free API key: https://aistudio.google.com/app/apikeys

### 3. Start Both Servers

**Windows (Batch):**
```bash
start_servers.bat
```

**Windows (PowerShell):**
```bash
.\start_servers.ps1
```

**Linux/macOS:**
```bash
# Terminal 1 - FastAPI Service
cd fastapi_service
uvicorn main:app --reload --port 8001

# Terminal 2 - Django Server
cd django_backend
python manage.py runserver
```

### 4. Access the Application

Open your browser and navigate to:
```
http://127.0.0.1:8000
```

## 📖 Usage Guide

### Web Interface

The application provides three main tabs:

#### 📁 Upload Audio / Video
1. Click "Upload Audio / Video" tab
2. Select a local audio or video file (MP3, WAV, M4A, MP4, MOV, etc.)
3. (Optional) Toggle "Translate to English" to convert non-English audio
4. Click "Transcribe & Summarize"
5. View transcript and summary in results

#### 🎥 YouTube Video
1. Click "YouTube Video" tab
2. Paste a YouTube URL
3. (Optional) Toggle "Translate to English"
4. Click "Download & Summarize"
5. Wait for processing (depends on video length)

#### 📝 Paste Transcript
1. Click "Paste Transcript" tab
2. Paste existing transcript text
3. Click "Generate Summary"
4. Get AI-powered summary instantly

### API Endpoints

#### Upload & Transcribe File
```bash
curl -X POST http://127.0.0.1:8000/upload/ \
  -F "file=@audio.mp3" \
  -F "task=transcribe"
```

Response:
```json
{
  "source": "whisper",
  "transcript": "Full transcript here...",
  "summary": "• Summary point 1\n• Summary point 2\n...",
  "language": "en",
  "task": "transcribe"
}
```

#### YouTube Transcription
```bash
curl -X POST http://127.0.0.1:8000/youtube/ \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=...",
    "task": "transcribe"
  }'
```

#### Summarize Text
```bash
curl -X POST http://127.0.0.1:8000/summarize/ \
  -H "Content-Type: application/json" \
  -d '{"text": "Your transcript text here..."}'
```

## 📁 Project Structure

```
ansh_project/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── start_servers.bat         # Windows batch starter
├── start_servers.ps1         # PowerShell starter
│
├── django_backend/           # Main web application
│   ├── manage.py
│   ├── db.sqlite3           # Database (auto-created)
│   ├── core/                # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py          # URL routing
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── media_app/           # Main Django app
│   │   ├── models.py        # Database models
│   │   ├── views.py         # API endpoints
│   │   ├── utils.py         # Helper functions
│   │   ├── admin.py
│   │   ├── templates/
│   │   │   └── upload.html  # Web interface
│   │   └── migrations/      # Database migrations
│   └── media/               # Uploaded files storage
│
├── fastapi_service/         # AI processing service
│   └── main.py              # FastAPI routes
│       ├── POST /transcribe     # Audio transcription
│       ├── POST /summarize      # Text summarization
│       └── POST /transcribe-youtube  # YouTube processing
│
└── temp/                    # Temporary files (auto-cleaned)
```

## 🗄️ Database Models

### MediaFile
Stores unique media entries (files or YouTube videos)
```python
- id: Primary key
- file: FileField (empty for YouTube)
- file_hash: Unique hash (deduplication)
- file_type: Content type or video title
- created_at: Timestamp
```

### Transcript
Stores transcription and summary results
```python
- id: Primary key
- media: ForeignKey to MediaFile
- text: Full transcript text
- summary: AI-generated summary
- detected_language: Auto-detected language
- task: "transcribe" | "translate"
- status: "processing" | "completed" | "failed"
- created_at: Timestamp
```

## ⚙️ Configuration

### Django Settings
Edit `django_backend/core/settings.py`:
- `DEBUG = True` - Set to False in production
- `ALLOWED_HOSTS = []` - Add your domain
- `INSTALLED_APPS` - Registered Django apps

### FastAPI Settings
Edit `fastapi_service/main.py`:
- `GEMINI_API_KEY` - Gemini AI API key
- `UPLOAD_DIR` - Temporary file directory
- Model: Currently using `whisper-base` (lightweight)

## 🔧 Troubleshooting

### FFmpeg Not Found
- Ensure FFmpeg is installed and in PATH
- Windows: Check environment variables or modify path in `main.py` line 7

### "yt-dlp connection error"
- Install: `pip install yt-dlp`
- Check internet connectivity
- Verify YouTube URL is valid (not restricted/private)

### Slow Transcription
- First run is slowest (model download + processing)
- Longer videos proportionally take longer
- Use smaller Whisper model if needed (`whisper-tiny` for faster results)

### API Key Not Working
- Verify GEMINI_API_KEY is set before starting servers
- Get key from: https://aistudio.google.com/app/apikeys
- For Windows, use `set` command; for Linux/macOS, use `export`

### Database Errors
- Reset database: `rm django_backend/db.sqlite3` then restart
- Run migrations: `cd django_backend && python manage.py migrate`

## 📊 Performance Optimization

### Whisper Model Selection
Change in `fastapi_service/main.py`:
```python
# Faster (less accurate)
model = whisper.load_model("tiny")

# Balanced (current - default)
model = whisper.load_model("base")

# Slower (more accurate)
model = whisper.load_model("small")
```

### Caching Benefits
- Same file processed twice returns cached results instantly
- YouTube URLs are cached by hash for same URL + task
- Saves API costs and processing time

## 🔐 Security Notes

- Keep `SECRET_KEY` secret in production
- Set `DEBUG = False` in production
- Use environment variables for sensitive data
- Implement authentication for production deployments
- Validate YouTube URLs to prevent abuse

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Support

For issues, questions, or suggestions:
- Check [Troubleshooting](#troubleshooting) section
- See [YOUTUBE_SETUP.md](YOUTUBE_SETUP.md) for YouTube-specific setup
- Review FastAPI logs at http://127.0.0.1:8001/docs (automatically generated)

## 🚀 Future Enhancements

- [ ] User authentication & accounts
- [ ] Batch processing multiple videos
- [ ] Export summaries as PDF/DOCX
- [ ] Custom prompt templates
- [ ] Video chapters/timestamps
- [ ] Multi-language output
- [ ] WebSocket real-time progress updates
- [ ] Docker containerization

---

**Made with ❤️ using Whisper + Gemini**
