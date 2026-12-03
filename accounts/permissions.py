"""Role-based access control (RBAC) decorators and mixins."""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from accounts.models import CustomUser


def role_required(*allowed_roles: str):
    """Restrict a function-based view to authenticated users with specific roles."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_active or request.user.role not in allowed_roles:
                raise PermissionDenied("You do not have permission to access this resource.")
            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator


admin_required = role_required(CustomUser.Role.ADMIN)
teacher_required = role_required(CustomUser.Role.TEACHER)
student_required = role_required(CustomUser.Role.STUDENT)


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restrict a class-based view to users with one of `allowed_roles`."""

    allowed_roles: tuple[str, ...] = ()

    def test_func(self) -> bool:
        user = self.request.user
        return bool(user.is_authenticated and user.is_active and user.role in self.allowed_roles)
