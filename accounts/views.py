"""Authentication and role-dashboard views for CS Department ERP."""

import os
import requests
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.forms import LoginForm
from accounts.models import CustomUser
from accounts.permissions import admin_required, student_required, teacher_required

LOGIN_MAX_ATTEMPTS = 5
LOGIN_LOCKOUT_SECONDS = 300  # 5 minutes


def _get_client_ip(request) -> str:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def _verify_recaptcha(token: str) -> bool:
    secret = os.environ.get("RECAPTCHA_SECRET_KEY", "").strip()
    if not secret:
        return True  # Not configured in local dev/test
    if not token:
        return False
    try:
        resp = requests.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": secret, "response": token},
            timeout=5,
        )
        return bool(resp.json().get("success"))
    except requests.RequestException:
        return False


def _dashboard_url_for_role(role: str) -> str:
    if role == CustomUser.Role.ADMIN:
        return reverse("accounts:admin_dashboard")
    if role == CustomUser.Role.TEACHER:
        return reverse("accounts:teacher_dashboard")
    return reverse("accounts:student_dashboard")


def login_view(request):
    if request.user.is_authenticated:
        return redirect(_dashboard_url_for_role(request.user.role))

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        password = form.cleaned_data["password"]
        ip = _get_client_ip(request)
        rate_key = f"login_attempts:{ip}:{email}"
        attempts = cache.get(rate_key, 0)

        if attempts >= LOGIN_MAX_ATTEMPTS:
            messages.error(request, "Too many failed login attempts. Please try again in 5 minutes.")
            return render(request, "accounts/login.html", {"form": form}, status=429)

        if not _verify_recaptcha(request.POST.get("g-recaptcha-response", "")):
            messages.error(request, "Invalid CAPTCHA. Please try again.")
            return render(request, "accounts/login.html", {"form": form}, status=400)

        user = authenticate(request, username=email, password=password)
        if user is not None and user.is_active:
            cache.delete(rate_key)
            login(request, user)
            if form.cleaned_data.get("remember_me"):
                request.session.set_expiry(30 * 24 * 60 * 60)
            else:
                request.session.set_expiry(0)
            return redirect(_dashboard_url_for_role(user.role))

        cache.set(rate_key, attempts + 1, LOGIN_LOCKOUT_SECONDS)
        messages.error(request, "Invalid email or password.")

    return render(request, "accounts/login.html", {"form": form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect("accounts:login")


@login_required
def role_dashboard_redirect(request):
    return redirect(_dashboard_url_for_role(request.user.role))


@admin_required
def admin_dashboard(request):
    return HttpResponse("CS Department Admin Dashboard")


@teacher_required
def teacher_dashboard(request):
    return HttpResponse("CS Department Teacher Dashboard")


@student_required
def student_dashboard(request):
    return HttpResponse("CS Department Student Dashboard")
