from rest_framework import permissions


class IsCandidate(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == 'candidate' or request.user.is_superuser
        )


class IsRecruiter(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == 'recruiter' or request.user.is_superuser
        )


class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == 'admin' or request.user.is_superuser
        )


class IsRecruiterOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role in ('recruiter', 'admin') or request.user.is_superuser
        )


class IsOwnerOrRecruiter(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or request.user.role == 'admin':
            return True
        if request.user.role == 'recruiter':
            return getattr(obj, 'recruiter_id', None) == request.user.id or (
                hasattr(obj, 'job') and obj.job.recruiter_id == request.user.id
            )
        if hasattr(obj, 'candidate'):
            return obj.candidate.user_id == request.user.id
        if hasattr(obj, 'user'):
            return obj.user_id == request.user.id
        return False
