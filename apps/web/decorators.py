from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('web:login')
            if request.user.is_superuser or request.user.role in roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'You do not have permission to access this page.')
            if request.user.role == 'candidate':
                return redirect('web:candidate_dashboard')
            if request.user.role == 'recruiter':
                return redirect('web:recruiter_dashboard')
            return redirect('web:home')
        return wrapper
    return decorator
