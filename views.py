from collections import defaultdict
from datetime import timedelta
import re
from urllib.parse import urlparse

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Attempt, Choice, Scenario


def home(request: HttpRequest) -> HttpResponse:
    published = Scenario.objects.filter(is_published=True).count()
    return render(
        request,
        "simulator/home.html",
        {"published_count": published},
    )


def scenario_list(request: HttpRequest) -> HttpResponse:
    scenarios = Scenario.objects.filter(is_published=True).order_by("order", "id")
    return render(request, "simulator/scenario_list.html", {"scenarios": scenarios})


def scenario_play(request: HttpRequest, slug: str) -> HttpResponse:
    scenario = get_object_or_404(
        Scenario.objects.filter(is_published=True).prefetch_related("choices"),
        slug=slug,
    )
    choices = list(scenario.choices.all())

    if request.method == "POST":
        choice_id = request.POST.get("choice")
        choice = get_object_or_404(Choice, pk=choice_id, scenario=scenario)
        feedback = {
            "selected": choice,
            "correct_choice": next((c for c in choices if c.is_correct), None),
        }
        if request.user.is_authenticated:
            Attempt.objects.create(
                user=request.user,
                scenario=scenario,
                choice=choice,
                is_correct=choice.is_correct,
            )
        return render(
            request,
            "simulator/scenario_result.html",
            {"scenario": scenario, "feedback": feedback},
        )

    return render(
        request,
        "simulator/scenario_play.html",
        {"scenario": scenario, "choices": choices},
    )


def _analyze_content_signals(
    content: str, source_url: str = "", content_type: str = "text"
) -> dict:
    text = (content or "").strip()
    lowered = text.lower()
    reasons = []
    score = 0

    # Strong urgency and manipulation language often appears in fake/deepfake bait.
    urgency_hits = re.findall(
        r"\b(urgent|act now|immediately|last chance|limited time|breaking|exclusive)\b",
        lowered,
    )
    if urgency_hits:
        score += min(22, 6 * len(urgency_hits))
        reasons.append("High-pressure urgency language detected.")

    impersonation_hits = re.findall(
        r"\b(official|verified|government|bank|support team|customer care|security team)\b",
        lowered,
    )
    if impersonation_hits:
        score += min(18, 4 * len(impersonation_hits))
        reasons.append("Possible authority/impersonation phrasing found.")

    payment_hits = re.findall(
        r"\b(otp|password|upi|gift card|crypto|wallet|send money|wire transfer)\b",
        lowered,
    )
    if payment_hits:
        score += min(24, 5 * len(payment_hits))
        reasons.append("Sensitive payment or credential request indicators found.")

    if re.search(r"(https?://|www\.)", lowered):
        links = re.findall(r"(https?://[^\s]+|www\.[^\s]+)", text)
        score += min(8, 2 * len(links))
        reasons.append("External links detected; verify source authenticity.")
        shorteners = ("bit.ly", "tinyurl.com", "t.co", "shorturl", "rebrand.ly")
        if any(any(s in link.lower() for s in shorteners) for link in links):
            score += 10
            reasons.append("Shortened links detected, often used to hide destination.")

    if source_url:
        try:
            host = (urlparse(source_url).hostname or "").lower()
            suspicious_tlds = (".xyz", ".top", ".click", ".info")
            if any(host.endswith(tld) for tld in suspicious_tlds):
                score += 10
                reasons.append("Source domain uses high-risk TLD pattern.")
            if host and ("-" in host or host.count(".") > 2):
                score += 6
                reasons.append("Source domain pattern appears unusually complex.")
        except ValueError:
            score += 8
            reasons.append("Source URL format is invalid.")

    exclamation_count = text.count("!")
    if exclamation_count >= 4:
        score += 8
        reasons.append("Excessive punctuation emphasis detected.")

    if text:
        upper_ratio = sum(1 for ch in text if ch.isupper()) / max(1, len(text))
        if upper_ratio > 0.22:
            score += 8
            reasons.append("Excessive ALL-CAPS style detected.")

    if content_type in {"video", "audio", "image"}:
        score += 6
        reasons.append(
            "Media content selected: model checks metadata cues only, not pixel/audio forensics."
        )

    if len(text) < 40:
        score += 5
        reasons.append("Very short sample; confidence is lower due to limited context.")

    score = max(0, min(100, score))
    if score >= 70:
        label = "High risk"
        verdict = (
            "Content shows multiple manipulation patterns and may include deepfake/scam signals."
        )
    elif score >= 40:
        label = "Medium risk"
        verdict = (
            "Content has suspicious cues. Validate source identity before trusting or sharing."
        )
    else:
        label = "Low risk"
        verdict = (
            "No strong deception pattern was found, but this is not a guarantee of authenticity."
        )

    if not reasons:
        reasons.append("No dominant linguistic red flags detected in this sample.")

    return {
        "score": score,
        "label": label,
        "verdict": verdict,
        "reasons": reasons[:6],
    }


