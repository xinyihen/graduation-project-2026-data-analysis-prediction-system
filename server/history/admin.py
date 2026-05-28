from django.contrib import admin
from .models import History


@admin.register(History)
class HistoryAdmin(admin.ModelAdmin):
    list_display = ["id", "input", "result", "image", "video", "comment", "datatime"]
    list_filter = ["datatime"]
    search_fields = ["input", "result", "comment"]
