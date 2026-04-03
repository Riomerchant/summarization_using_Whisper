from django.contrib import admin
from django.urls import path
from media_app.views import upload_page, upload_media, summarize_transcript, process_youtube

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', upload_page),
    path('upload/', upload_media),
    path('summarize/', summarize_transcript),
    path('youtube/', process_youtube),
]
