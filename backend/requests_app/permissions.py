from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in self.allowed_roles)


class IsPublicUser(HasRole):
    allowed_roles = ('public',)


class IsOsas(HasRole):
    allowed_roles = ('osas',)


class IsDepartmentHead(HasRole):
    allowed_roles = ('department_head',)


class IsStudio(HasRole):
    allowed_roles = ('studio',)

