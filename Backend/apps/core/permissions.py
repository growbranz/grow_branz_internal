from rest_framework.permissions import BasePermission
ACTION = {"GET":"can_view","HEAD":"can_view","OPTIONS":"can_view","POST":"can_create","PUT":"can_edit","PATCH":"can_edit","DELETE":"can_delete"}
def has_module(user, module):
    if not user.is_authenticated: return False
    if user.role == "owner" or user.is_superuser: return True
    if user.role == "personal" and module == "personal": return True
    return user.module_perms.filter(module=module, can_view=True).exists()
def can_export(user, module):
    if not user.is_authenticated: return False
    if user.role == "owner" or user.is_superuser: return True
    if user.role == "personal" and module == "personal": return True
    return user.module_perms.filter(module=module, can_export=True).exists()
class ModulePermissionRequired(BasePermission):
    """Backend RBAC: view.module must be granted to the user for the HTTP action."""
    def has_permission(self, request, view):
        u = request.user
        if not u.is_authenticated: return False
        if u.role == "owner" or u.is_superuser: return True
        if u.role == "personal" and view.module == "personal": return True
        return u.module_perms.filter(module=view.module, **{ACTION[request.method]: True}).exists()
