from django.contrib import admin
from .models import Application, StatusHistory


class StatusHistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("job", "status", "match_score", "fact_check_ok", "created_at")
    list_filter = ("status", "fact_check_ok")
    search_fields = ("job__title", "job__company")
    inlines = (StatusHistoryInline,)
