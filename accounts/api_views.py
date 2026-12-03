"""JSON authentication and CSRF endpoints for the React SPA."""

import json

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from accounts.views import (
    LOGIN_LOCKOUT_SECONDS,
    LOGIN_MAX_ATTEMPTS,
    _get_client_ip,
    _verify_recaptcha,
)


def _serialize_user(user) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role,
    }


@require_GET
@ensure_csrf_cookie
def csrf_cookie_view(request):
    return JsonResponse({"detail": "CSRF cookie set."})


@require_GET
def me_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False, "user": None}, status=401)
    return JsonResponse({"authenticated": True, "user": _serialize_user(request.user)})


@require_POST
def api_login_view(request):
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    if not email or not password:
        return JsonResponse({"error": "Email and password are required."}, status=400)

    ip = _get_client_ip(request)
    rate_key = f"login_attempts:{ip}:{email}"
    attempts = cache.get(rate_key, 0)
    if attempts >= LOGIN_MAX_ATTEMPTS:
        return JsonResponse(
            {"error": "Too many failed login attempts. Try again in 5 minutes."},
            status=429,
        )

    if not _verify_recaptcha(str(payload.get("recaptcha_token", ""))):
        return JsonResponse({"error": "Invalid CAPTCHA."}, status=400)

    user = authenticate(request, username=email, password=password)
    if user is not None and user.is_active:
        cache.delete(rate_key)
        login(request, user)
        if payload.get("remember_me"):
            request.session.set_expiry(30 * 24 * 60 * 60)
        else:
            request.session.set_expiry(0)
        return JsonResponse({"user": _serialize_user(user)}, status=200)

    cache.set(rate_key, attempts + 1, LOGIN_LOCKOUT_SECONDS)
    return JsonResponse({"error": "Invalid email or password."}, status=401)


@login_required
@require_POST
def api_logout_view(request):
    logout(request)
    return JsonResponse({"detail": "Logged out."})