def ai_analyzer(request: HttpRequest) -> HttpResponse:
    result = None
    content = ""
    source_url = ""
    content_type = "text"
    user_guess = ""
    guess_match = None

    if request.method == "POST":
        content = (request.POST.get("content") or "").strip()
        source_url = (request.POST.get("source_url") or "").strip()
        content_type = (request.POST.get("content_type") or "text").strip().lower()
        user_guess = (request.POST.get("user_guess") or "").strip().lower()

        if not content:
            messages.error(request, "Please paste content to analyze.")
        else:
            result = _analyze_content_signals(
                content=content,
                source_url=source_url,
                content_type=content_type,
            )
            if user_guess in {"low risk", "medium risk", "high risk"}:
                guess_match = user_guess == result["label"].lower()

    return render(
        request,
        "simulator/ai_analyzer.html",
        {
            "result": result,
            "content": content,
            "source_url": source_url,
            "content_type": content_type,
            "user_guess": user_guess,
            "guess_match": guess_match,
        },
    )


def register(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created. You are now signed in.")
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request: HttpRequest) -> HttpResponse:
    attempts = Attempt.objects.filter(user=request.user).select_related(
        "scenario", "choice"
    )
    total = attempts.count()
    correct = attempts.filter(is_correct=True).count()
    accuracy = round(100 * correct / total, 1) if total else 0.0

    by_cat = defaultdict(lambda: {"total": 0, "correct": 0})
    for a in attempts:
        cat = a.scenario.category
        by_cat[cat]["total"] += 1
        if a.is_correct:
            by_cat[cat]["correct"] += 1

    category_labels = []
    category_accuracy = []
    for code, label in Scenario.Category.choices:
        stats = by_cat.get(code, {"total": 0, "correct": 0})
        t, c = stats["total"], stats["correct"]
        category_labels.append(label)
        category_accuracy.append(round(100 * c / t, 1) if t else 0.0)

    since = timezone.now().date() - timedelta(days=6)
    trend_qs = (
        attempts.filter(created_at__date__gte=since)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(
            total=Count("id"),
            correct=Count("id", filter=Q(is_correct=True)),
        )
        .order_by("day")
    )
    day_map = {row["day"]: row for row in trend_qs}
    trend_labels = []
    trend_accuracy = []
    for i in range(7):
        d = (timezone.now().date() - timedelta(days=6 - i))
        trend_labels.append(d.strftime("%b %d"))
        row = day_map.get(d)
        if row and row["total"]:
            trend_accuracy.append(round(100 * row["correct"] / row["total"], 1))
        else:
            trend_accuracy.append(0.0)

    weak_areas = []
    for code, label in Scenario.Category.choices:
        stats = by_cat.get(code, {"total": 0, "correct": 0})
        if stats["total"] and stats["correct"] / stats["total"] < 0.6:
            weak_areas.append(label)

    recent = attempts[:12]

    category_rows = []
    for code, label in Scenario.Category.choices:
        stats = by_cat.get(code, {"total": 0, "correct": 0})
        t, c = stats["total"], stats["correct"]
        category_rows.append(
            {
                "code": code,
                "label": label,
                "total": t,
                "correct": c,
                "accuracy": round(100 * c / t, 1) if t else 0.0,
            }
        )

    chart_category = {"labels": category_labels, "data": category_accuracy}
    chart_trend = {"labels": trend_labels, "data": trend_accuracy}

    return render(
        request,
        "simulator/dashboard.html",
        {
            "total_attempts": total,
            "correct_count": correct,
            "accuracy": accuracy,
            "category_rows": category_rows,
            "recent_attempts": recent,
            "weak_areas": weak_areas,
            "chart_category": chart_category,
            "chart_trend": chart_trend,
        },
    )
