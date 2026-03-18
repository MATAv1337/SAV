"""
SAVtech Solutions — Custom Decorators
Role-based access control decorators for views.
Usage: @role_required('admin') or @role_required('admin', 'technicien')
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def role_required(*roles):
    """
    Decorator to restrict view access to specific user roles.

    Usage:
        @role_required('admin')
        def admin_dashboard(request):
            ...

        @role_required('admin', 'technicien')
        def repair_list(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role in roles:
                return view_func(request, *args, **kwargs)
            messages.error(
                request,
                "Accès refusé. Vous n'avez pas les permissions nécessaires."
            )
            return redirect('accounts:access_denied')
        return wrapper
    return decorator


def admin_required(view_func):
    """Shortcut: only Administrateurs."""
    return role_required('admin')(view_func)


def technicien_required(view_func):
    """Shortcut: only Techniciens."""
    return role_required('technicien')(view_func)


def client_required(view_func):
    """Shortcut: only Clients."""
    return role_required('client')(view_func)


def admin_or_technicien_required(view_func):
    """Shortcut: Administrateurs or Techniciens."""
    return role_required('admin', 'technicien')(view_func)
