from django.db import models

class MediaFile(models.Model):
    file = models.FileField(upload_to="uploads/")
    file_hash = models.CharField(max_length=64, unique=True)
    file_type = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

class Transcript(models.Model):
    TASK_CHOICES = [
        ("transcribe", "Transcribe"),
        ("translate",  "Translate to English"),
    ]
    media = models.ForeignKey(MediaFile, on_delete=models.CASCADE, related_name="transcripts")
    text = models.TextField()
    summary = models.TextField(blank=True, default="")
    detected_language = models.CharField(max_length=20, blank=True, default="unknown")
    task = models.CharField(max_length=20, choices=TASK_CHOICES, default="transcribe")
    status = models.CharField(max_length=20, default="processing")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("media", "task")