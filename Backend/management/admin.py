from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Diagnosis, Disease, Pesticide, Prevention


class PreventionInline(admin.StackedInline):
    model = Prevention
    extra = 0


class PesticideInline(admin.StackedInline):
    model = Pesticide
    extra = 0


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ("name", "label")
    search_fields = ("name", "label", "cause")
    inlines = [PreventionInline, PesticideInline]


@admin.register(Prevention)
class PreventionAdmin(admin.ModelAdmin):
    list_display = ("name", "disease")
    list_filter = ("disease",)
    search_fields = ("name", "description")


@admin.register(Pesticide)
class PesticideAdmin(admin.ModelAdmin):
    list_display = ("name", "disease")
    list_filter = ("disease",)
    search_fields = ("name", "description")


@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "label", "confidence_pct", "is_confident", "model_version")
    list_filter = ("label", "is_confident", "model_version", "created_at")
    search_fields = ("user__username", "user__email", "label")
    date_hierarchy = "created_at"
    readonly_fields = [f.name for f in Diagnosis._meta.fields] + ["preview"]
    list_select_related = ("user", "disease")

    @admin.display(description="Confidence", ordering="confidence")
    def confidence_pct(self, obj):
        return f"{obj.confidence:.0%}"

    @admin.display(description="Image")
    def preview(self, obj):
        if not obj.image:
            return "-"
        url = reverse("diagnosis-image", args=[obj.pk])
        return format_html('<img src="{}" style="max-width:320px;border-radius:6px"/>', url)

    def has_add_permission(self, request):
        return False
