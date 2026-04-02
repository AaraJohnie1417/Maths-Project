from django.conf import settings
from django.db import models
from django.utils.text import slugify


class Scenario(models.Model):
    class Category(models.TextChoices):
        PHISHING = "phishing", "Phishing"
        PRIVACY = "privacy", "Data privacy"
        MISINFO = "misinfo", "Misinformation"

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, max_length=220, blank=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    situation = models.TextField(
        help_text="Scenario description: email body, message, or page copy."
    )
    red_flags = models.TextField(
        blank=True,
        help_text="Optional admin notes on red flags (can surface in feedback).",
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "scenario"
            slug = base
            n = 1
            while Scenario.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                n += 1
                slug = f"{base}-{n}"
            self.slug = slug
        super().save(*args, **kwargs)


class Choice(models.Model):
    scenario = models.ForeignKey(
        Scenario, on_delete=models.CASCADE, related_name="choices"
    )
    label = models.CharField(max_length=400)
    is_correct = models.BooleanField(default=False)
    explanation = models.TextField(
        help_text="Shown after the user selects this option."
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.scenario.title}: {self.label[:50]}"


class Attempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attempts"
    )
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)
    choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["user", "scenario"]),
        ]
