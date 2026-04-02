from django.contrib import admin

from .models import Attempt, Choice, Scenario


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 1
    ordering = ("order", "id")


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "order", "is_published", "created_at")
    list_filter = ("category", "is_published")
    search_fields = ("title", "situation")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ChoiceInline]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "scenario", "is_correct", "created_at")
    list_filter = ("is_correct", "scenario__category")
    search_fields = ("user__username", "scenario__title")
    date_hierarchy = "created_at"
